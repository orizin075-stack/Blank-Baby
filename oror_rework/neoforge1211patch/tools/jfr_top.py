"""jfr_top.py <`jfr print --events jdk.ExecutionSample` text>: where the game's threads spend their time (059c, the user:
"very heavy"). For the server thread and the render thread: the methods most often at the top of the stack (self), the
methods most often anywhere in it (inclusive, once per sample), and the first OROR method under each sample (who in
OROR is behind the time, whatever it called).
"""
import bisect, collections, re, sys

# (r95, the user: "どれが重くしてるかも調べて") each sample's mods: a frame of a mod's own package (its first three parts,
# or two for a short one), or a mixin's method merged into another class (handler$...$<modid>$..., wrapOperation$... and
# the like carry the mod's id); the game, Java and the loader are left out
VANILLA = ('java.', 'jdk.', 'sun.', 'net.minecraft.', 'com.mojang.', 'net.neoforged.', 'cpw.', 'it.unimi.', 'org.spongepowered.',
           'com.google.', 'io.netty.', 'org.lwjgl.', 'com.sun.', 'org.slf4j.', 'org.apache.', 'oshi.', 'javax.', 'kotlin.',
           'org.objectweb.', 'com.llamalad7.', 'org.joml.', 'net.fabricmc.', 'com.electronwill.', 'MC-BOOTSTRAP', 'TRANSFORMER',
           'org.jetbrains.', 'scala.', 'com.ibm.', 'org.openjdk.', 'reactor.', 'de.javagl.')
MIXIN = re.compile(r'\.(?:handler|redirect|localvar|wrapOperation|wrapMethod|wrapWithCondition|modify\w*|inject\w*|constant)\$\w+?\$(\w+?)\$')


def mods_of(frames):
    out = set()
    for fr in frames:
        m = MIXIN.search(fr)
        if m:
            out.add('mixin:' + m.group(1))
            continue
        cls = fr.rsplit('.', 1)[0]
        if cls.startswith(VANILLA) or '.' not in cls:
            continue
        parts = cls.split('.')
        deep = parts[0] in ('com', 'net', 'org', 'io', 'dev', 'me', 'de', 'fr', 'team', 'top', 'xyz', 'tech', 'cn', 'jp', 'uk', 'ru', 'pl')
        out.add('.'.join(parts[:3] if deep and len(parts) > 3 else parts[:2]))
    return out

# (r95) the client's render thread is the JVM's main thread, renamed once the game starts: JFR may keep the first name
THREADS = {'Server thread': 'server', 'Render thread': 'render', 'main': 'render'}
PROBES = ('EntitySectionStorage.getEntities', 'ac_collide', 'ServerLevel.tickChunk', 'NaturalSpawner.spawnCategoryForPosition',
          'PathFinder.findPath', 'Brain.tick', 'EventHooks.fireEntityTickPost', 'EventHooks.fireEntityTickPre', 'Entity.move',
          'GoalSelector.tick', 'Level.tickBlockEntities', 'ItemEntity.tick', 'LivingEntity.baseTick')
FRAME = re.compile(r'^\s+([\w$.<>/]+)\(')


def tod(t):
    """Seconds of the day from HH:MM:SS(.fff...)."""
    h, m, sec = t.split(':')
    return int(h) * 3600 + int(m) * 60 + float(sec)


def load_spikes(path):
    out = []
    try:
        with open(path, encoding='utf-8') as f:
            for line in f:
                p = line.split()
                if len(p) >= 3:
                    out.append((tod(p[0]), tod(p[1]), int(p[2])))
    except (OSError, ValueError):
        return []
    out.sort()
    return out


def main(path, spikes_path=None):
    # (r98) the server ticks over 60 ms (the look's stand writes them by the wall clock): the samples in them, apart
    spikes = load_spikes(spikes_path) if spikes_path else []
    starts = [a for a, _, _ in spikes]
    sp_n = 0
    sp_mod, sp_self, sp_incl, sp_oror = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    stime = None
    self_c = {k: collections.Counter() for k in THREADS.values()}
    incl = {k: collections.Counter() for k in THREADS.values()}
    oror = {k: collections.Counter() for k in THREADS.values()}
    total = collections.Counter()
    by_mod = {k: collections.Counter() for k in THREADS.values()}
    # (r95) the frames under each top-of-stack method (four deep): who calls what costs the most
    callers = {k: collections.defaultdict(collections.Counter) for k in THREADS.values()}
    thread, frames, in_stack, native = None, [], False, False
    names = collections.Counter()
    # (r95) the render thread while a world is drawn (not the loading, the title screen or a resource reload), and each
    # mod's own frames there (its first frame in each sample)
    world_n = 0
    world_mod = collections.Counter()
    world_frames = collections.defaultdict(collections.Counter)
    world_self = collections.Counter()
    # (r97, the user: "まだかなり重い", "モブの動きが遅れる") the server thread waiting for a chunk (managedBlock): who asked
    # for it; the render thread drawing entities: which renderer (the first frame over the dispatcher's render)
    chunk_wait = collections.Counter()
    chunk_wait_n = 0
    renderers = collections.Counter()
    # (r98, the user: "デバッグして まだ下げれる") for the server's costly services, who calls them (the six frames under
    # the outermost call) and what they spend it on (the six frames over it)
    probes = {k: (collections.Counter(), collections.Counter()) for k in PROBES}
    probe_n = collections.Counter()
    # (r101, the user: "バグで重い部分とか極端な部分") the server's entity ticks by the entity's own tick method (what each kind
    # of entity costs), and the mods' event listeners by method (whose listener is heavy)
    ent_tick = collections.Counter()
    listeners = collections.Counter()
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            if line.startswith('jdk.ExecutionSample') or line.startswith('jdk.NativeMethodSample'):
                # (r95) native samples too: the render thread spends its time in the GL driver, out of Java, where the
                # execution samples never see it (0 render samples before); its Java frames still say who called
                thread, frames, in_stack = None, [], False
                native = line.startswith('jdk.NativeMethodSample')
                continue
            s = line.strip()
            if s.startswith('startTime = '):
                try:
                    stime = tod(s.split()[2])
                except (IndexError, ValueError):
                    stime = None
            elif s.startswith('sampledThread = '):
                m = re.match(r'sampledThread = "(.*?)"', s)
                names[(m.group(1) if m else '?', native)] += 1
                thread = THREADS.get(m.group(1)) if m else None
                # the server thread's native samples are mostly its sleep between ticks: only its Java time counts
                if native and thread == 'server':
                    thread = None
            elif s.startswith('stackTrace = ['):
                in_stack = True
            elif in_stack and s == ']':
                in_stack = False
            elif in_stack:
                m = FRAME.match(line)
                if m:
                    frames.append(m.group(1))
            elif s == '}' and thread:
                total[thread] += 1
                if frames:
                    self_c[thread][frames[0]] += 1
                    callers[thread][frames[0]][' < '.join(frames[1:5])] += 1
                    for fr in set(frames):
                        incl[thread][fr] += 1
                    for mod in mods_of(frames):
                        by_mod[thread][mod] += 1
                    if thread == 'render' and any('LevelRenderer' in fr or 'ClientLevel' in fr or 'gui.Gui.render' in fr for fr in frames) \
                            and not any('LoadingOverlay' in fr or 'TitleScreen' in fr or 'ReloadInstance' in fr for fr in frames):
                        world_n += 1
                        world_self[frames[0]] += 1
                        for mod in mods_of(frames):
                            world_mod[mod] += 1
                            fr0 = next((fr for fr in frames if mod in fr or ('mixin:' in mod and '$' + mod[6:] + '$' in fr)), None)
                            if fr0:
                                world_frames[mod][fr0] += 1
                    if thread == 'server' and any('managedBlock' in fr for fr in frames):
                        chunk_wait_n += 1
                        idx = max((i for i, fr in enumerate(frames) if 'ServerChunkCache.getChunk' in fr), default=-1)
                        if idx >= 0:
                            chunk_wait[' < '.join(fr for fr in frames[idx + 1:idx + 7])] += 1
                    if thread == 'render':
                        idx = max((i for i, fr in enumerate(frames) if fr.endswith('EntityRenderDispatcher.render')), default=-1)
                        if idx > 0:
                            r = next((fr for fr in reversed(frames[:idx]) if 'Renderer' in fr and 'EntityRenderDispatcher' not in fr), None)
                            if r:
                                renderers[r] += 1
                    if thread == 'server' and spikes and stime is not None:
                        i = bisect.bisect_right(starts, stime) - 1
                        if i >= 0 and spikes[i][0] <= stime <= spikes[i][1]:
                            sp_n += 1
                            sp_self[frames[0]] += 1
                            for fr in set(frames):
                                sp_incl[fr] += 1
                            for mod in mods_of(frames):
                                sp_mod[mod] += 1
                            fo = next((fr for fr in frames if fr.startswith('jp.oror')), None)
                            if fo:
                                sp_oror[fo] += 1
                    if thread == 'server':
                        idx = max((i for i, fr in enumerate(frames) if fr.endswith('ServerLevel.tickNonPassenger')
                                   or fr.endswith('ServerLevel.tickPassenger')), default=-1)
                        if idx > 0:
                            ent_tick[next((fr for fr in reversed(frames[:idx]) if 'EventHooks' not in fr and 'guardEntityTick' not in fr
                                           and 'neoforged.bus' not in fr and not fr.startswith('jdk.')
                                           and 'wrapOperation' not in fr and 'mixinextras' not in fr), frames[idx - 1])] += 1
                        seen = set()
                        for i, fr in enumerate(frames):
                            if i > 0 and (fr.endswith('SubscribeEventListener.invoke') or fr.endswith('ConsumerEventHandler.invoke')):
                                lis = next((x for x in reversed(frames[:i]) if not x.startswith('jdk.') and not x.startswith('sun.')
                                            and 'lambda$' not in x and not x.startswith('java.')), frames[i - 1])
                                seen.add(lis)
                        for lis in seen:
                            listeners[lis] += 1
                        for p in PROBES:
                            idx = max((i for i, fr in enumerate(frames) if p in fr), default=-1)
                            if idx >= 0:
                                probe_n[p] += 1
                                mod = next((fr for fr in frames[idx + 7:] if mods_of([fr])), '')
                                probes[p][0][' < '.join(frames[idx + 1:idx + 7]) + (' ... ' + mod if mod else '')] += 1
                                probes[p][1][' > '.join(reversed(frames[max(0, idx - 6):idx]))] += 1
                    first = next((fr for fr in frames if fr.startswith('jp.oror')), None)
                    if first:
                        oror[thread][first] += 1
                thread = None
    for t in ('server', 'render'):
        n = max(1, total[t])
        print('== %s thread: %d samples' % (t, total[t]))
        print('-- by mod (share of samples with the mod anywhere in the stack, mixins by their mod id)')
        for k, v in by_mod[t].most_common(70):
            print('%6.2f%%  %s' % (100.0 * v / n, k))
        print('-- self (top of stack)')
        for k, v in self_c[t].most_common(35):
            print('%6.2f%%  %s' % (100.0 * v / n, k))
        print('-- callers of the top ten (four frames under)')
        for k, _ in self_c[t].most_common(10):
            print('  ' + k)
            for c, v in callers[t][k].most_common(3):
                print('   %6.2f%%  < %s' % (100.0 * v / n, c))
        print('-- inclusive')
        for k, v in incl[t].most_common(60):
            print('%6.2f%%  %s' % (100.0 * v / n, k))
        print('-- first OROR frame')
        for k, v in oror[t].most_common(40):
            print('%6.2f%%  %s' % (100.0 * v / n, k))
        print()
    n = max(1, total['server'])
    print('== server services: inclusive share, callers (six frames under), and what it spends it on (six frames over)')
    for p in PROBES:
        print('-- %s: %.2f%%' % (p, 100.0 * probe_n[p] / n))
        for k, v in probes[p][0].most_common(8):
            print('   < %6.2f%%  %s' % (100.0 * v / n, k))
        for k, v in probes[p][1].most_common(8):
            print('   > %6.2f%%  %s' % (100.0 * v / n, k))
    print()
    print('== server entity ticks by the entity tick method (inclusive)')
    for k, v in ent_tick.most_common(40):
        print('%6.2f%%  %s' % (100.0 * v / n, k))
    print('== server event listeners (inclusive)')
    for k, v in listeners.most_common(40):
        print('%6.2f%%  %s' % (100.0 * v / n, k))
    print()
    if spikes:
        print('== server ticks over 60 ms: %d (longest %d ms, %d over 100 ms), %d samples in them' % (
            len(spikes), max(d for _, _, d in spikes), sum(1 for _, _, d in spikes if d > 100), sp_n))
        m = max(1, sp_n)
        print('-- by mod')
        for k, v in sp_mod.most_common(30):
            print('%6.2f%%  %s' % (100.0 * v / m, k))
        print('-- self')
        for k, v in sp_self.most_common(25):
            print('%6.2f%%  %s' % (100.0 * v / m, k))
        print('-- inclusive')
        for k, v in sp_incl.most_common(60):
            print('%6.2f%%  %s' % (100.0 * v / m, k))
        print('-- first OROR frame')
        for k, v in sp_oror.most_common(20):
            print('%6.2f%%  %s' % (100.0 * v / m, k))
        print()
    print('== server thread waiting on a chunk: %.2f%% of its samples; who asked (six frames under the chunk lookup)' % (100.0 * chunk_wait_n / n))
    for k, v in chunk_wait.most_common(15):
        print('%6.2f%%  %s' % (100.0 * v / n, k))
    print()
    n = max(1, total['render'])
    print('== render thread: entities drawn, by renderer (share of render samples)')
    for k, v in renderers.most_common(25):
        print('%6.2f%%  %s' % (100.0 * v / n, k))
    print()
    n = max(1, world_n)
    print('== render thread in a world: %d samples' % world_n)
    for k, v in world_mod.most_common(30):
        print('%6.2f%%  %s' % (100.0 * v / n, k))
        for fr, c in world_frames[k].most_common(3):
            print('            %6.2f%%  %s' % (100.0 * c / n, fr))
    print('-- self')
    for k, v in world_self.most_common(25):
        print('%6.2f%%  %s' % (100.0 * v / n, k))
    print()
    print('== samples by thread name (native or not), top 15')
    for (k, nat), v in names.most_common(15):
        print('%8d  %s%s' % (v, k, ' [native]' if nat else ''))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
