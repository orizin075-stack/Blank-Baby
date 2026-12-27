"""cosmosbake.py: the skies of the great arts (cosmos/head, a, b) made into the two programs the game loads."""
import os
H = os.path.dirname(os.path.abspath(__file__)); D = H + '/../../neoforge1211patch/overlay/assets/oror_supreme_bosses/shaders/core/'
head = open(H + '/cosmos/head.glsl', encoding='utf8').read()
U = [('Kind', 1, [0]), ('Clock', 1, [0]), ('Age', 1, [0]), ('Seed', 1, [1]), ('Tint', 4, [1, 1, 1, 1]), ('Other', 4, [1, 1, 1, 0]), ('CamP', 3, [0, 0, 0]), ('CamX', 3, [1, 0, 0]), ('CamY', 3, [0, 1, 0]), ('CamZ', 3, [0, 0, 1]), ('Lens', 2, [.6, 1.7])]
for k in 'ab':
    s = open(H + '/cosmos/%s.glsl' % k, encoding='utf8').read(); assert s.count('#moj_import <oror_supreme_bosses:cosmos.glsl>') == 1
    open(D + 'oror_cosmos_%s.fsh' % k, 'w', encoding='utf8').write(s.replace('#moj_import <oror_supreme_bosses:cosmos.glsl>', head))
    open(D + 'oror_cosmos_%s.json' % k, 'w').write('{\n  "vertex": "oror_supreme_bosses:oror_screen",\n  "fragment": "oror_supreme_bosses:oror_cosmos_%s",\n  "samplers": [],\n  "uniforms": [\n%s\n  ]\n}\n' % (k, ',\n'.join('    { "name": "%s", "type": "float", "count": %d, "values": [ %s ] }' % (n, c, ', '.join('%.1f' % x for x in v)) for n, c, v in U)))
print('baked')
