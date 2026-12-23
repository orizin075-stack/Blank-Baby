"""faces113.py: (r113, the user: "顔に特徴無さすぎるからもうちょい個性がそれぞれ欲しいかな", then the whole of the settings again: "読み直して姿かたち
能力分析し直し") one face each, from docs/character_settings_r113.txt. The eyes stay as the user's two pictures have them (two high, white outside,
the iris inside, no lash, no line, no light); what differs is the fringe, the brow in the gap over the iris, the set of the
lid, the colours of each iris, scars, marks and moles, the fall of the hair behind, and what is worn in it.

r1..r5   rows of the fringe ('#' hair, '.' open), a pixel a character, as seen from the front: left = the character's right
hair, tip, streak {column: colour}
er, el   the character's right and left iris: (upper, lower)
lid      droop; shut 'l' or 'r'
brow     a colour: soft, a pixel high, seen where the fringe is open (few: "一部顔が異常にダサいし怖い")
glint    a small light of a second colour in the iris (gold rings, stars): the iris itself one hue, dark over bright
marks    (x, y, colour, share over the skin): faint; scars and moles are fine lines and dots (orn line, mole)
back     long, bob, short, uneven (left past the shoulder), braid, bun, tail, twin; len: how far below the neck
shape    the hair beyond the cube: spiky, fluffy, wavy, frontbraid, fronttail, sidetail, drill, halfup, twinbun, cowlick, floaty
orn      what is worn in the hair or on the face"""

FULL = '########'


def F(r3, r4='........', r5='........', **k): return dict(k, r3=r3, r4=r4, r5=r5)


K = '#1e1a1e'
LOOK = {
    'hanaen': F('##.##.##', '#..#...#', '........', er=('#6a3a10', '#d89a34'), el=('#6a3a10', '#d89a34'), r2='########', hair='#6a1c38', tip='#a8386a', marks=[(6, 7, '#c05a44', 0.34)], back='bob', short_bob=True, orn=[('tie', '#d8402a')], shape='frontbraid'),
    'shirin': F('#.##.#.#', '#......#', '........', er=('#50688a', '#a8c8e8'), el=('#9a3a1a', '#f0a040'), hair='#2c2c32', streak={1: '#c8963c', 6: '#c8963c'}, back='short', shape='spiky'),
    'qualia': F('##.##..#', '#..#...#', '#.......', er=('#5a3aa0', '#b090f4'), el=('#5a3aa0', '#b090f4'), hair='#b4c4e8', tip='#dce6ff', lid='droop', back='uneven', len=5, orn=[('pencil', '#e0b050')], shape='fluffy'),
    'byakuto': F('##....##', '#......#', '#......#', er=('#a08640', '#f0dc98'), el=('#a08640', '#f0dc98'), r2='###..###', hair='#26305c', tip='#f0ecf2', back='tail', len=16, orn=[('tie', '#f0ecf2'), ('closed', '#b8958c')]),
    'rurika': F('##.##.##', '#..#...#', '#......#', er=('#8a4a10', '#f0a83c'), el=('#8a4a10', '#f0a83c'), hair='#16352a', streak={0: '#b83038', 7: '#b83038'}, back='bob'),
    'grete': F('##.##.##', '#......#', '#......#', er=('#7a5ab8', '#d0b0f8'), el=('#7a5ab8', '#d0b0f8'), hair='#f0d4de', tip='#fff0f6', back='long', len=21),
    'juno': F('#.##..##', '#...#..#', '........', er=('#3a6a9a', '#a8d4f0'), el=('#3a6a9a', '#a8d4f0'), hair='#cdbf98', back='short', orn=[('pin', '#e0b848')], shape='cowlick'),
    'leohart': F('#.##.#.#', '#......#', '........', er=('#2a6a44', '#5ac888'), el=('#9a6a1a', '#f0c44a'), hair='#a8502a', tip='#c8703a', back='short', orn=[('line', '#e8c0a8', 6.3, 4.3, 0.22, 1.5, 0.35)], shape='spiky', blush=0.6),
    'chiho': F('##.#..##', '#......#', '........', er=('#4a7a34', '#94d060'), el=('#4a7a34', '#94d060'), hair='#6e4226', back='bob', short_bob=True, orn=[('tie', '#4f8a48')], shape='frontbraid'),
    'lyselia': F('##..#.##', '#..#...#', '........', er=('#5a3050', '#b07a90'), el=('#5a3050', '#b07a90'), hair='#a84a2a', tip='#a8c878', marks=[(0, 7, '#a87850', 0.25), (7, 7, '#a87850', 0.25), (4, 4, '#a87850', 0.12)], back='tail', len=14, orn=[('tie', '#a8c860')], shape='wavy'),
    'fioretta': F('##.#..##', '#...#..#', '#......#', er=('#0e6a68', '#48d8c8'), el=('#0e6a68', '#48d8c8'), hair='#1a2644', tip='#30507a', back='uneven', len=8, orn=[('twig', '#7a5a34'), ('leaf', '#5ac08a')]),
    'shiori': F('###..#.#', '#......#', '........', er=('#241f2c', '#5a5068'), el=('#241f2c', '#5a5068'), hair='#d8c8ee', tip='#f0e8fa', back='long', len=18, orn=[('mole', '#6a4a58', 6.1, 7.25)], shape='halfup'),
    'sephilia': F('##.#..##', '#......#', '........', er=('#6a8a1a', '#cce05a'), el=('#6a8a1a', '#cce05a'), hair='#22308a', tip='#7ac850', marks=[(0, 7, '#b8d060', 0.25), (7, 7, '#b8d060', 0.25)], back='long', len=16, orn=[('sprout', '#8ad860')], shape='wavy'),
    'sakuma': F('##.#.#.#', '#......#', '........', er=('#6a4418', '#b88438'), el=('#6a4418', '#b88438'), hair='#74685a', back='short', orn=[('shroom', '#c8583a', -2.4), ('shroom', '#e0c8a0', 1.6)], shape='cowlick', blush=0.4),
    'serephia': F('##.##.##', '#..##..#', '........', er=('#4a3080', '#9a78d0'), el=('#4a3080', '#9a78d0'), hair='#8a9ab4', tip='#c4cede', lid='droop', back='long', len=11, orn=[('shroom', '#b8a0e0', 3.0)], shape='fluffy'),
    'orvio': F('#.##.#.#', '#..##..#', '........', er=('#8a7030', '#e4c870'), el=('#8a7030', '#e4c870'), hair='#18203a', streak={6: '#1e4e48'}, tip='#2a7a5e', back='bob', short_bob=True),
    'phronophoros': F('##.##.##', '#...#..#', '#......#', er=('#22349a', '#6a84e8'), el=('#22349a', '#6a84e8'), glint='#f4d060', hair='#c0d2ec', tip='#eef4ff', back='long', len=18, orn=[('pin', '#e8cc6a')], shape='floaty'),
    'axiom': F('##.##..#', '#..#...#', '........', er=('#44608e', '#a8cce8'), el=('#44608e', '#a8cce8'), hair='#5e6078', tip='#8a7ac0', back='long', len=14),
    'mangan': F('##.##.##', '#...#..#', '#......#', er=('#6a34b0', '#d090f0'), el=('#6a34b0', '#d090f0'), glint='#fff0c0', hair='#ffc6dc', streak={1: '#b8dcff', 6: '#fff0c8'}, tip='#c0b8ff', back='long', len=20, orn=[('pin', '#ffe08a')], shape='floaty twinbun'),
    'verinoea': F('##....##', '#......#', '#......#', er=('#8a5214', '#f0b04a'), el=('#8a5214', '#f0b04a'), r2='###..###', hair='#16151d', back='long', len=17, orn=[('pin', '#e0b84a')], shape='halfup'),
    'metsuen': F('##.##.##', '#..##..#', '#......#', er=('#6a0c1c', '#d83a4a'), el=('#6a0c1c', '#d83a4a'), hair='#d2d0d8', tip='#a4a0b0', lid='droop', back='long', len=18),
    'mirei': F('##.#..##', '#......#', '........', er=('#5a3a22', '#b0804e'), el=('#5a3a22', '#b0804e'), hair='#7a5236', back='bob', orn=[('pin', '#c84a3a')], shape='halfup'),
    'gozo': F('##.#.#.#', '#......#', '........', er=('#3e281a', '#7a5236'), el=('#3e281a', '#7a5236'), hair='#2a221e', back='short', orn=[('line', '#e8bca4', 1.0, 6.9, 0.2, 1.5, -0.4)], shape='spiky', blush=0.4),
    'noel': F('##..#.##', '#..#...#', '........', er=('#2a5ab0', '#7ac0ff'), el=('#2a5ab0', '#7ac0ff'), hair='#ecd08a', back='tail', len=9, orn=[('tie', '#3a5aa0')], shape='cowlick'),
    'togo': F('#.#..#.#', '#......#', '........', er=('#3a281c', '#7a583a'), el=('#3a281c', '#7a583a'), hair='#2e2826', back='short', shape='spiky', blush=0.5),
    'tomari': F('##.#..##', '#......#', '........', er=('#5e3a22', '#a8744a'), el=('#5e3a22', '#a8744a'), hair='#a0643a', lid='droop', back='bun'),
    'kinsei': F('###..#.#', '#......#', '........', er=('#7a5418', '#d8a448'), el=('#7a5418', '#d8a448'), hair='#2a2632', back='short', blush=0.5),
    'lunaria': F('##.##.##', '#......#', '#......#', er=('#6a48a8', '#cca8f4'), el=('#6a48a8', '#cca8f4'), hair='#46367a', tip='#a890e0', back='long', len=12),
    'iroha': F('##.##..#', '#...#..#', '........', er=('#1e7a68', '#6ae0c0'), el=('#1e7a68', '#6ae0c0'), hair='#f0a060', streak={1: '#5ab8e8'}, tip='#5ab0e0', back='bob', short_bob=True, orn=[('line', '#4aa0e8', 1.4, 7.4, 0.8, 0.4, 0.2), ('line', '#f0b840', 6.6, 7.5, 0.6, 0.4, -0.3)], shape='sidetail'),
    'homura': F('#.#..#.#', '#..#...#', '........', er=('#a04e14', '#ffb04a'), el=('#a04e14', '#ffb04a'), hair='#c04424', tip='#ffb050', back='short'),
    'genzo': F('##.##.##', '#......#', '........', er=('#4a6270', '#8aa8b4'), el=('#4a6270', '#8aa8b4'), hair='#e4e4e6', lid='droop', back='short'),
    'mitsuba': F('##.##.##', '#..#...#', '........', er=('#8a5a0a', '#f0b838'), el=('#8a5a0a', '#f0b838'), hair='#f0c04a', tip='#d89a2a', back='bob', short_bob=True, orn=[('mole', '#c88a5a', 1.2, 7.25), ('mole', '#c88a5a', 1.8, 7.55), ('mole', '#c88a5a', 6.8, 7.25), ('mole', '#c88a5a', 6.2, 7.55)], shape='drill'),
    'sawarabi': F('##..#.##', '#...#..#', '........', er=('#12685e', '#40c8b0'), el=('#12685e', '#40c8b0'), hair='#443430', back='tail', len=11, orn=[('tie', '#f0c050'), ('line', '#f8f0dc', 6.4, 7.45, 1.1, 0.42, -0.25)]),
    'clemens': F('##.#..##', '#......#', '........', er=('#4a5a78', '#9ab0cc'), el=('#4a5a78', '#9ab0cc'), hair='#d8d8e0', lid='droop', back='short'),
    'kuro': F('##.##..#', '#..#...#', '........', er=('#6a4a1a', '#c09a50'), el=('#6a4a1a', '#c09a50'), hair='#201e28', back='short', shape='cowlick', blush=0.5),
    'kokuhaku': F('##.##.##', '#..#...#', '........', er=('#16307a', '#3a6ae0'), el=('#9a7018', '#f0c44a'), hair='#f6f7fc', tip='#e2e6f2', back='long', len=21),
    'riha': F('##.#..##', '#...#..#', '........', er=('#3a84d0', '#8accf8'), el=('#3a84d0', '#8accf8'), glint='#ffe07a', hair='#fdfdff', tip='#f4eef8', back='long', len=14, orn=[('flower', '#ff9ac0'), ('bell', '#f0c850')], shape='fluffy'),
    'tenki': F('###..###', '##....##', '#......#', er=('#2a56b8', '#7aaef0'), el=('#2a56b8', '#7aaef0'), glint='#ffd24a', hair='#f4e8c8', tip='#fff8e8', back='long', len=17, r2='########', shape='wavy', blush=0.5),
    'berit': F('##.##.##', '#..#...#', '........', er=('#8a4e10', '#e0a03a'), el=('#8a4e10', '#e0a03a'), hair='#26262f', streak={1: '#9a9cac'}, tip='#8a8c9a', back='tail', len=17, orn=[('tie', '#c8963c')], shape='cowlick'),
    'elseria': F('##.##.##', '#......#', '#......#', er=('#1e5ab8', '#6ac8ff'), el=('#1e5ab8', '#6ac8ff'), hair='#e6e6fa', tip='#c4bcf0', back='long', len=24, orn=[('star', '#d8e4ff')]),
    'valeria': F('##.#..##', '#......#', '........', er=('#8a5010', '#f0a838'), el=('#8a5010', '#f0a838'), hair='#1c1b22', back='tail', len=15, high=True, orn=[('tie', '#c88a3a')], shape='cowlick'),
    'huang_linghua': F('##.#..##', '#......#', '........', er=('#8a2a68', '#d86ab0'), el=('#8a2a68', '#d86ab0'), hair='#fbfbff', tip='#ece6f4', lid='droop', back='long', len=17, shape='halfup'),
    'ferdinand': F('####...#', '##.....#', '........', er=('#1e4a8a', '#68b0e8'), el=('#1e4a8a', '#68b0e8'), hair='#9aa0ac', back='short', orn=[('line', '#a8adb8', 3.15, 7.25, 1.3, 0.34, 0.16), ('line', '#a8adb8', 4.85, 7.25, 1.3, 0.34, -0.16)], blush=0.5),
    'nortia': F('##.##..#', '#...#..#', '#......#', er=('#c84a9a', '#70d8f0'), el=('#c84a9a', '#70d8f0'), glint='#ffe05a', hair='#fbe9b8', tip='#ffd8a0', back='bob', shape='fluffy'),
    'lucifara': F('###...##', '#......#', '........', er=('#6a0a1c', '#d83a54'), el=('#6a0a1c', '#d83a54'), hair='#f2e8d2', tip='#fff6e6', back='long', len=20, orn=[('mole', '#6a3040', 6.1, 7.25)], shape='wavy'),
    'taika': F('#.##.#.#', '#......#', '........', er=('#8a1a1a', '#f0584a'), el=('#8a1a1a', '#f0584a'), hair='#241416', tip='#8a1c22', streak={2: '#5a161c'}, back='short', shape='spiky', blush=0.4),
    'mary_sue': F('##.#..##', '#..#...#', '........', er=('#4a40b8', '#928eff'), el=('#4a40b8', '#928eff'), hair='#b8823c', tip='#e8bc62', back='long', len=17, orn=[('starpin', '#ffe27a')], shape='halfup wavy'),
    'savior': F('#.##..##', '#......#', '........', er=('#2e62b8', '#88b8ec'), el=('#2e62b8', '#88b8ec'), glint='#f8d868', hair='#f4ead0', lid='droop', back='short', shape='cowlick'),
    'gokuka': F('##.##.##', '#..#...#', '#......#', er=('#33205a', '#7a52b8'), el=('#33205a', '#7a52b8'), hair='#1a1620', tip='#7a3a8a', back='bob', shape='fluffy'),
    'merlinus': F('##.##.##', '#..#...#', '........', er=('#7a5ac0', '#d0b8ff'), el=('#7a5ac0', '#d0b8ff'), hair='#eef0fb', tip='#d8daf2', back='long', len=14, shape='fluffy'),
    'arcana': F('##....##', '#......#', '#......#', er=('#4a3ab8', '#a89aff'), el=('#4a3ab8', '#a89aff'), r2='###..###', hair='#efeaf2', streak={1: '#f4e2a8', 6: '#dcc8f8'}, tip='#d8c4f4', back='long', len=20, orn=[('pin', '#dabd72')], shape='wavy halfup'),
    'hakyoku': F('##.##.##', '#......#', '#......#', er=('#42287e', '#a07cf0'), el=('#42287e', '#a07cf0'), hair='#dcdaec', tip='#a898e0', back='long', len=15),
    'shinra': F('##.##.##', '#......#', '........', er=('#7a1a48', '#d05a8c'), el=('#7a1a48', '#d05a8c'), hair='#1b1820', lid='droop', back='long', len=11, orn=[('flower', '#e4e8f0')]),
    'ain_sof_aur': F('##..#.##', '#......#', '........', er=('#3a2878', '#8a70d0'), el=('#3a2878', '#8a70d0'), glint='#f0cc58', hair='#f2eee0', tip='#b8cdf0', back='long', len=16),
    'angra_mainyu': F('##.#..##', '#......#', '#......#', er=('#5a1024', '#c03a4a'), el=('#5a1024', '#c03a4a'), hair='#131118', tip='#2a1024', lid='droop', back='long', len=17, shape='floaty', blush=0.35),
    'magna_mater': F('##....##', '#......#', '#......#', er=('#1e6a48', '#5ac890'), el=('#1e6a48', '#5ac890'), r2='###..###', hair='#e2cfa2', tip='#f6ebca', lid='droop', back='long', len=20, orn=[('leaf', '#8ac05a')], shape='wavy'),
    'ouroboros': F('#.##..##', '#......#', '........', er=('#42208a', '#8a68d8'), el=('#42208a', '#8a68d8'), glint='#f0cc58', hair='#e8e8f4', tip='#a8a4e4', back='long', len=15, shape='cowlick'),
    'miyohime': F('##.##.##', '#...#..#', '#......#', er=('#5438a8', '#b094f0'), el=('#5438a8', '#b094f0'), glint='#ffe48a', hair='#fae8dc', streak={1: '#ffd0dc', 6: '#ffe6a8'}, tip='#ffc8d8', back='long', len=17, orn=[('flower', '#ffb0c8'), ('bell', '#f0c850')], shape='floaty twinbun'),
    'innocence': F('##.#..##', '#..#...#', '........', er=('#3a6ae0', '#8ad0ff'), el=('#7a50d8', '#c8a0ff'), glint='#ffe48a', hair='#e8e6f4', tip='#fff4d8', back='long', len=9, shape='fluffy cowlick'),
    'brutality': F('#.#..#.#', '........', '........', er=('#4a2018', '#9a4a34'), el=('#4a2018', '#9a4a34'), shut='l', hair='#1a1416', back='short', orn=[('line', '#2e1a14', 6.0, 6.2, 1.9, 0.24, 0), ('line', '#a87058', 5.7, 5.8, 0.24, 3.2, 0.22), ('line', '#a87058', 1.6, 7.2, 0.22, 1.2, -0.5)], blush=0),
    'cursed_love': F('########', '#......#', '#......#', er=('#5a1230', '#b03e60'), el=('#5a1230', '#b03e60'), hair='#17131a', lid='droop', back='long', len=20, orn=[('flower', '#8a1a34')]),
    'relentless_research': F('##.##..#', '#......#', '#.......', er=('#3a5a54', '#80b8a8'), el=('#3a5a54', '#80b8a8'), hair='#dcdfe6', back='bob', short_bob=True, blush=0.4),
    'fallen_savior': F('#.##..##', '#..#...#', '........', er=('#34506c', '#7aa0c0'), el=('#34506c', '#7aa0c0'), hair='#a89860', tip='#8a7c50', lid='droop', back='bob', short_bob=True, shape='spiky', blush=0.3),
    'sweet_pact': F('##.#..##', '#...#..#', '........', er=('#8a5a1a', '#e0b058'), el=('#8a5a1a', '#e0b058'), hair='#a8a6a4', tip='#c8c4c0', marks=[(x, y, '#ecdfc4', .97) for y in (7,) for x in range(8)], back='long', len=14, shape='frontbraid'),
    'yggdrasil_avatar': F('##.##.##', '#...#..#', '#......#', er=('#1e7a50', '#6ae0a0'), el=('#1e7a50', '#6ae0a0'), hair='#a4cc74', tip='#eef4c8', back='long', len=16, shape='wavy'),
}
