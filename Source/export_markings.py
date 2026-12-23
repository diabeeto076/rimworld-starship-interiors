# Writes the deck marking textures: the two bars, the menu icon and one picture per letter.
# Run from the folder that holds walls.py (the mock-up scripts).
import os
MOD = 'D:/SteamLibrary/steamapps/common/RimWorld/Mods/StarshipInteriors'
TEX = MOD + '/Textures/Things/Building/StarshipInteriors'
src = open('walls.py').read()
exec(src[:src.index('def draw(style, cells, cols, rows):')])
# 5 x 7 dots per character.
FONT = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-./!?#', """
01110 10001 10001 11111 10001 10001 10001
11110 10001 10001 11110 10001 10001 11110
01111 10000 10000 10000 10000 10000 01111
11110 10001 10001 10001 10001 10001 11110
11111 10000 10000 11110 10000 10000 11111
11111 10000 10000 11110 10000 10000 10000
01111 10000 10000 10111 10001 10001 01111
10001 10001 10001 11111 10001 10001 10001
11111 00100 00100 00100 00100 00100 11111
00111 00010 00010 00010 00010 10010 01100
10001 10010 10100 11000 10100 10010 10001
10000 10000 10000 10000 10000 10000 11111
10001 11011 10101 10101 10001 10001 10001
10001 11001 10101 10011 10001 10001 10001
01110 10001 10001 10001 10001 10001 01110
11110 10001 10001 11110 10000 10000 10000
01110 10001 10001 10001 10101 10010 01101
11110 10001 10001 11110 10100 10010 10001
01111 10000 10000 01110 00001 00001 11110
11111 00100 00100 00100 00100 00100 00100
10001 10001 10001 10001 10001 10001 01110
10001 10001 10001 10001 10001 01010 00100
10001 10001 10001 10101 10101 10101 01010
10001 10001 01010 00100 01010 10001 10001
10001 10001 01010 00100 00100 00100 00100
11111 00001 00010 00100 01000 10000 11111
01110 10001 10011 10101 11001 10001 01110
00100 01100 00100 00100 00100 00100 01110
01110 10001 00001 00010 00100 01000 11111
11110 00001 00001 01110 00001 00001 11110
00010 00110 01010 10010 11111 00010 00010
11111 10000 11110 00001 00001 10001 01110
00110 01000 10000 11110 10001 10001 01110
11111 00001 00010 00100 01000 01000 01000
01110 10001 10001 01110 10001 10001 01110
01110 10001 10001 01111 00001 00010 01100
00000 00000 00000 11111 00000 00000 00000
00000 00000 00000 00000 00000 01100 01100
00001 00001 00010 00100 01000 10000 10000
00100 00100 00100 00100 00100 00000 00100
01110 10001 00001 00010 00100 00000 00100
01010 01010 11111 01010 11111 01010 01010
""".strip().split('\n')))
FONT = {k: v.split() for k, v in FONT.items()}
assert len(FONT) == 42 and all(len(v) == 7 and all(len(r) == 5 for r in v) for v in FONT.values())

for Set, paint in (('Brushed', (196, 204, 214)), ('Industrial', (168, 143, 66))):
    def ink(x, y, seed=0):
        return list(paint) + [217 if noise(x/10 + 3 + seed, y/10 + 8) < .76 else 128]
    os.makedirs(f'{TEX}/Markings/{Set}', exist_ok=True)
    for n, (ch, rows) in enumerate(FONT.items()):
        px = [[0, 0, 0, 0] for _ in range(128*128)]
        for y in range(112):
            for x in range(80):
                if rows[y//16][x//16] == '1': px[(y+8)*128 + x+24] = ink(x, y, n*7)
        rgba(f'{TEX}/Markings/{Set}/g_{ord(ch)}.png', 128, 128, px)
    bars = [ink(x, y) if 13 <= x < 115 and (19 <= y < 27 or 101 <= y < 109) else [0, 0, 0, 0]
            for y in range(128) for x in range(128)]
    rgba(f'{TEX}/Decals/{Set}_deck_number.png', 128, 128, bars)
    icon = [list(p) for p in bars]
    k = 76/11*128/96                                        # "03", as a new marking reads
    k = min(k, 8)
    for y in range(128):
        for x in range(128):
            gx, gy = x + .5 - (128 - 11*k)/2, y + .5 - (128 - 7*k)/2
            if 0 <= gx < 11*k and 0 <= gy < 7*k:
                i, lx = divmod(gx/k, 6)
                if lx < 5 and FONT['03'[int(i)]][int(gy/k)][int(lx)] == '1': icon[y*128 + x] = ink(x, y, 5)
    rgba(f'{TEX}/Decals/{Set}_deck_number_icon.png', 128, 128, icon)
print('markings written')
