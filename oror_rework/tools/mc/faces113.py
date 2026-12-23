"""faces113.py: (r113, the user: "顔に特徴無さすぎるからもうちょい個性がそれぞれ欲しいかな", then the whole of the settings again: "読み直して姿かたち
能力分析し直し") one face each, from docs/character_settings_r113.txt. The eyes stay as the user's two pictures have them (two high, white outside,
the iris inside, no lash, no line, no light); what differs is the fringe, the brow in the gap over the iris, the set of the
lid, the colours of each iris, scars, marks and moles, the fall of the hair behind, and what is worn in it.

r1..r5   rows of the fringe ('#' hair, '.' open), a pixel a character, as seen from the front: left = the character's right
hair, tip, streak {column: colour}
er, el   the character's right and left iris: (upper, lower)
lid      half, sharp, droop; shut 'l' or 'r'
brow     (kind, colour): flat, angry, sad, arch, thick, raise - seen where the fringe is open
marks    (x, y, colour, share over the skin)
back     long, bob, short, uneven (left past the shoulder), braid, bun, tail, twin; len: how far below the neck
orn      what is worn in the hair or on the face"""

FULL = '########'


def F(r3, r4='........', r5='........', **k): return dict(k, r3=r3, r4=r4, r5=r5)


K = '#1e1a1e'
LOOK = {
    # ------------------------------------------------------------------------------------ the people of the realm, from the texts
    'hanaen': F('#..##.##', '#......#', hair='#6a1c38', tip='#a8386a', er=('#6a3a10', '#d89a34'), el=('#6a3a10', '#d89a34'), lid='sharp', brow=('raise', '#4a1226'),
                marks=[(6, 6, '#b8503a', .55), (7, 6, '#b8503a', .35)], back='braid', len=15, orn=[('tie', '#d8402a')]),
    'shirin': F('#..#.#.#', '#......#', r2='#.##.###', hair='#2c2c32', streak={1: '#d8a040', 4: '#d8a040', 6: '#b88430'}, er=('#50607a', '#a8c8e8'), el=('#8a2a14', '#f0a030'), brow=('angry', '#1a1a1e'),
                marks=[(0, 5, '#8a93a8', .5), (1, 6, '#8a93a8', .4)], back='short'),
    'qualia': F('##.##..#', '#..#...#', '#.......', hair='#b4c4e8', tip='#dce6ff', er=('#5a2aa0', '#b48cff'), el=('#c8b8ff', '#6a48c8'), lid='half', back='uneven', len=5, orn=[('pencil', '#e0b050')]),
    'byakuto': F('##....##', '#......#', '#......#', r2='###..###', hair='#26305c', tip='#f0ecf2', er=('#8a7430', '#f4e2a0'), el=('#8a7430', '#f4e2a0'),
                 marks=[(0, 7, '#8ad0e8', .5), (7, 7, '#8ad0e8', .5)], back='tail', len=16, orn=[('tie', '#f0ecf2'), ('closed', '#7a5a68')]),
    'rurika': F('##.##.##', '#..#...#', '#......#', hair='#16352a', streak={0: '#c02a34', 7: '#c02a34', 3: '#8a2230'}, er=('#7a3a0a', '#f0a028'), el=('#4a2a8a', '#f0a028'), lid='sharp', brow=('angry', '#0e241c'), back='bob'),
    'grete': F('##.##.##', '#......#', '#......#', hair='#f0d4de', tip='#fff0f6', er=('#7a5ab8', '#d0b0f8'), el=('#7a5ab8', '#d0b0f8'), back='long', len=21, side='#......#'),
    'juno': F('#..#..##', '#...#..#', hair='#cdbf98', er=('#1e3058', '#a8d4f0'), el=('#a8d4f0', '#4a78b0'), brow=('flat', '#9a8a64'), back='short', orn=[('pin', '#e0b848')]),
    'leohart': F('#......#', r2='#.#.##.#', hair='#a8502a', tip='#c8703a', er=('#1e5a38', '#4ac078'), el=('#8a5a10', '#f4c840'), brow=('thick', '#6a2c14'), marks=[(5, 3, '#e8b8a0', 1), (6, 2, '#a04a3a', .5)], back='short'),
    'chiho': F('##.#..##', '#......#', hair='#6e4226', er=('#3a6a2a', '#8ac850'), el=('#3a6a2a', '#8ac850'), brow=('arch', '#4e2c18'), marks=[(1, 6, '#b86a4a', .35), (6, 6, '#b86a4a', .35)], back='braid', len=15, orn=[('tie', '#4f8a48')]),
    'lyselia': F('#..#..##', '#..#...#', r2='####.###', hair='#a84a2a', tip='#a8c878', er=('#4a2440', '#a86a80'), el=('#4a2440', '#a86a80'), marks=[(0, 5, '#a87850', .55), (0, 6, '#a87850', .4), (7, 5, '#a87850', .4), (7, 6, '#a87850', .55), (1, 7, '#a87850', .35)],
                 back='tail', len=14, orn=[('tie', '#a8c860')]),
    'fioretta': F('##.#..##', '#...#..#', '#......#', hair='#1a2644', tip='#30507a', er=('#0e6a68', '#48d8c8'), el=('#0e6a68', '#48d8c8'), brow=('flat', '#101a30'), back='uneven', len=8, orn=[('twig', '#7a5a34'), ('leaf', '#5ac08a')]),
    'shiori': F('###..#.#', '#......#', r2='####.###', hair='#d8c8ee', tip='#f0e8fa', er=('#0e0c12', '#3a3444'), el=('#0e0c12', '#3a3444'), lid='sharp', brow=('arch', '#a894c4'), back='long', len=18, orn=[('mole', '#3a2430', 6.1, 6.5)]),
    'sephilia': F('#..##..#', '#......#', hair='#22308a', tip='#7ac850', er=('#5a7a10', '#d4ec48'), el=('#5a7a10', '#d4ec48'), marks=[(0, 4, '#b8d060', .55), (0, 5, '#b8d060', .4), (7, 4, '#b8d060', .55), (7, 5, '#b8d060', .4), (7, 6, '#b8d060', .3)],
                  back='long', len=16, orn=[('sprout', '#8ad860')]),
    'sakuma': F('#......#', r2='##....##', hair='#74685a', er=('#5a3410', '#b87a2a'), el=('#5a3410', '#b87a2a'), brow=('thick', '#4a4036'), back='short', orn=[('shroom', '#c8583a', -2.4), ('shroom', '#e0c8a0', 1.6)]),
    'serephia': F('##.##.##', '#..##..#', hair='#8a9ab4', tip='#c4cede', er=('#3a2266', '#8a62c8'), el=('#3a2266', '#8a62c8'), lid='droop', back='long', len=11, orn=[('shroom', '#b8a0e0', 3.0)]),
    'orvio': F('#..#####', '#..#####', '#....###', hair='#141a2c', streak={6: '#1c5a48', 3: '#1a4438'}, tip='#2a7a5e', er=('#6a5418', '#e0bc50'), el=('#8a7a40', '#f0e4a0'), marks=[(0, 6, '#e8eef0', .6), (1, 7, '#e8eef0', .6), (2, 7, '#e8eef0', .4)], back='bob'),
    'phronophoros': F('##.##.##', '#...#..#', '#......#', hair='#c0d2ec', tip='#eef4ff', er=('#1e2f9a', '#e8c452'), el=('#1e2f9a', '#e8c452'), back='long', len=18, orn=[('pin', '#e8cc6a')]),
    'axiom': F('#.#.##.#', '#..#...#', hair='#5e6078', tip='#8a7ac0', er=('#6a86b0', '#e0f0ff'), el=('#6a86b0', '#e0f0ff'), brow=('flat', '#3e4056'), marks=[(6, 6, '#6aa0e0', .4), (7, 5, '#6aa0e0', .4)], back='long', len=14),
    'mangan': F('##.##.##', '#...#..#', '#......#', hair='#ffc6dc', streak={1: '#b8dcff', 3: '#dcc0ff', 6: '#fff0c8'}, tip='#c0b8ff', er=('#6a2ab0', '#ff9ae8'), el=('#6a2ab0', '#ff9ae8'), back='long', len=20, orn=[('pin', '#ffe08a')]),
    'verinoea': F('##....##', '#......#', r2='###..###', hair='#121118', streak={2: '#d8b04a'}, er=('#8a4a0a', '#f8b840'), el=('#8a4a0a', '#f8b840'), lid='sharp', brow=('arch', '#0a0a0e'), back='long', len=17),
    'metsuen': F('##.##.##', '#..##..#', '#......#', hair='#d2d0d8', tip='#a4a0b0', er=('#16141a', '#d82838'), el=('#16141a', '#d82838'), lid='droop', back='long', len=18),
    # ------------------------------------------------------------------------------------ the people made for the realm
    'mirei': F('##.#..##', '#......#', hair='#7a5236', er=('#4a2e1a', '#a87848'), el=('#4a2e1a', '#a87848'), brow=('arch', '#5a3a24'), back='bob', orn=[('pin', '#c84a3a')]),
    'gozo': F('........', r1='##....##', r2='#......#', hair='#2a221e', er=('#2a1810', '#6a4028'), el=('#2a1810', '#6a4028'), brow=('angry', '#1a1410'), marks=[(6, 3, '#e8b8a0', .8), (6, 6, '#e8b8a0', .7), (5, 7, '#e8b8a0', .5)], back='short'),
    'noel': F('#..##.##', '#..#...#', r2='###.####', hair='#ecd08a', er=('#2a5ab0', '#7ac0ff'), el=('#2a5ab0', '#7ac0ff'), brow=('raise', '#b89850'), back='tail', len=9, orn=[('tie', '#3a5aa0'), ('mole', '#a86a4a', 1.8, 6.5)]),
    'togo': F('#......#', r2='########', hair='#2e2826', er=('#2e2018', '#6a4a30'), el=('#2e2018', '#6a4a30'), brow=('thick', '#1e1816'), marks=[(6, 6, '#f0ead8', .9), (6, 5, '#f0ead8', 0)], back='short'),
    'tomari': F('#..##..#', '#......#', hair='#a0643a', er=('#4e2e18', '#a06a3a'), el=('#4e2e18', '#a06a3a'), lid='droop', brow=('sad', '#7a4626'), back='bun'),
    'kinsei': F('........', r1='#.....##', r2='#......#', hair='#221e28', streak={6: '#8a8494'}, er=('#7a5010', '#e0a838'), el=('#7a5010', '#e0a838'), lid='sharp', brow=('raise', '#16121a'), back='short'),
    'lunaria': F('###..###', '##....##', '#......#', hair='#46367a', tip='#a890e0', er=('#6a48a8', '#d8b8ff'), el=('#6a48a8', '#d8b8ff'), lid='half', marks=[(3, 3, '#f0e0a0', .9), (4, 3, '#f0e0a0', .9)], back='long', len=12),
    'iroha': F('##.##..#', '#...#..#', hair='#f0a060', streak={1: '#5ab8e8'}, tip='#5ab0e0', er=('#1e7a68', '#6ae0c0'), el=('#1e7a68', '#6ae0c0'), marks=[(1, 6, '#4aa0e8', .75), (6, 7, '#f0c040', .8), (7, 6, '#e85a8a', .7)], back='twin', len=8),
    'homura': F('#.#..#.#', '#......#', hair='#c04424', tip='#ffb050', er=('#a04a0a', '#ffb040'), el=('#a04a0a', '#ffb040'), brow=('angry', '#7a2410'), marks=[(1, 6, '#3a2e2a', .45), (6, 7, '#3a2e2a', .3)], back='short'),
    'genzo': F('#......#', r2='##....##', hair='#e4e4e6', er=('#3a525e', '#7a9aa8'), el=('#3a525e', '#7a9aa8'), lid='droop', brow=('thick', '#f4f4f4'), marks=[(0, 5, '#8a5a3a', .35), (7, 5, '#8a5a3a', .35)], back='short'),
    'mitsuba': F('##.##.##', '#..#...#', hair='#f0c04a', tip='#d89a2a', er=('#8a5a0a', '#f0b838'), el=('#8a5a0a', '#f0b838'), marks=[(1, 6, '#c07a4a', .5), (6, 6, '#c07a4a', .5), (2, 6, '#c07a4a', .2), (5, 6, '#c07a4a', .2)], back='twin', len=11),
    'sawarabi': F('#..#.###', '#...#..#', hair='#443430', er=('#12685e', '#40c8b0'), el=('#12685e', '#40c8b0'), brow=('raise', '#2c201c'), marks=[(6, 6, '#f8f0dc', .95)], back='tail', len=11, orn=[('tie', '#f0c050')]),
    'clemens': F('#..##..#', r2='##.##.##', hair='#d8d8e0', er=('#4a5a78', '#9ab0cc'), el=('#4a5a78', '#9ab0cc'), lid='droop', brow=('sad', '#b8b8c4'), marks=[(0, 6, '#a07a68', .4), (7, 6, '#a07a68', .4)], back='short'),
    'kuro': F('#####.##', '####...#', '###....#', hair='#201e28', er=('#6a4a14', '#c89a40'), el=('#6a4a14', '#c89a40'), lid='sharp', back='short'),
    # ------------------------------------------------------------------------------------ the gods, from the texts
    'kokuhaku': F('##.##.##', '#..#...#', hair='#f6f7fc', tip='#e2e6f2', er=('#16307a', '#3a6ae0'), el=('#8a6210', '#f4c440'), lid='sharp', brow=('flat', '#c0c6d8'), back='long', len=21),
    'riha': F('##.#..##', '#...#..#', hair='#fdfdff', tip='#f4eef8', er=('#4a94dc', '#ffd866'), el=('#4a94dc', '#ffd866'), back='long', len=14, orn=[('flower', '#ff9ac0'), ('bell', '#f0c850')]),
    'tenki': F('#......#', '#......#', r1='###..###', r2='##....##', hair='#f4e8c8', tip='#fff8e8', er=('#2a56b8', '#ffd24a'), el=('#2a56b8', '#ffd24a'), lid='sharp', brow=('angry', '#c8a860'), marks=[(3, 2, '#f0b828', 1), (4, 2, '#f0b828', 1), (3, 3, '#f0b828', .5), (4, 3, '#f0b828', .5)], back='long', len=17),
    'berit': F('#..##.##', '#..#...#', r2='###.####', hair='#22222c', streak={1: '#a8aab8', 5: '#6a6c7a'}, tip='#8a8c9a', er=('#7a3e08', '#e09028'), el=('#7a3e08', '#e09028'), lid='sharp', brow=('raise', '#14141a'), back='tail', len=17, orn=[('tie', '#c8963c')]),
    'elseria': F('##.##.##', '#......#', '#......#', hair='#e6e6fa', tip='#c4bcf0', er=('#1e5ab8', '#6ac8ff'), el=('#1e5ab8', '#6ac8ff'), back='long', len=24, orn=[('star', '#d8e4ff')]),
    'valeria': F('#..#..##', '#......#', r2='##.#####', hair='#17161c', er=('#7a4208', '#f0a030'), el=('#7a4208', '#f0a030'), lid='sharp', brow=('angry', '#0e0d12'), marks=[(6, 6, '#3a3634', .5), (7, 6, '#3a3634', .3)], back='tail', len=15, high=True, orn=[('tie', '#c88a3a')]),
    'huang_linghua': F('##.#..##', '#......#', r2='####.###', hair='#fbfbff', tip='#ece6f4', er=('#7a1a58', '#d860a8'), el=('#7a1a58', '#d860a8'), lid='half', brow=('arch', '#c8c0d0'), back='long', len=17),
    'ferdinand': F('........', r1='##....##', r2='#......#', hair='#9aa0ac', er=('#1e4a8a', '#58a8e8'), el=('#1e4a8a', '#58a8e8'), brow=('arch', '#6e7480'), marks=[(2, 6, '#8a909c', 1), (3, 6, '#9aa0ac', 1), (4, 6, '#9aa0ac', 1), (5, 6, '#8a909c', 1), (3, 7, '#8a909c', .9), (4, 7, '#8a909c', .9)], back='short'),
    'nortia': F('##.##..#', '#...#..#', '#......#', hair='#fbe9b8', tip='#ffd8a0', er=('#e03a5a', '#4ab8ff'), el=('#30b868', '#ffd040'), brow=('raise', '#d8b870'), marks=[(6, 6, '#f0b838', .8)], back='bob'),
    'lucifara': F('###...##', '#......#', r2='####.###', hair='#f2e8d2', tip='#fff6e6', er=('#5a0614', '#e02a48'), el=('#5a0614', '#e02a48'), lid='sharp', brow=('arch', '#c0ae88'), back='long', len=20, orn=[('mole', '#5a2030', 6.1, 6.6)]),
    'taika': F('#......#', r2='#.#..#.#', hair='#241416', tip='#8a1c22', streak={2: '#6a161c', 5: '#6a161c'}, er=('#8a0e12', '#ff4a34'), el=('#8a0e12', '#ff4a34'), brow=('angry', '#140a0c'), marks=[(1, 6, '#b86a50', .55)], back='short'),
    'mary_sue': F('##.#..##', '#..#...#', hair='#b8823c', tip='#e8bc62', er=('#3a30a8', '#8a86ff'), el=('#3a30a8', '#8a86ff'), brow=('arch', '#8a5a24'), back='long', len=17, orn=[('starpin', '#ffe27a')]),
    'savior': F('#.##..##', '#......#', hair='#f4ead0', er=('#2e62b8', '#f0cc5a'), el=('#2e62b8', '#f0cc5a'), lid='droop', brow=('sad', '#c8b888'), back='short'),
    'gokuka': F('#.##.#.#', '#..##..#', '#.....##', hair='#16131a', streak={0: '#5a3a6e', 3: '#7a2436', 4: '#5a3a6e', 7: '#2a6a50'}, streak_from=3, tip='#7a3a8a', er=('#1e1038', '#6a3ab8'), el=('#1e1038', '#6a3ab8'), marks=[(0, 6, '#3a2a4a', .7), (1, 7, '#3a2a4a', .5), (7, 7, '#3a2a4a', .6)], back='bob'),
    'merlinus': F('##.##.##', '#..#...#', hair='#eef0fb', tip='#d8daf2', er=('#7a5ac0', '#d0b8ff'), el=('#7a5ac0', '#d0b8ff'), brow=('raise', '#b8bad0'), back='long', len=14),
    'arcana': F('##....##', '#......#', '#......#', r2='###..###', hair='#efeaf2', streak={1: '#f4e2a8', 6: '#dcc8f8'}, tip='#d8c4f4', er=('#4a3ab8', '#a89aff'), el=('#4a3ab8', '#a89aff'), lid='droop', back='long', len=20, orn=[('pin', '#dabd72')]),
    'hakyoku': F('##.##.##', '#......#', hair='#dcdaec', tip='#a898e0', er=('#2a1858', '#a47cff'), el=('#2a1858', '#a47cff'), marks=[(0, 5, '#7a5ae0', .3), (0, 6, '#7a5ae0', .3), (1, 7, '#7a5ae0', .3), (7, 5, '#7a5ae0', .3), (7, 6, '#7a5ae0', .3), (6, 7, '#7a5ae0', .3)], back='long', len=15),
    'shinra': F('##.##.##', '#......#', hair='#17141c', er=('#6a0e3a', '#c8407a'), el=('#6a0e3a', '#c8407a'), lid='droop', back='long', len=11, orn=[('flower', '#e4e8f0')]),
    'ain_sof_aur': F('#..##..#', '#......#', r2='##.##.##', hair='#f2eee0', tip='#b8cdf0', er=('#2e1a68', '#e8c048'), el=('#2e1a68', '#e8c048'), brow=('flat', '#c8c0a0'), back='long', len=16),
    'angra_mainyu': F('#.#.##.#', '#..##..#', '#..#...#', hair='#0f0d12', tip='#2a1024', er=('#3a0418', '#c81a30'), el=('#3a0418', '#c81a30'), lid='half', back='long', len=17),
    'magna_mater': F('##....##', '#......#', r2='###..###', hair='#e2cfa2', tip='#f6ebca', er=('#1e6a48', '#5ac890'), el=('#1e6a48', '#5ac890'), lid='droop', brow=('sad', '#b89c68'), back='long', len=20, orn=[('leaf', '#8ac05a')]),
    'ouroboros': F('#.#.#.##', '#......#', hair='#e8e8f4', tip='#a8a4e4', er=('#3a1a78', '#e8bc48'), el=('#3a1a78', '#e8bc48'), lid='sharp', brow=('flat', '#b0b0c8'), back='long', len=15),
    'miyohime': F('##.##.##', '#...#..#', '#......#', hair='#fae8dc', streak={1: '#ffd0dc', 6: '#ffe6a8'}, tip='#ffc8d8', er=('#4a2a98', '#ffe08a'), el=('#4a2a98', '#ffe08a'), back='long', len=17, orn=[('flower', '#ffb0c8'), ('bell', '#f0c850')]),
    'innocence': F('##.#.###', '#..#...#', hair='#e8e6f4', tip='#fff4d8', er=('#3a6ae8', '#8ad8ff'), el=('#8a4ae0', '#ffcc4a'), back='long', len=9),
    'brutality': F('........', r1='#......#', r2='........', hair='#1a1416', er=('#5a1410', '#d0402a'), el=('#5a1410', '#d0402a'), shut='l', brow=('angry', '#120c0c'),
                   marks=[(5, 3, '#c08068', .8), (6, 4, '#c08068', .8), (6, 6, '#c08068', .7), (1, 6, '#c08068', .35), (2, 7, '#c08068', .35), (3, 2, '#c08068', .35)], back='short'),
    'cursed_love': F('########', '#......#', '#......#', hair='#141016', er=('#42081e', '#a8284e'), el=('#42081e', '#a8284e'), lid='droop', back='long', len=20, orn=[('flower', '#8a1a34')]),
    'relentless_research': F('#..##.#.', '#.......', r2='######.#', hair='#dcdfe6', er=('#2e4a48', '#6aa898'), el=('#2e4a48', '#6aa898'), lid='droop', brow=('sad', '#a8acb8'), marks=[(0, 6, '#5a3a2a', .35), (7, 6, '#5a3a2a', .35)], back='bob', short_bob=True),
    'fallen_savior': F('#.#..#.#', '#......#', hair='#a89860', tip='#8a7c50', er=('#2a4058', '#6a90b0'), el=('#2a4058', '#6a90b0'), brow=('sad', '#6a5e38'), marks=[(1, 6, '#5a3a34', .3), (2, 6, '#5a3a34', .3), (5, 6, '#5a3a34', .3), (6, 6, '#5a3a34', .3), (3, 7, '#6a5038', .3), (4, 7, '#6a5038', .3)], back='bob'),
    'sweet_pact': F('##.#..##', '#...#..#', hair='#a8a6a4', tip='#c8c4c0', er=('#7a4a10', '#e8b048'), el=('#7a4a10', '#e8b048'), lid='half', marks=[(x, y, '#f0e4cc' if y == 6 else '#e2d2b4', .97) for y in (6, 7) for x in range(8)], back='long', len=14),
    'yggdrasil_avatar': F('##.##.##', '#...#..#', '#......#', hair='#a4cc74', tip='#eef4c8', er=('#1e7a50', '#6ae0a0'), el=('#1e7a50', '#6ae0a0'), back='long', len=16),
}
