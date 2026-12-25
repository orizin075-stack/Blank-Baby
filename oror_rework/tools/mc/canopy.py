"""canopy.py (r114, the user: "なんかごっちゃになってる　微妙に統一感が無い"): what is stretched or laid over a stall, a shop's front, a market's counter: in every country one thing, so that a town's stalls are of a piece and no country's are another's.
The striped cloth is the west's alone. Wa has boards with an indigo curtain hung from their edge, the court's city shingles and reed blinds, the middle kingdom mats and a red cloth ... A cover runs in rows from its back to its front;
the last row hangs a block lower (or, of boards, carries the curtain under it)."""
SL = lambda w, t='top': '%s_slab[type=%s,waterlogged=false]' % (w, t)
# the body of the cover; what hangs in front: main, every third, the middle
OF = {'folk': None,
      'folk_wa': (SL('dark_oak'), ('blue_wool', 'blue_wool', 'white_wool')),
      'folk_heian': (SL('spruce'), ('bamboo_mosaic', 'bamboo_mosaic', 'bamboo_mosaic')),
      'folk_kara': (SL('deepslate_tile'), ('red_wool', 'red_wool', 'red_wool')),
      'folk_sand': ('white_wool', ('orange_wool', 'orange_wool', 'orange_wool')),
      'folk_terra': (SL('mangrove'), ('orange_wool', 'white_wool', 'cyan_wool')),
      'folk_snow': (SL('dark_oak'), ('white_wool', 'red_wool', 'white_wool')),
      'folk_jungle': (SL('bamboo_mosaic'), ('green_wool', 'green_wool', 'yellow_wool')),
      'dark': ('black_wool', ('purple_wool', 'purple_wool', 'black_wool')),
      'dark_ash': ('black_wool', ('red_wool', 'red_wool', 'orange_wool')),
      'dark_ice': ('white_wool', ('cyan_wool', 'cyan_wool', 'light_blue_wool'))}

# a booth of its own has a little roof with two sides, of these
ROOF = {'folk_wa': 'dark_oak', 'folk_heian': 'spruce', 'folk_kara': 'deepslate_tile', 'folk_terra': 'mangrove', 'folk_snow': 'dark_oak', 'folk_jungle': 'bamboo_mosaic'}


def country(k): return (k.P if hasattr(k, 'P') else k).get('dir', 'folk')


def cover(k, u, n, front, cols=('red_wool', 'white_wool')):
    """The u-th of n along it, of its body or of its front."""
    o = OF.get(country(k))
    if o is None: return cols[u % 2]
    return o[0] if not front else o[1][2] if n > 3 and u in ((n - 1) // 2, n // 2) else o[1][1] if u % 3 == 1 else o[1][0]


def plain(k):
    """Boards and mats lie flat and carry their curtain under the edge; cloth sags over it."""
    o = OF.get(country(k)); return o is not None and 'slab' in o[0]


POT, CANDLE = 'decorated_pot[cracked=false,facing=south,waterlogged=false]', 'candle[candles=%d,lit=false,waterlogged=false]'
UP = 'barrel[facing=up,open=false]'
# what is sold: on the counter, and before or under it
SELL = {'folk': (('cake[bites=0]', 'potted_red_tulip', CANDLE % 3), ('hay_block[axis=y]', 'melon', 'pumpkin', UP)),
        'folk_wa': ((POT, 'potted_bamboo', CANDLE % 2), (UP, 'hay_block[axis=y]', 'dried_kelp_block', UP)),
        'folk_heian': ((POT, 'potted_fern', POT), (UP, 'hay_block[axis=y]', 'white_wool', UP)),
        'folk_kara': ((POT, 'potted_bamboo', POT), (UP, 'dried_kelp_block', 'red_wool', 'melon')),
        'folk_sand': ((POT, POT, 'potted_cactus'), ('melon', UP, 'orange_wool', 'red_sand')),
        'folk_terra': ((POT, 'potted_cactus', POT), ('hay_block[axis=y]', 'pumpkin', 'terracotta', UP)),
        'folk_snow': ((CANDLE % 2, 'potted_fern', POT), (UP, 'honeycomb_block', 'white_wool', 'spruce_log[axis=x]')),
        'folk_jungle': (('potted_blue_orchid', POT, 'potted_fern'), ('melon', 'bamboo_block[axis=y]', UP, 'moss_block')),
        'dark': ((POT, 'potted_dead_bush', CANDLE % 1), (UP, 'bone_block[axis=y]' if False else 'red_mushroom_block', 'coal_block', UP)),
        'dark_ash': ((POT, 'potted_crimson_fungus', CANDLE % 2), ('raw_iron_block', 'coal_block', UP, 'magma_block')),
        'dark_ice': ((CANDLE % 3, POT, 'potted_blue_orchid'), ('white_wool', UP, 'packed_ice', 'dried_kelp_block'))}


def sell(k): return SELL[country(k)]
