"""Puts the two vehicles together: the open coach and the driving trailer. What both have is built by the same functions."""
import numpy as np
import body
import interior as room
import nose
import under
from body import window
from measures import *
from shapes import *

STEP = SEAT_PITCH
HOPPER = dict(hopper=True)
MILK = dict(milk=True, hopper=True)


def toilet_window(y):
    return window(y, 0.80, 1.97, 2.97)


def between(windows, y0, y1):
    """The outlines of the windows as holes in the lining, a little smaller and without the round corners' fine steps."""
    out = []
    for w in windows:
        lo, hi = np.min(w, 0), np.max(w, 0)
        if lo[0] > y0 and hi[0] < y1:
            out.append(rect(lo[0] + 0.03, lo[1] + 0.03, hi[0] - 0.03, hi[1] - 0.03, 0.09, 2))
    return out


def open_coach():
    """Bpmz 294.4. The windows are those in [2]: nine wide ones with a narrow one at each end, on one side also those of the toilets."""
    m, inside, seats = Mesh(), Mesh(), []
    wide = [(window(k * WINDOW_PITCH), {}) for k in range(-4, 5)]
    small = [(window(s * SMALL_AT, SMALL), HOPPER) for s in (-1, 1)]
    loo = [(toilet_window(s * TOILET_AT), MILK) for s in (-1, 1)]
    body.roof(m, -END, END, (-1, 1))
    for s in (-1, 1):
        holes = wide + small + (loo if s < 0 else [])
        body.wall(m, s, -TAPER, 0.0, holes)
        body.wall(m, s, 0.0, TAPER, holes)
        body.skirt(m, s, -BAY, BAY, 0.28, 0.28, ((-0.35, 0.45), (0.75, 1.55), (3.0, 3.5)) if s > 0 else ((-1.9, -1.1), (1.0, 1.8)))
        for e in (-1, 1):
            body.end_wall_side(m, s, e)
        body.display(m, s, 10.2 * s)  # [3] on the right side, an estimate on the left side
    body.bulkheads(m, -BAY, BAY)
    for e in (-1, 1):
        body.end(m, e)
        under.coach_end(m, e)
        a, b = sorted((e * BAY, e * 12.40))
        body.floor(m, a, b)
    vents(m, (-10.9, 10.9))

    # Inside, all places from [2]
    wall_a, wall_b, rack = -10.40, 10.40, 0.70
    lights = {s: between([w for w, _ in wide + small], wall_a, wall_b) for s in (-1, 1)}
    room.shellroom(inside, wall_a, wall_b, lights)
    room.partition(inside, wall_a)
    room.partition(inside, wall_b)
    room.partition(inside, 2.55, glass=True)
    room.racks(inside, wall_a + rack, wall_b - rack)
    for s in (-1, 1):
        for a, b in ((wall_a + 0.05, wall_a + rack), (wall_b - rack, wall_b - 0.05)):
            room.shelves(inside, a, b, s)
    # Rows of seats in metres from the front: middle of each seat, and which way it looks
    first = -9.42
    rows = [(first + STEP * i, 1) for i in range(6)]
    a = rows[-1][0] + TABLE_PITCH - 0.67
    tables = [(rows[-1][0] + a) / 2]
    rows += [(a + STEP * i, -1) for i in range(7)]
    b = 3.13
    rows += [(b + STEP * i, 1) for i in range(3)]
    c = rows[-1][0] + TABLE_PITCH - 0.67
    tables.append((rows[-1][0] + c) / 2)
    rows += [(c + STEP * i, -1) for i in range(4)]
    for s in (-1, 1):
        seats += [(y, s, d) for y, d in rows]
        for y in tables:
            room.table(inside, y, s)
    vestibule(inside, -1, wall_a, (-1,))
    vestibule(inside, 1, wall_b, (-1,), 1)
    return m, inside, seats


def vestibule(m, e, wall, toilets, cupboard=0):
    """The space at the doors: floor, ceiling, toilet or cupboard, and the wall to the gangway. Seen through the windows of the doors."""
    y0, y1 = sorted((wall, e * (END - 0.32)))
    x = taper_in()
    m.add([V(-x, y0, FLOOR), V(x, y0, FLOOR), V(x, y1, FLOOR), V(-x, y1, FLOOR)], room.I, tint=room.CARPET)
    m.add([V(-x, y0, 3.25), V(-x, y1, 3.25), V(x, y1, 3.25), V(x, y0, 3.25)], room.I, tint=room.CEILING)
    m.box((-0.30, (y0 + y1) / 2 - 0.35, 3.235), (0.30, (y0 + y1) / 2 + 0.35, 3.249), "lamp", skip="+z")
    q = [V(-x, e * (END - 0.33), FLOOR), V(x, e * (END - 0.33), FLOOR), V(x, e * (END - 0.33), 3.25), V(-x, e * (END - 0.33), 3.25)]
    m.add(q if e > 0 else q[::-1], room.I, tint=room.CABINET)
    a, b = sorted((wall + e * 0.03, e * 11.72))
    for s in toilets:
        room.toilet(m, a, b, s)
    for s in (-1, 1):
        if s not in toilets:
            w = [V(s * x, y0, FLOOR), V(s * x, y1, FLOOR), V(s * x, y1, 3.25), V(s * x, y0, 3.25)]
            if e * 11.80 > 0:
                w = [V(s * x, q, z) for q, z in ((a, FLOOR), (b, FLOOR), (b, 3.25), (a, 3.25))]
            else:
                w = [V(s * x, q, z) for q, z in ((a, FLOOR), (b, FLOOR), (b, 3.25), (a, 3.25))]
            m.add(w[::-1] if s > 0 else w, room.I, tint=room.CABINET)
            if cupboard == s or cupboard == 1 and s == 1:
                m.box((s * 0.55, a, FLOOR), (s * x, b - 0.1, 3.25), room.I, tint=room.CABINET, skip="+z-z")


def taper_in():
    return INSIDE - 0.02


def vents(m, places):
    """Flat hoods on the roof above the ends [3], and an aerial."""
    for y in places:
        for x in (-0.42, 0.42):
            z = body.across(body.GIRTH - abs(x))[0][1]
            m.lathe([(0.17, -0.02), (0.17, 0.035), (0.13, 0.06), (0, 0.065)], body.U, (x, y, z - 0.01), (0, 0, 1), 14, 40, tint=(0.16, 0.165, 0.17))


def driving_trailer():
    """Bpmbdzf 296.1."""
    m, inside, seats = Mesh(), Mesh(), []
    wide = [(window(TRAILER_FIRST + k * WINDOW_PITCH), HOPPER if k == 4 else {}) for k in range(7)]
    small = [(window(TRAILER_SMALL[0], SMALL), HOPPER), (window(TRAILER_SMALL[1], SMALL), {})]
    last = [(window(10.82), {})]
    loo = [(toilet_window(TOILET_AT), MILK)]
    body.roof(m, SEAM, END, (1,))
    nose.build(m)
    under.nose_end(m)
    for s in (-1, 1):
        holes = wide + small + (last if s > 0 else loo)
        body.wall(m, s, SEAM, 0.0, holes, SIDE_DOOR)
        body.wall(m, s, 0.0, TAPER, holes)
        body.skirt(m, s, SIDE_DOOR[2], BAY, 0.0, 0.28, ((-0.6, 0.0), (0.4, 1.0), (1.3, 1.9), (3.9, 4.6), (4.8, 5.5)) if s > 0 else ((1.4, 2.0), (2.3, 2.9)), low=SKIRT + 0.02)
        body.end_wall_side(m, s, 1)
        body.display(m, s, 10.42 if s > 0 else 10.2)  # [3] on the left side, an estimate on the right side
        body.board(m, s, TRAILER_FIRST + 2 * WINDOW_PITCH)
        body.on(m, s, lambda a: body.entrance(a, lambda y, z: V(HALF, y, z), lambda y: y, SIDE_DOOR, SIDE_DOOR_WINDOW))
        # The post between bogie and door
        body.on(m, s, lambda a: a.box((HALF - 0.12, -7.13, 0.42), (HALF - 0.01, SIDE_DOOR[0], SOLE), body.U, 0.012, tint=body.GREY))
    body.bulkheads(m, -7.10, BAY)
    body.end(m, 1)
    under.coach_end(m, 1)
    body.floor(m, -11.75, -7.10)
    body.floor(m, BAY, 12.40)
    vents(m, (10.9,))
    m.cyl((0, -8.95, TOP - 0.02), (0, -8.95, TOP + 0.16), 0.045, body.U, 10, tint=(0.10, 0.10, 0.10))
    m.box((-0.28, -8.3, TOP - 0.03), (0.28, -7.6, TOP + 0.035), body.U, 0.012, tint=(0.16, 0.165, 0.17))

    # Inside [2]: room for bicycles with folding seats, the open saloon with places for wheelchairs, the large toilet
    bike, wall_b = -0.90, 9.62
    outlines = [w for w, _ in wide + small]
    lights = lambda a, b: {s: between(outlines, a, b) for s in (-1, 1)}
    for a, b in ((CAB_WALL + 0.05, SIDE_DOOR[0] - 0.02), (SIDE_DOOR[2] + 0.02, bike), (bike, wall_b)):
        room.shellroom(inside, a, b, {s: trim(lights(a - 0.6, b + 0.6)[s], a, b) for s in (-1, 1)})
    a, b = SIDE_DOOR[0] - 0.02, SIDE_DOOR[2] + 0.02
    x = INSIDE
    inside.add([V(-x, a, FLOOR), V(x, a, FLOOR), V(x, b, FLOOR), V(-x, b, FLOOR)], room.I, tint=room.CARPET)
    inside.add([V(-x, a, 3.25), V(-x, b, 3.25), V(x, b, 3.25), V(x, a, 3.25)], room.I, tint=room.CEILING)
    inside.box((-0.30, -6.8, 3.235), (0.30, -6.1, 3.249), "lamp", skip="+z")
    room.partition(inside, CAB_WALL + 0.03, glass=False)
    inside.add([V(-0.41, CAB_WALL + 0.06, FLOOR), V(0.41, CAB_WALL + 0.06, FLOOR), V(0.41, CAB_WALL + 0.06, FLOOR + 2.02), V(-0.41, CAB_WALL + 0.06, FLOOR + 2.02)][::-1], room.I, tint=room.CABINET)
    room.partition(inside, bike)
    room.partition(inside, wall_b)
    room.racks(inside, bike + 0.05, wall_b - 0.70)
    room.shelves(inside, wall_b - 0.65, wall_b - 0.05, -1)
    for s in (-1, 1):
        inside.box((s * 0.90, CAB_WALL + 0.06, FLOOR), (s * (INSIDE - 0.01), CAB_WALL + 0.62, CEILING_Z - 0.05), room.I, tint=room.CABINET)
    # Stands for bicycles: bars from the wall, and folded seats on the other side
    for y in list(np.arange(-5.4, -1.4, 0.36)) + [-8.3, -7.9]:
        inside.tube([V(-INSIDE + 0.02, y, FLOOR + 0.35), V(-INSIDE + 0.30, y + 0.10, FLOOR + 0.40), V(-INSIDE + 0.30, y + 0.10, FLOOR + 0.95), V(-INSIDE + 0.02, y, FLOOR + 1.0)], 0.014, room.I, 5, caps=False, tint=room.METAL)
    for y in (-8.1, -5.5, -4.5, -3.4, -2.5, -1.6):
        inside.box((INSIDE - 0.14, y - 0.22, FLOOR + 0.42), (INSIDE - 0.02, y + 0.22, FLOOR + 0.95), room.I, 0.02, tint=room.CLOTH)
    step = STEP
    rows = [(-0.35 + step * i, 1) for i in range(5)]
    c = rows[-1][0] + TABLE_PITCH - 0.67
    for s in (-1, 1):
        room.table(inside, (rows[-1][0] + c) / 2, s)
        seats += [(y, s, d) for y, d in rows]
    seats += [(c + step * i, 1, -1) for i in range(3)] + [(c + step * i, -1, -1) for i in range(2)] + [(8.62, -1, -1)]
    vestibule(inside, 1, wall_b, (-1,))
    cab(inside)
    return m, inside, seats


def trim(holes, a, b):
    """Only the windows that lie completely in this room."""
    return [h for h in holes if min(p[0] for p in h) > a + 0.02 and max(p[0] for p in h) < b - 0.02]


def cab(m):
    """A simple cab until the real one comes in the second phase: floor, walls, desk and the driver's seat."""
    I = room.I
    x, y0, y1 = 1.20, -12.05, CAB_WALL
    grey, dark = (0.30, 0.31, 0.31), (0.045, 0.047, 0.05)
    m.add([V(-x, y0, FLOOR), V(x, y0, FLOOR), V(x, y1, FLOOR), V(-x, y1, FLOOR)], I, tint=dark)
    m.add([V(-1.30, y1, FLOOR), V(1.30, y1, FLOOR), V(1.30, y1, 3.45), V(-1.30, y1, 3.45)], I, tint=grey)
    m.add([V(-1.25, -10.9, 3.42), V(-1.25, y1, 3.45), V(1.25, y1, 3.45), V(1.25, -10.9, 3.42)], I, tint=room.CEILING)
    m.box((-1.18, -11.95, FLOOR), (1.18, -11.45, 2.05), I, tint=grey)
    m.box((-1.20, -11.90, 2.05), (1.20, -11.05, 2.10), I, 0.012, tint=(0.10, 0.12, 0.15))
    m.prism([(-11.75, 2.10), (-11.45, 2.10), (-11.62, 2.36), (-11.80, 2.36)], I, (-0.95, 0, 0), (0, 1, 0), (0, 0, 1), 1.55, tint=dark)
    for px in (-0.45, 0.62):
        m.box((px - 0.24, -10.85, FLOOR + 0.38), (px + 0.24, -10.40, FLOOR + 0.50), I, 0.03, tint=(0.06, 0.07, 0.10))
        m.box((px - 0.23, -10.42, FLOOR + 0.48), (px + 0.23, -10.30, FLOOR + 1.20), I, 0.03, tint=(0.06, 0.07, 0.10))
        m.cyl((px, -10.62, FLOOR), (px, -10.62, FLOOR + 0.38), 0.06, I, 8, caps=False, tint=dark)
