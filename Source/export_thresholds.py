# Writes the threshold strip textures: 16 x 48 px of art in the middle of a tile, 128 px a tile.
# Run from the folder that holds walls.py (the mock-up scripts).
import math, os
MOD = 'D:/SteamLibrary/steamapps/common/RimWorld/Mods/StarshipInteriors'
OUT = MOD + '/Textures/Things/Building/StarshipInteriors/Thresholds'
src = open('walls.py').read()
exec(src[:src.index('def draw(style, cells, cols, rows):')])

def resample(px, W=128):
    out = []
    for y in range(W):
        for x in range(W):
            s = [px[int((y+dy)*48/W)*48 + int((x+dx)*48/W)] for dx in (.25, .75) for dy in (.25, .75)]
            a = sum(p[3] for p in s)
            out.append([sum(p[i]*p[3] for p in s)//a for i in range(3)] + [a//4] if a else [0, 0, 0, 0])
    return out

def pixel(kind, style, x, y, cap_a, cap_b):
    """x is -8..7 across the seam, y is 0..47 along it. Everything repeats every 48, so pieces join."""
    t = y/48                                                     # blend the grain so the ends meet
    base = [a*(1-t) + b*t for a, b in zip(metal(style, x + 300, y + 138), metal(style, x + 300, y + 90))]
    if x in (-8, 7) or (cap_a and y == 0) or (cap_b and y == 47): return shade(base, -34)
    if x == -7 or (cap_a and y == 1): c = shade(base, 24)
    elif x == 6 or (cap_b and y == 46): c = shade(base, -14)
    else: c = shade(base, 4)
    inside = (not cap_a or y > 3) and (not cap_b or y < 44)
    if kind == 'grooved':
        if inside:
            if x in (-4, 0, 3): c = shade(base, -30)
            elif x in (-3, 1, 4): c = shade(base, 20)
        return c
    if -4 <= x <= 3 and inside:
        k = (y + x) % 8
        if k < 2: c = shade(base, 27)
        elif k < 3: c = shade(base, -24)
    if style == 'industrial' and x in (-6, -5, 4, 5) and (not cap_a or y > 2) and (not cap_b or y < 45):
        c = [150, 128, 62] if (y + x) % 12 < 6 else [38, 38, 40]
        if noise(x/3 + 5, y/3 + 8) > .68: c = shade(base, -6)
    return c

def piece(kind, style, horizontal, cap_a, cap_b):
    px = [[0, 0, 0, 0] for _ in range(48*48)]
    for along in range(48):
        for across in range(16):
            c = clamp(pixel(kind, style, across - 8, along, cap_a, cap_b)) + [255]
            x, y = (along, 16 + across) if horizontal else (16 + across, along)
            px[y*48 + x] = c
    return resample(px)

for Set, style in (('Brushed', 'brushed'), ('Industrial', 'industrial')):
    os.makedirs(f'{OUT}/{Set}', exist_ok=True)
    for kind in ('grooved', 'tread'):
        for o, horizontal in (('H', True), ('V', False)):
            for name, a, b in (('mid', False, False), ('start', True, False), ('end', False, True), ('single', True, True)):
                rgba(f'{OUT}/{Set}/thr_{kind}_{o}_{name}.png', 128, 128, piece(kind, style, horizontal, a, b))
        # One single piece per facing, for the menu icon, ghost and blueprint.
        for facing, horizontal in (('north', True), ('south', True), ('east', False), ('west', False)):
            rgba(f'{OUT}/{Set}/{kind}_{facing}.png', 128, 128, piece(kind, style, horizontal, True, True))
print('thresholds written')
