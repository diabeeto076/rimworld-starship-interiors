# Writes the Starship Interiors textures from the approved mock-up art (48 px a tile -> 128 px).
import math, random, zlib, struct, os
MOD = 'D:/SteamLibrary/steamapps/common/RimWorld/Mods/StarshipInteriors'
TEX = MOD + '/Textures/Things/Building/StarshipInteriors'
TER = MOD + '/Textures/Terrain/Surfaces/StarshipInteriors'
W_NS = {}
src = open('walls.py').read()
exec(src[:src.index('NEIGHBOURS = ')], W_NS)
read, draw = W_NS['read'], W_NS['draw']
def png(path, w, h, px):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    W_NS['rgba'](path, w, h, px)

def resample(px, w, h, W, H):
    out = []
    for y in range(H):
        for x in range(W):
            s = [px[int((y+dy)*h/H)*w + int((x+dx)*w/W)] for dx in (.25, .75) for dy in (.25, .75)]
            a = sum(p[3] for p in s)
            out.append([sum(p[i]*p[3] for p in s)//a for i in range(3)] + [a//4] if a else [0, 0, 0, 0])
    return out

def save(path, px, tw=1, th=1):
    png(path, 128*tw, 128*th, resample(px, 48*tw, 48*th, 128*tw, 128*th))

def rot(px, n=48):                                  # quarter turn clockwise
    return [px[(n-1-x)*n + y] for y in range(n) for x in range(n)]

SETS = (('Brushed', 'brushed', 'Brushed steel'), ('Industrial', 'industrial', 'Industrial'))
DECALS = ['drain_round', 'drain_square', 'vent_grate', 'pipe_window', 'access_hatch', 'round_hatch',
          'floor_socket', 'hazard_frame']    # deck markings: export_markings.py

for Set, style, folder in SETS:
    d = f"{W_NS['ROOT']}/{folder}"
    # Walls: the game's linked atlas, 4 x 4 cells, piece i counted from the bottom row, padding round each.
    atlas = [[0, 0, 0, 0] for _ in range(512*512)]
    for mask in range(16):
        cells = {(2, 2)} | {c for bit, c in ((1, (2, 1)), (2, (3, 2)), (4, (2, 3)), (8, (1, 2))) if mask & bit}
        canvas = draw(style, cells, 5, 5)
        tile = [canvas[y*240 + x] for y in range(96, 144) for x in range(96, 144)]
        big = resample(tile, 48, 48, 96, 96)
        ox, oy = (mask % 4)*128, (3 - mask//4)*128
        for y in range(128):
            for x in range(128):
                atlas[(oy+y)*512 + ox+x] = big[min(95, max(0, y-16))*96 + min(95, max(0, x-16))]
        if mask == 10: save(f'{TEX}/Walls/{Set}Wall_Icon.png', tile)
    png(f'{TEX}/Walls/{Set}Wall_Atlas.png', 512, 512, atlas)
    # Pipes.
    for name in ('single', 'N', 'E', 'S', 'W', 'NE', 'NS', 'NW', 'ES', 'EW', 'SW', 'NES', 'NEW', 'NSW', 'ESW', 'NESW'):
        save(f'{TEX}/Pipes/{Set}/pipe_{name}.png', read(f'{d}/pipe pieces/pipe_{name}.png')[2])
    halves = ([f'half_{s}' for s in 'NESW'] + [f'half_end_{a}' for a in ('S_E', 'W_S', 'N_W', 'E_N', 'N_E', 'E_S', 'S_W', 'W_N')]
              + [f'half_corner_{k}_{c}' for k in ('outer', 'inner') for c in ('NE', 'NW', 'SE', 'SW')])
    for name in halves:
        save(f'{TEX}/Pipes/{Set}/pipe_{name}.png', read(f'{d}/pipe pieces/pipe_{name}.png')[2])
    # A two-wide menu icon: the two facing halves.
    a, b = read(f'{d}/pipe pieces/pipe_half_S.png')[2], read(f'{d}/pipe pieces/pipe_half_N.png')[2]
    save(f'{TEX}/Pipes/{Set}/wide_icon.png', a[24*48:] + b[:24*48])
    # Decals. The slot drain and the arrow turn.
    for name in DECALS:
        save(f'{TEX}/Decals/{Set}_{name}.png', read(f'{d}/decals/decal_{name}.png')[2])
    ew, ns = read(f'{d}/decals/decal_drain_slot_EW.png')[2], read(f'{d}/decals/decal_drain_slot_NS.png')[2]
    arrow = read(f'{d}/decals/decal_arrow.png')[2]
    for side, px in (('north', ew), ('south', ew), ('east', ns), ('west', ns)):
        save(f'{TEX}/Decals/{Set}_drain_slot_{side}.png', px)
    for side, turns in (('east', 0), ('south', 1), ('west', 2), ('north', 3)):
        px = arrow
        for _ in range(turns): px = rot(px)
        save(f'{TEX}/Decals/{Set}_arrow_{side}.png', px)
    # Lights: switched off is the printed picture, lit is drawn over it.
    for tag, suffix in (('', '_on'), ('_off', '_off')):
        ns, ew = read(f'{d}/light pieces/light_floor_NS{tag}.png')[2], read(f'{d}/light pieces/light_floor_EW{tag}.png')[2]
        for side, px in (('north', ns), ('south', ns), ('east', ew), ('west', ew)):
            save(f'{TEX}/Lights/{Set}FloorLight{suffix}_{side}.png', px)
        save(f'{TEX}/Lights/{Set}WallLight{suffix}.png', read(f'{d}/light pieces/light_wall_front{tag}.png')[2])
    print(Set, 'walls, pipes, decals, lights')

# Doors: 16 pictures from shut to open, for left-right walls (front) and up-down walls (side).
D_NS = {}
src = open('doors.py').read()
exec(src[:src.index('COLS, ROWS')], D_NS)
FRAMES = 16
def over(top, under):
    out = []
    for t, u in zip(top, under):
        a = t[3] + u[3]*(255-t[3])//255
        out.append([(t[i]*t[3] + u[i]*u[3]*(255-t[3])//255)//a for i in range(3)] + [a] if a else [0, 0, 0, 0])
    return out
for Set, style, folder in SETS:
    for n, Wide in ((1, 'Door'), (2, 'WideDoor')):
        for vertical, view in ((False, 'front'), (True, 'side')):
            tw, th = (1, n) if vertical else (n, 1)
            for i in range(FRAMES):
                opening = i/(FRAMES-1)
                if n == 2: door = D_NS['strip2' if vertical else 'front2'](style, opening)[2]
                else: door = D_NS['strip' if vertical else 'front'](style, n, opening)[2]
                pic = over(door, D_NS['rail'](style, n, vertical)[2])
                save(f'{TEX}/Doors/{Set}{Wide}_{view}_{i}.png', pic, tw, th)
                if i == 0:
                    for side in (('east', 'west') if vertical else ('north', 'south')):
                        save(f'{TEX}/Doors/{Set}{Wide}_{side}.png', pic, tw, th)
    print(Set, 'doors')

# Floors: one picture repeats every 16 tiles in the game, so draw 16 x 16 tiles, seamless.
S = 768
rnd = random.Random(7)
grid = [[rnd.random() for _ in range(512)] for _ in range(512)]
def noise(x, y, px, py):
    xi, yi = int(x), int(y); fx, fy = x - xi, y - yi
    fx, fy = fx*fx*(3-2*fx), fy*fy*(3-2*fy)
    g = lambda i, j: grid[(yi+j) % py][(xi+i) % px]
    return (g(0,0)*(1-fx) + g(1,0)*fx)*(1-fy) + (g(0,1)*(1-fx) + g(1,1)*fx)*fy
floor = []
for y in range(S):
    for x in range(S):
        v = (noise(x/128, y/76.8, 6, 10) - .5)*14 + (noise(x/32, y/2, 24, 384) - .5)*11 + (noise(x/8, y/2, 96, 384) - .5)*6
        floor.append([int(116+v), int(122+v), int(131+v), 255])
png(f'{TER}/BrushedSteel.png', 1024, 1024, resample(floor, S, S, 1024, 1024))
px = []
for y in range(S):
    for x in range(S):
        v = ((noise(x/64, y/64, 12, 12) - .5)*18 + (noise(x/12, y/12, 64, 64) - .5)*11 + (noise(x/4, y/4, 192, 192) - .5)*9
             + (noise(x/2, y/2, 384, 384) - .5)*9 + rnd.uniform(-4, 4))
        rust = min(.22, max(0, noise(x/48 + 71, y/48 + 13, 16, 16) + noise(x/8, y/8, 96, 96)*.35 - .98)*1.2)
        c = [89 + v, 94 + v, 101 + v]
        px.append([a*(1-rust) + b*rust for a, b in zip(c, (112, 84, 64))])
def add(x, y, d):
    p = px[(int(y) % S)*S + int(x) % S]
    for i in range(3): p[i] += d
for _ in range(2800):
    x, y, angle = rnd.uniform(0, S), rnd.uniform(0, S), rnd.uniform(0, math.pi)
    length, strength = rnd.uniform(4, 22), rnd.uniform(7, 19)
    for i in range(int(length)):
        fade = math.sin(math.pi*(i + .5)/length)
        add(x + math.cos(angle)*i, y + math.sin(angle)*i, strength*fade)
        add(x + math.cos(angle)*i, y + math.sin(angle)*i + 1, -strength*.6*fade)
for _ in range(2300):
    x, y = rnd.randrange(S), rnd.randrange(S)
    add(x, y, -rnd.uniform(14, 30)); add(x+1, y+1, rnd.uniform(6, 14))
iron = [[max(0, min(255, int(v))) for v in p] + [255] for p in px]
png(f'{TER}/Iron.png', 1024, 1024, resample(iron, S, S, 1024, 1024))
print('floors')
