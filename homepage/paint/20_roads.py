# 20_roads.py: elevated expressways through the city below the block (STYLE=paint only).
# Deck, low side walls, dotted lamps on the walls, pillars down to street level, overhead sign gantries,
# and long-exposure light trails: red tail lights one way, warm head lights the other.
group('Expressways')
RD = psolid('#2A2C44', .1, .5); RWALL = psolid('#3A3A5C', .1, .6); PIL = psolid('#262A40', .1, .7)
LAMP = pribbon('#FFB54A', 9, 3.0, .18); LAMP_DIM = pribbon('#FFB54A', 3.5, 3.0, .18); GANTRY = psolid('#1E2030', .4, .4)
def dim_f(ri, q):
    """trails stay dim where they pass behind the interface (lever, wordmark, home card, nav links)"""
    if UNDER:
        if ri == 5: return .3 if q[0] > 34 else .45            # under the room and behind the lever text
        return 1.0
    if ri == 5: return .25 if q[0] > 26 else .5
    if ri == 4 and q[0] > 38: return .4                        # under the nav links, above the home card
    if ri == 1 and q[1] > 150: return .35
    if ri == 2 and 55 < q[1] < 150: return .35
    return 1.0
def dim_runs(ri, tp):
    runs, cur, cf = [], [tp[0]], dim_f(ri, tp[0])
    for q in tp[1:]:
        f = dim_f(ri, q); cur.append(q)
        if f != cf: runs.append((cf, cur)); cur, cf = [q], f
    runs.append((cf, cur))
    return [(f, r) for f, r in runs if len(r) > 1]
for ri, (pts, w) in enumerate(ROADS):
    sm = smooth_path(pts, 8)
    deck, walls, lamps, pils = [], [], [], []; lamps_dim = []
    for i in range(len(sm) - 1):
        a, b = sm[i], sm[i+1]
        d = b - a; L = Vector((d.x, d.y)).length
        if L < 1e-3: continue
        h = atan2(d.y, d.x); c = (a + b)/2
        nx, ny = -sin(h), cos(h)
        deck.append(((c.x, c.y, c.z - .6), (L + .3, w, 1.2), h))
        for sd in (-1, 1):
            walls.append(((c.x + nx*sd*(w/2 - .2), c.y + ny*sd*(w/2 - .2), c.z + .45), (L + .3, .4, .9), h))
            (lamps if dim_f(ri, (c.x, c.y)) > .6 and not (UNDER and ri in (0, 1)) else lamps_dim).append(((c.x + nx*sd*(w/2 + .02), c.y + ny*sd*(w/2 + .02), c.z + .7), (L + .3, .08, .14), h))
        if i % 3 == 0:
            pils.append(((a.x, a.y, (GZ_ROAD := -78.0) + (a.z - 1.2 + 78.0)/2), (2.2, 2.2, a.z - 1.2 + 78.0), h))
    boxes_mesh('Expressway deck', deck, RD); boxes_mesh('Expressway wall', walls, RWALL)
    if lamps: boxes_mesh('Expressway lamps', lamps, LAMP)
    if lamps_dim: boxes_mesh('Expressway lamps', lamps_dim, LAMP_DIM)
    boxes_mesh('Expressway pillar', pils, PIL)
    # light trails: lanes on both sides of the centre (the two roads the home view looks at get fatter, brighter trails)
    big = ri in VIEW_ROADS
    kr = (1.8 if ri == 4 else 1.7) if big else 1.0; ks = 1.0
    if UNDER and ri in (0, 1, 5): ks *= .45 if ri < 2 else .3     # the under view: calmer behind the card and below the room
    for (off, c, s_, z0) in [(-w*.36, '#FF2A1A', 13, .7), (-w*.22, '#FF3A24', 11, .62), (-w*.12, '#FF5A2A', 8, .8),
                             (w*.14, '#FFF1DA', 7, .6), (w*.26, '#FFD9A0', 6, .66), (w*.38, '#FFB54A', 6, .78)]:
        if UNDER and ri in (0, 1, 5) and abs(abs(off) - w*.24) < w*.03: continue     # under view: four lanes, not a barcode of six
        tp = []
        for i, p in enumerate(sm):
            q = sm[min(i + 1, len(sm) - 1)] - sm[max(i - 1, 0)]
            h = atan2(q.y, q.x)
            tp.append((p.x - sin(h)*off, p.y + cos(h)*off, p.z + z0))
        rr = (.06 if abs(off) > w*.3 else .05)*kr
        for f_, run in dim_runs(ri, tp):
            path('Expressway trail', run, rr*(1 if f_ == 1 else .8), pneon(c, s_*ks*f_), 6)
    # a broad soft glow over each carriageway (long exposure seen through haze): see-through sleeves, nothing at the rim
    if (big or ri in (0, 1, 2, 3)) and not os.environ.get('NOSLEEVE'):
        for (off, c, hs) in [(-w*.25, '#FF3A24', .9), (w*.25, '#FFB870', .6)]:
            tp = []
            for i, p in enumerate(sm):
                q = sm[min(i + 1, len(sm) - 1)] - sm[max(i - 1, 0)]
                h = atan2(q.y, q.x)
                tp.append((p.x - sin(h)*off, p.y + cos(h)*off, p.z + .9))
            for f_, run in dim_runs(ri, tp):
                camera_only(path('Expressway glow', run, w*.16, psleeve(c, round(hs*ks*f_, 2), 0, 'X', 1.6), 8))
    # two overhead gantries with signs
    for gi, t in enumerate((.3, .7)):
        i = int(t*(len(sm) - 2)); a, b = sm[i], sm[i+1]; h = atan2(b.y - a.y, b.x - a.x); nx, ny = -sin(h), cos(h)
        for sd in (-1, 1):
            box('Gantry leg', (a.x + nx*sd*(w/2 + .4), a.y + ny*sd*(w/2 + .4), a.z + 3.2), (.4, .4, 6.4), GANTRY, 0)
        box('Gantry beam', (a.x, a.y, a.z + 6.2), (.5, w + 1.4, .5), GANTRY, 0, (0, 0, h))
        txt = random.choice(['CENTRAL 4', 'EAST GATE', 'PORT 12', 'RING ROAD', 'EXIT 7', 'NORTH 9'])
        box('Gantry sign', (a.x - cos(h)*.3, a.y - sin(h)*.3, a.z + 5.2), (.15, w*.55, 1.6), pneon('#1E7A5A', 1.6), 0, (0, 0, h))
        label('Gantry text', txt, (a.x - cos(h)*.4, a.y - sin(h)*.4, a.z + 5.2), .9, pneon('#F2FFF6', 6), (pi/2, 0, h - pi/2))
