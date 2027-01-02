"""jfr_scenes.py <`jfr print` text> <result.txt of the look>: the flight recording told apart by the windows Perf.java notes (PERF-WINDOW name from to): for the render and the server thread of each
window, which mod, which method on top, which method anywhere, which entity renderer, which event listener, and the first method of OROR's own. (r119, the user: "バカみたいに重いから軽量化とデバッグ")"""
import bisect, collections, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jfr_top import FRAME, mods_of, tod

THREADS = {'Render thread': 'render', 'main': 'render', 'Server thread': 'server'}         # (the recorder keeps the name a thread was born with)
win, told, stall = [], collections.defaultdict(list), []
for line in open(sys.argv[2], encoding='utf-8', errors='replace'):
    m = re.search(r'PERF-WINDOW (\S+) (\S+) (\S+)', line)
    if m:
        win.append((tod(m[2]), tod(m[3]), m[1]))
    m = re.search(r'PERF-STALL (\S+) (\S+) (\S+) (\d+)', line)
    if m:
        stall.append((tod(m[2]), tod(m[3]), 'STALL of %s ms in %s' % (m[4], m[1])))
    m = re.search(r'PERF (\S+) (.*)', line)
    if m:
        told[m[1]].append(m[2].strip())
win.sort()
C = lambda: collections.defaultdict(collections.Counter)
n, mod, top, anyw, oror, rend, lis, wait, cbs = collections.Counter(), C(), C(), C(), C(), C(), C(), C(), C()
others, idle, tree, chains = C(), C(), C(), C()
# (r120) what one creature costs, whatever its kind: the same tree with the overrides of its own kind left out, over all windows, rooted at these; and who calls the hot little ones
ROOT = {'server': ['LivingEntity.tick', 'ItemEntity.tick', 'ServerLevel.tickNonPassenger', 'ServerChunkCache.tick', 'ServerLevel.tick', 'GoalSelector.tick', 'Entity.collide', 'Entity.move', 'Level.getEntities', 'EventHooks.fireEntityTickPre', 'EventHooks.fireEntityTickPost', 'ServerPlayer.doTick', 'Brain.tick', 'PathNavigation.createPath'],
        'render': ['ClientLevel.tickNonPassenger', 'LivingEntity.tick', 'ClientHooks.fireClientTickPost', 'ClientHooks.fireClientTickPre', 'LevelRenderer.renderEntity', 'LevelRenderer.renderLevel', 'GameRenderer.render', 'ParticleEngine.tick', 'Gui.render', 'Minecraft.runTick'],
        'making land': ['NoiseBasedChunkGenerator.doFill', 'NoiseBasedChunkGenerator.doCreateBiomes', 'ChunkGenerator.createStructures', 'LightEngine.runLightUpdates', 'ChunkSerializer.write', 'ChunkStatusTasks.generateNoise', 'ChunkGenerator.applyBiomeDecoration', 'ChunkStatusTasks.generateSurface', 'ChunkStatusTasks.generateBiomes', 'ChunkStatusTasks.generateStructureStarts', 'ChunkStatusTasks.generateStructureReferences', 'ChunkStatusTasks.generateCarvers',]}
OVER = re.compile(r'\.(tick|aiStep|baseTick|customServerAiStep|travel|serverAiStep|tickDeath|hurt|getNavigation)$'); BASE = ('Entity.', 'LivingEntity.', 'Mob.', 'Villager.', 'ItemEntity.', 'ServerPlayer.', 'LocalPlayer.', 'Player.', 'GoalSelector.', 'Brain.', 'ServerLevel.', 'ServerChunkCache.', 'ClientLevel.', 'ParticleEngine.')
LEAF = ('CallbackInfoReturnable.<init>', 'PalettedContainer.get', 'Iterators$1.hasNext', 'HashMap.getNode', 'EventBus.post', 'AttributeMap.getInstance', 'BlockCollisions.computeNext', 'Object2ObjectOpenHashMap.get', 'IdentityHashMap.get', 'SetN.probe', 'Set12.contains', 'Entity.setSharedFlag', 'AttributeSupplier.getAttributeInstance', 'HashMap.computeIfAbsent', 'FluidState.getType', 'BlockStateBase.getBlock', 'ServerChunkCache.tickChunks', 'ServerChunkCache.getChunk', 'NearbyLiving.search', 'GenerationChunkHolder.getChunkIfPresentUnchecked', 'SubscribeEventListener.invoke', 'Long2ObjectOpenHashMap.get')
total, sub, who = collections.Counter(), C(), C()
share, pict = collections.Counter(), C()


def short(f):
    return '.'.join(f.split('.')[-2:])


def deep(th, frames):
    total[th] += 1
    path = []
    for f in reversed(frames):
        g = short(f)
        if SKIP.search(f) or '$$Lambda' in f or OVER.search(g) and not g.startswith(BASE):
            continue
        path.append(g)
    for r in ROOT.get(th, ()):
        if r in path:
            q = path[path.index(r):]
            for i in range(1, min(len(q), 16) + 1):
                sub[th, r][tuple(q[:i])] += 1
    g = short(frames[0])
    if g.endswith(LEAF):
        who[th, g][' < '.join(short(f) for f in frames[1:] if not SKIP.search(f) and '$$Lambda' not in f and 'Iterator' not in f)[:420]] += 1


def grown(T, r, n, least):
    kids = collections.defaultdict(list)
    for q in T:
        kids[q[:-1]].append(q)
    def show(q, depth):
        names, at = [], q
        while True:
            names.append(at[-1][:80]); up = [c for c in kids[at] if T[c] * 100 >= least * n]
            if len(up) == 1 and T[up[0]] * 10 >= T[at] * 9 and len(names) < 12: at = up[0]; continue
            break
        print('    %s%.1f %s' % (' ' * depth, 100 * T[q] / n, ' > '.join(names[:3] + (['...'] if len(names) > 5 else []) + names[3:][-2:])))
        for c in sorted(up, key=lambda c: -T[c]):
            show(c, depth + 1)
    show((r,), 0)
SKIP = re.compile(r'reflect\.|runTarget|launchService|runService|LaunchServiceHandler|clientService|BootstrapLaunch|Launcher\.|Thread\.run|runServer|lambda\$spin|mixinextras\$|ConsumerEventHandler|\.client\.main\.Main|SubscribeEventListener')


def take(t, thread, native, frames):
    i = bisect.bisect_right(win, (t, 1e9, '')) - 1
    if i < 0 or t > win[i][1] or not frames:
        return
    k = (win[i][2], THREADS.get(thread) or ('making land' if thread.startswith('Worker-Main') else 'culling' if thread == 'CullThread' else None))
    if k[1] == 'server' and not native:
        for a, b, name in stall:
            if a <= t <= b:
                n[(name, 'server')] += 1
                path = [f for f in reversed(frames) if not SKIP.search(f)]
                j = next((i for i, f in enumerate(path) if 'managedBlock' in f), len(path))
                chains[name][' > '.join('.'.join(f.split('.')[-2:]) for f in path[4:j][-26:])] += 1     # (who made it wait: the whole way to there)
                for q in range(1, min(len(path), 40) + 1):
                    tree[(name, 'server')][tuple(path[:q])] += 1
    if not k[1]:
        others[win[i][2]][re.sub(r'[-#]?\d+', '', thread)] += 0 if native else 1
        return
    if native and k[1] != 'render':
        return
    if native:                                                          # (on the robot the picture is drawn by the processor: only what the game's own code does tells anything about a real computer)
        idle[k][next((f for f in frames if not f.startswith(('org.lwjgl', 'com.mojang.blaze3d', 'java.'))), frames[0])] += 1
        return
    n[k] += 1
    top[k][frames[0]] += 1
    deep(k[1], frames)
    if k[1] == 'render':
        g = [short(f) for f in frames]; part = 'tick' if 'Minecraft.tick' in g else 'picture'
        share[(k[0], part)] += 1
        for f in set(g) if part == 'picture' else ():
            pict[k[0]][f] += 1
            pict['all'][f] += 1
    if 'CallbackInfo' in frames[0] and len(frames) > 1:
        cbs[k][frames[1]] += 1
    for f in set(frames):
        anyw[k][f] += 1
    path = [f for f in reversed(frames) if not SKIP.search(f)]
    for i in range(1, min(len(path), 26) + 1):
        tree[k][tuple(path[:i])] += 1
    for m in mods_of(frames):
        mod[k][m] += 1
    o = next((f for f in frames if f.startswith('jp.oror.reborn') or '$oror_supreme_bosses$' in f), None)
    if o:
        oror[k][o] += 1
    j = max((i for i, f in enumerate(frames) if f.endswith('EntityRenderDispatcher.render')), default=-1)
    if j > 0:
        rend[k][frames[j - 1]] += 1
    j = next((i for i, f in enumerate(frames) if f.endswith('EventListener.invoke') or 'EventHandler.invoke' in f or '.EventBus.post' in f and i and '.EventBus.' not in frames[i - 1]), -1)
    while j > 0 and 'net.neoforged.bus.' in frames[j - 1]: j -= 1
    if j > 0:
        lis[k][frames[j - 1] if 'Lambda' not in frames[j - 1] else frames[max(0, j - 2)]] += 1


t = thread = None
native, frames, inside = False, [], False
for line in open(sys.argv[1], encoding='utf-8', errors='replace'):
    if line.startswith('jdk.'):
        t, thread, frames, inside, native = None, None, [], False, line.startswith('jdk.NativeMethodSample')
        continue
    s = line.strip()
    if s.startswith('startTime = '):
        t = tod(s.split()[2])
    elif s.startswith('sampledThread = '):
        m = re.match(r'sampledThread = "(.*?)"', s)
        thread = m[1] if m else '?'
    elif s.startswith('stackTrace = ['):
        inside = True
    elif inside and s == ']':
        inside = False
    elif inside:
        m = FRAME.match(line)
        if m:
            frames.append(m[1])
    elif s == '}' and thread and t is not None:
        take(t, thread, native, frames)
        thread = None
for a, b, name in win + stall:
    print('\n######## %s (%.0f s)' % (name, b - a))
    for x in told[name]:
        print('  ', x[:420])
    print('   other threads:', ', '.join('%s %d' % q for q in others[name].most_common(8)))
    for q, c in chains[name].most_common(6):
        print('  -- %d of its samples: %s' % (c, q[:1500]))
    for th in ('render', 'server', 'making land', 'culling'):
        k = (name, th)
        if not n[k]:
            continue
        f = next((re.search(r'frame n (\d+)' if th == 'render' else r'tick n (\d+)', x) for x in told[name] if x.startswith('frame n' if th == 'render' else 'tick n' if th == 'server' else 'none')), None)
        print('  == %s: %d samples of its own code%s; in the driver or asleep %d: %s' % (th, n[k], ', about %.1f ms a %s' % (n[k] * 10 / max(1, int(f[1])), 'frame' if th == 'render' else 'tick') if f else '', sum(idle[k].values()), ', '.join('%s %d' % q for q in idle[k].most_common(4))))
        print('  -- tree (of a hundred; where one leads only to one other the two stand on one line)')
        T = tree[k]; kids = collections.defaultdict(list)
        for q in T:
            kids[q[:-1]].append(q)
        def show(q, depth):
            names, at = [], q
            while True:
                names.append('.'.join(at[-1].split('.')[-2:])[:70]); up = [c for c in kids[at] if T[c] * 100 >= 2.5 * n[k]]
                if len(up) == 1 and T[up[0]] * 10 >= T[at] * 9 and len(names) < 12: at = up[0]; continue
                break
            print('    %s%.0f %s' % (' ' * depth, 100 * T[q] / n[k], ' > '.join(names[:2] + (['...'] if len(names) > 4 else []) + names[2:][-2:])))
            for c in sorted(up, key=lambda c: -T[c]):
                show(c, depth + 1)
        for q in sorted((q for q in kids[()] if T[q] * 100 >= 2.5 * n[k]), key=lambda c: -T[c]):
            show(q, 0)
        for title, c, m in (('mods', mod, 22), ('top', top, 22), ('anywhere', anyw, 60), ('OROR', oror, 16), ('entity renderers', rend, 12), ('listeners', lis, 30), ('throwaway boxes', cbs, 8)):
            L = c[k].most_common(m)
            if L and (k[1] in ('render', 'server') or title in ('mods', 'top', 'OROR', 'throwaway boxes')):
                print('  -- ' + title)
                for f, q in L:
                    if q * 250 >= n[k]:
                        print('    %5.1f%%  %s' % (100 * q / n[k], f[:150]))

print('\n######## ALL WINDOWS TOGETHER')
for th in ('server', 'render', 'making land'):
    N = total[th]
    if not N:
        continue
    print('  ==== %s: %d samples' % (th, N))
    for r in ROOT.get(th, ()):
        T = sub[th, r]
        if T[(r,)] * 100 >= N:
            print('  -- what %s is made of (of a hundred of the whole thread)' % r)
            grown(T, r, N, 0.45)
    for (t2, g), c in sorted(who.items(), key=lambda x: -sum(x[1].values())):
        if t2 == th and sum(c.values()) * 250 >= N:
            short5 = collections.Counter()
            for q, m in c.items():
                short5[' < '.join(q.split(' < ')[:7])] += m
            print('  -- who asks %s (%.1f)' % (g, 100 * sum(c.values()) / N))
            for q, m in short5.most_common(7):
                print('    %5.2f%%  %s' % (100 * m / N, q[:330]))

print('\n######## WHAT A REAL COMPUTER PAYS (processor time of the drawing thread; the robot does several ticks for one picture, a real one three pictures for one tick)')
frames_all = 0
for a, b, name in win:
    f = next((int(m[1]) for x in told[name] for m in [re.search(r'^frame n (\d+)', x)] if m), 0)
    if f:
        frames_all += f
        p, t = share[(name, 'picture')] * 10 / f, share[(name, 'tick')] * 10 / ((b - a) * 20)
        print('  %-16s a picture %.2f ms, a tick %.2f ms: at 60 a second %.2f ms of 16.7 for each picture' % (name, p, t, p + t / 3))
N = sum(v for (n2, part), v in share.items() if part == 'picture')
if N:
    print('  -- of every hundred of the picture part, all windows together (%.2f ms a picture)' % (N * 10 / max(1, frames_all)))
    for f, q in pict['all'].most_common(260):
        if q * 125 >= N and not SKIP.search(f):
            print('    %5.1f%%  %s' % (100 * q / N, f[:150]))
