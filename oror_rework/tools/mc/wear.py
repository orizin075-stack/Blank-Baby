"""wear.py: (r113, the user: "服装とか装飾とか もうちょい工夫して") each one's own cut of cloth: how the hem falls, the metal of its frame, and the sign worked on
it - as the user's design sheets do (crosses and diamonds on framed panels cut to points) - and what hangs, pins and buckles on it.
hem: point, swallow, step, tatter; sign: a key of bbpaint.GLYPH."""


def W(hem, sign, frame='#d8b050', col=None, **more):
    d = dict(frame=True, hem_shape=hem, glyph=sign, frame_col=frame); d['glyph_col'] = col or frame; d.update(more); return d


WEAR = {
    # the people of the realm
    'hanaen': W('point', 'flame', '#e0b050'), 'shirin': W('step', 'hammer', '#c88a3a'), 'qualia': W('swallow', 'rune', '#a890e0'), 'byakuto': W('point', 'cross', '#d8c078', '#c84a4a'),
    'rurika': W('point', 'drop', '#c8a050', '#ff9ac0'), 'grete': W('point', 'moon', '#c8b8e8', '#f4e8a0'), 'juno': W('swallow', 'key', '#c8a850'), 'leohart': W('tatter', 'paw', '#c8a050'),
    'chiho': W('point', 'wheat', '#c8a050', '#f0d070'), 'lyselia': W('point', 'leaf', '#c8a850', '#d8f0a0'), 'fioretta': W('swallow', 'leaf', '#8ae0b8'), 'shiori': W('point', 'bloom', '#d8c0f0', '#ffffff'),
    'sephilia': W('point', 'leaf', '#c8d850'), 'sakuma': W('step', 'cap', '#a89060', '#d84a3a'), 'serephia': W('swallow', 'cap', '#a88ad8', '#d8c0ff'), 'orvio': W('tatter', 'cap', '#8ac0a0', '#a0ffc0'),
    'phronophoros': W('swallow', 'star', '#e8cc6a'), 'axiom': W('step', 'rune', '#a8c8f0'), 'mangan': W('point', 'dream', '#f0d890', '#c88af0'), 'verinoea': W('point', 'eye', '#e0b84a', '#5ad0ff'),
    'metsuen': W('tatter', 'bloom', '#d8d8e4', '#d82a3a'), 'mirei': W('point', 'sword', '#d8b050'), 'gozo': W('tatter', 'crown', '#e0b040'), 'noel': W('point', 'note', '#f0d070'),
    'togo': W('step', 'hammer', '#f0f0f4', '#e05040'), 'tomari': W('point', 'lamp', '#f0d890'), 'kinsei': W('swallow', 'coin', '#e8c050'), 'lunaria': W('point', 'star', '#e8d890'),
    'iroha': W('step', 'drop', '#f0c050', '#e05a8a'), 'homura': W('tatter', 'flame', '#f0a040'), 'genzo': W('point', 'fish', '#c8b080', '#f0f0f0'), 'mitsuba': W('point', 'bee', '#f0b030', '#4a3018'),
    'sawarabi': W('swallow', 'wing', '#f0c050', '#ffffff'), 'clemens': W('point', 'cross', '#d8b04a'), 'kuro': W('tatter', 'feather', '#c8a050'),
    # the gods, after their sheets
    'kokuhaku': dict(hem_shape='point'), 'riha': W('point', 'rune', '#e2c878'), 'tenki': W('point', 'cross', '#d8b050'), 'berit': W('swallow', 'gear', '#c8963c'),
    'elseria': W('point', 'dream', '#a8d8f0', '#ffffff'), 'valeria': W('step', 'gear', '#c88a3a'), 'huang_linghua': W('swallow', 'fan', '#e0b840'), 'ferdinand': W('step', 'gear', '#d0a040'),
    'nortia': W('point', 'star', '#f0c850'), 'lucifara': W('point', 'cross', '#d8b050'), 'taika': dict(hem_shape='tatter'), 'mary_sue': W('point', 'star', '#d8b050'), 'savior': W('swallow', 'cross', '#d8b878'),
    'gokuka': W('tatter', 'bloom', '#5a3a80'), 'merlinus': W('point', 'rune', '#d8a850', '#3ad8d8'), 'arcana': W('swallow', 'star', '#d8b050'), 'hakyoku': W('point', 'rune', '#c8ccdc', '#a890ff'),
    'shinra': dict(hem_shape='step', glyph='bloom', glyph_col='#8a94b8'), 'ain_sof_aur': W('swallow', 'dream', '#d8b860', '#8ac8ff'), 'angra_mainyu': W('tatter', 'bloom', '#6e7280', '#8a8e9c'), 'magna_mater': W('swallow', 'leaf', '#dcc07a', '#8ab06a'),
    'ouroboros': W('step', 'moon', '#d0b060'), 'miyohime': W('swallow', 'bloom', '#e8cc88', '#f29ab4'), 'innocence': W('point', 'bloom', '#d8b060'), 'cursed_love': W('tatter', 'bloom', '#8a2038', '#e04a6a'),
    'relentless_research': W('step', 'cross', '#5ac0b0'), 'fallen_savior': W('tatter', 'cross', '#c8a050'), 'sweet_pact': W('tatter', 'lamp', '#d8a850'), 'yggdrasil_avatar': W('point', 'leaf', '#a8c860'),
}


for _k in 'juno leohart phronophoros axiom verinoea gozo clemens shirin kinsei riha tenki savior mary_sue fallen_savior ain_sof_aur lucifara huang_linghua ferdinand berit ouroboros'.split(): WEAR[_k]['greave'] = True
