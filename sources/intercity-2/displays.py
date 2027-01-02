"""Writes cab.json: what the levers and buttons of the cab do, and what the displays show.

python3 displays.py ../../vehicles/intercity-2-driving-trailer/cab.json

The displays are drawn after the photos of cab.py; those of the older driving trailer are switched off or hard to read there, so they follow the
class 146.2, which has the same ones. Traction and electric brake are those of the locomotive at the other end. Fields of systems that the
simulation does not have (train protection) are there and stay empty; nothing shows a value that does not exist.
"""
import json
import math
import sys

LATER = " (not simulated yet)"
# The main display is dark, the technical one light.
LINE, INK, FAINT, DARK = "#47535b", "#f2f5f5", "#9fb0b8", "#070a0c"
PAPER, BLACK, PALE, GRID = "#ccd4d6", "#1a2024", "#5d686e", "#98a3a8"
BLUE, RED, YELLOW, ORANGE, RING, FIELD = "#1f7ed2", "#d0263a", "#e0c93a", "#e8902a", "#e4eaea", "#4f94d4"

GERMAN = {
    "Brakes": "Bremsen", "Traction": "Zugkraft", "Data": "Daten", "Main": "Haupt", "Drive": "Fahren", "Brake": "Bremsen",
    "Train data": "Zugdaten", "Length": "Länge", "Mass": "Masse", "Highest speed": "Höchstgeschwindigkeit", "Destination": "Ziel",
    "Brake applied": "Bremse angelegt", "Parking brake applied": "Federspeicher angelegt", "Direction neutral": "Fahrtrichtung wählen", "Key not turned": "Schlüssel nicht gedreht",
    "Traction blocked: train brake": "Traktionssperre: Zugbremse", "Wheel slip": "Schleudern/Gleiten",
    "Overview": "Grundbild", "Trip": "Fahrt", "Electric brake": "E-Bremse", "Whole train": "Ganzer Zug",
    "Brake pipe": "Hauptluftleitung", "Brake cylinder": "Bremszylinder", "Direct brake": "Direkte Bremse", "Parking brake": "Federspeicher", "applied": "angelegt", "released": "gelöst",
    "Push-pull train": "Wendezug", "Next station": "Nächster Bahnhof", "Next stop: {track.stop.name}": "Nächster Halt: {track.stop.name}",
    "Gradient": "Neigung", "Timetable": "Fahrplan", "Distance": "Entfernung", "Distance to stop": "Entfernung zum Halt",
    "Train radio": "Zugfunk", "Next stop:": "Nächster Halt:",
}

used = set()


def text(x, y, s, size=20, align="left", colour=INK, when=None, **more):
    used.add(s)
    e = {"type": "text", "at": [x, y], "text": s, "size": size}
    if align != "left":
        e["align"] = align
    return finish(e, colour, when, more)


def box(x, y, w, h, colour=LINE, line=0, when=None, round=0, **more):
    e = {"type": "box", "at": [x, y], "size": [w, h]}
    if line:
        e["line"] = line
    if round:
        e["round"] = round
    return finish(e, colour, when, more)


def line(points, colour=LINE, width=2.5, filled=False, when=None):
    x, y = points[0]
    e = {"type": "line", "at": [n(x), n(y)], "points": [[n(a - x), n(b - y)] for a, b in points]}
    if filled:
        e["filled"] = True
    else:
        e["line"] = width
    return finish(e, colour, when, {})


def bar(x, y, w, h, value, top, colour, **more):
    return finish({"type": "bar", "at": [x, y], "size": [w, h], "value": value, "max": str(top)}, colour, None, more)


def finish(e, colour, when, more):
    e["colour"] = colour
    if when:
        e["when"] = when
    e.update(more)
    return e


def n(v):
    v = round(v, 1)
    return int(v) if v == int(v) else v


def polar(cx, cy, r, degrees):
    a = math.radians(degrees)
    return cx + r * math.sin(a), cy - r * math.cos(a)


# ---- The main display

FORCE, EBRAKE, END = 300, 150, 140  # kN at the ends of the ring at 140 degrees, enough for the locomotives that push this coach


def segment(cx, cy, r0, r1, a, b, colour, when=None):
    k = max(2, round(abs(b - a) / 5) + 1)
    out = [polar(cx, cy, r1, a + (b - a) * i / (k - 1)) for i in range(k)]
    back = [polar(cx, cy, r0, b + (a - b) * i / (k - 1)) for i in range(k)]
    return line(out + back, colour, filled=True, when=when)


def force_ring(cx, cy):
    r0, r1 = 138, 190
    e = []
    for side, top, step, value, colour in ((-1, EBRAKE, 10, "loco.dynamic_brake_force", ORANGE), (1, FORCE, 20, "loco.traction_force", BLUE)):
        count = top // step
        wide = END / count
        for i in range(count):
            e.append(segment(cx, cy, r0, r1, side * wide * i, side * wide * (i + 1), RING))
        # In thirds of a segment, from the first noticeable force on
        fine = count * 3
        for i in range(fine):
            level = (i + 0.5) * top / fine * 1000
            e.append(segment(cx, cy, r0, r1, side * END * i / fine, side * END * (i + 1) / fine, colour, f"{value} > {level:.0f}"))
        for i in range(count + 1):
            e.append(line([polar(cx, cy, r0 - 1, side * wide * i), polar(cx, cy, r1 + 1, side * wide * i)], DARK, 2))
        for v in range(30 if side < 0 else 50, top + 1, 30 if side < 0 else 50):
            x, y = polar(cx, cy, 110, side * END * v / top)
            e.append(text(n(x), n(y + 8), str(v), 23, "centre"))
    e += [text(cx, cy - 102, "0", 23, "centre"), text(cx, cy + 10, "kN", 27, "centre")]
    # What the lever asks for
    e.append({"type": "dial", "at": [cx, cy], "radius": 208, "value": "0", "min": -1, "max": 1, "from": -END, "to": END, "needleColour": "#00000000", "colour": INK,
              "marks": [{"value": "cab.combined_lever > 0 ? cab.combined_lever * train.traction_force_max / 1000 / %d : cab.combined_lever * train.dynamic_brake_force_max / 1000 / %d" % (FORCE, EBRAKE), "colour": INK}]})
    e += [box(cx - 4, cy + 128, 8, 78, RING), text(cx - 18, cy + 200, "Brake", 21, "right"), text(cx + 18, cy + 200, "Drive", 21),
          text(cx, cy + 62, "{cab.combined_lever * 100:+0} %", 23, "centre", FAINT)]
    return e


def speed(cx, cy):
    return [
        {"type": "dial", "at": [cx, cy], "radius": 196, "value": "loco.speed_kmh", "min": 0, "max": 180, "from": -END, "to": END, "step": 5, "numbers": 20, "numberSize": 25, "colour": INK, "needleColour": RING},
        box(cx - 40, cy - 40, 80, 80, RING, round=40), text(cx, cy + 10, "{loco.speed_kmh:0}", 29, "centre", DARK), text(cx, cy + 84, "km/h", 25, "centre")]


# Up to three messages, the most important first: text, colour, when
MESSAGES = [
    ("Key not turned", BLUE, "cab.key < 2"),
    ("Parking brake applied", RED, "cab.parking_brake"),
    ("Wheel slip", ORANGE, "loco.wheel_slip"),
    ("Traction blocked: train brake", BLUE, "loco.traction_lock == 4 and cab.combined_lever > 0"),
    ("Direction neutral", BLUE, "cab.reverser == 0 and cab.key == 2"),
    ("Brake applied", BLUE, "loco.brake.cylinder_pressure > 0.3"),
]


def messages(x, y, w, h, rows=3, size=20):
    e = []
    for i, (message, colour, when) in enumerate(MESSAGES):
        before = " + ".join(f"({m[2]})" for m in MESSAGES[:i])
        for row in range(min(i, rows - 1) + 1):
            shown = f"({when})" + (f" and ({before}) == {row}" if i else "")
            e += [box(x + 1, y + h * row + 1, w - 2, h - 2, colour, when=shown), text(x + w / 2, n(y + h * row + h / 2 + size * 0.36), message, size, "centre", "#ffffff", when=shown)]
    return e


def main_display():
    left, middle, right, top = 85, 524, 1008, 470
    # Lines of fields, as in the real one: for the train protection and for lamps of systems that do not exist yet
    frame = [line([(left, 0), (left, 664)]), line([(middle, 0), (middle, 664)]), text(500, 34, "{world.time_of_day:time}", 25, "right")]
    frame += [line([(0, y), (right, y)]) for y in (top, top + 63)] + [line([(0, y), (middle, y)]) for y in (580, 622)] + [line([(0, 664), (1024, 664)], INK)]
    frame += [line([(x, top), (x, top + 63)]) for x in (148, 211, 274, 337, 400, 463, 587, 650, 713, 776, 839, 902)]
    frame += [box(x, 408, 54, 54, LINE, 2) for x in (92, 226, 283, 340, 462)]
    frame += [line([(middle, y), (900, y)]) for y in (577, 621)] + [line([(900, top + 63), (900, 664)])]
    frame += [line([(102 * i, 664), (102 * i, 768)], INK, 2) for i in range(1, 10)]
    sand = [line([(596, 520), (640, 520)], YELLOW, 3, when="cab.sander"), line([(598, 514), (606, 500), (618, 492), (630, 498), (638, 514)], YELLOW, filled=True, when="cab.sander")]
    keys = [text(51, 725, "Main", 22, "centre"), text(255, 725, "Data", 22, "centre")]
    drive = frame + speed(304, 228) + force_ring(766, 240) + messages(middle, 534, 376, 43) + sand
    rows = [("Length", "{train.length:0} m"), ("Mass", "{train.mass / 1000:0} t"), ("Highest speed", "{train.max_speed_kmh:0} km/h"), ("Destination", "{track.stop.name}")]
    data = [text(40, 60, "Train data", 32), text(984, 60, "{world.time_of_day:time}", 25, "right"), line([(40, 80), (984, 80)]), line([(0, 664), (1024, 664)], INK)]
    data += [line([(102 * i, 664), (102 * i, 768)], INK, 2) for i in range(1, 10)]
    for i, (a, b) in enumerate(rows):
        data += [text(60, 150 + 62 * i, a, 26, colour=FAINT), text(430, 150 + 62 * i, b, 30)]
    go = {"ccd_key_1": [{"page": "main"}], "ccd_key_3": [{"page": "data"}]}
    return {"part": "screen_ccd", "id": "ccd", "size": [1024, 768], "background": DARK, "always": keys,
            "pages": {"main": {"keys": go, "elements": drive}, "data": {"keys": go, "elements": data}}}


# ---- The technical display

def column(x, y, h, title, unit, value, top, colour, shown, ticks, w=56, below=None):
    """A bar with a scale."""
    e = [text(x + w / 2, y - 16, unit, 20, "centre", BLACK), box(x, y, w, h, "#dde3e4")]
    if value:
        e += [bar(x, y, w, h, value, top, colour), text(x + w / 2, y + h + 32, shown, 24, "centre", BLACK)]
    e.append(box(x, y, w, h, GRID, 2))
    e.append(text(x + w / 2, y + h + 64, title, 19, "centre", BLACK))
    for i in range(ticks + 1):
        ty = y + h - h * i / ticks
        e.append(line([(x - 9, ty), (x, ty)], GRID))
        e.append(text(x - 14, n(ty + 6), f"{(float(top) / (1000 if float(top) >= 1000 else 1)) * i / ticks:g}", 17, "right", BLACK))
    return e


def clock(cx, cy, r):
    """With hands, as on a station."""
    e = []
    for i in range(12):
        a, b = polar(cx, cy, r, 30 * i), polar(cx, cy, r * (0.80 if i % 3 == 0 else 0.90), 30 * i)
        e.append(line([a, b], BLACK, 4 if i % 3 == 0 else 2))
    # A dial goes from -135 to 135 degrees at most, so the hands are drawn once for each minute and each fifth of an hour.
    minute, hour = "floor(world.time_of_day / 60) % 60", "floor(world.time_of_day / 720) % 60"
    for i in range(60):
        e.append(line([polar(cx, cy, r * 0.12, 6 * i + 180), polar(cx, cy, r * 0.56, 6 * i)], BLACK, 6, when=f"{hour} == {i}"))
        e.append(line([polar(cx, cy, r * 0.12, 6 * i + 180), polar(cx, cy, r * 0.88, 6 * i)], BLACK, 4, when=f"{minute} == {i}"))
    return e


def technical_display():
    names = [("overview", "Overview"), ("brakes", "Brakes"), ("trip", "Trip")]
    always = [line([(0, 690), (1024, 690)], GRID)] + [text(51 + 102 * i, 738, title, 20, "centre", BLACK) for i, (_, title) in enumerate(names)]
    always += messages(330, 636, 400, 46, 1, 21) + [box(330, 636, 400, 46, GRID, 2), box(734, 636, 284, 46, GRID, 2)]
    go = {f"tdd_key_{i + 1}": [{"page": page}] for i, (page, _) in enumerate(names)}
    head = lambda s: [text(24, 44, s, 28, colour=BLACK), text(1000, 44, "{world.time_of_day:time}", 24, "right", BLACK), line([(0, 60), (1024, 60)], GRID)]
    overview = column(74, 60, 440, "Traction", "kN", "loco.traction_force", 300000, BLUE, "{loco.traction_force / 1000:0}", 6)
    overview += column(238, 60, 440, "Electric brake", "kN", "loco.dynamic_brake_force", 150000, ORANGE, "{loco.dynamic_brake_force / 1000:0}", 5)
    overview += column(402, 60, 440, "Brake pipe", "bar", "loco.brake.pipe_pressure", 10, BLUE, "{loco.brake.pipe_pressure:0.0}", 5)
    overview += column(566, 60, 440, "Brake cylinder", "bar", "loco.brake.cylinder_pressure", 5, RED, "{loco.brake.cylinder_pressure:0.0}", 5)
    overview += clock(868, 128, 96) + [text(868, 268, "{track.stop.name}", 24, "centre", BLACK), line([(720, 300), (1016, 300)], GRID)]
    # The train with its locomotive at the other end
    overview += [text(868, 342, "Push-pull train", 22, "centre", BLACK)]
    for i in range(4):
        x = 726 + 74 * i
        overview.append(line([(x + (14 if i == 0 else 0), 372), (x + 66, 372), (x + 66, 410), (x, 410), (x, 392 if i == 0 else 372), (x + (14 if i == 0 else 0), 372)], FIELD if i == 3 else GRID, filled=i == 3, width=3))
        overview += [box(x + a, 412, 12, 8, GRID, round=4) for a in (8, 46)]
    overview += [text(868, 470, "{train.length:0} m   {train.mass / 1000:0} t", 22, "centre", BLACK), text(868, 546, "Next station", 20, "centre", PALE), text(868, 584, "{track.station.next.name}", 24, "centre", BLACK)]
    brakes = head("Brakes")
    for x, title, value, top in ((270, "Brake pipe", "loco.brake.pipe_pressure", 10), (754, "Brake cylinder", "loco.brake.cylinder_pressure", 6)):
        brakes += [{"type": "dial", "at": [x, 280], "radius": 165, "value": value, "min": 0, "max": top, "step": 0.2, "numbers": 1, "numberSize": 26, "colour": BLACK, "needleColour": RED},
                   text(x, 424, "{%s:0.0} bar" % value, 28, "centre", BLACK), text(x, 100, title, 24, "centre", PALE)]
    brakes += [text(80, 530, "Direct brake", 22, colour=PALE), bar(330, 510, 300, 26, "cab.direct_brake", 1, ORANGE, across=True), box(330, 510, 300, 26, GRID, 2), text(655, 531, "{cab.direct_brake * 100:0} %", 22, colour=BLACK),
               text(80, 592, "Parking brake", 22, colour=PALE), text(330, 592, "applied", 24, colour=RED, when="cab.parking_brake"), text(330, 592, "released", 24, colour=BLACK, when="not cab.parking_brake")]
    trip = head("Trip")
    for i, (a, b, when) in enumerate((("Next station", "{track.station.next.name}", None), ("Distance", "{track.station.next.distance / 1000:0.0} km", "track.station.next.distance >= 0"), ("Destination", "{track.stop.name}", None),
                                      ("Distance to stop", "{track.stop.distance / 1000:0.0} km", "track.stop.distance >= 0"), ("Gradient", "{track.gradient_permille:0.0} ‰", None))):
        trip += [text(60, 126 + 62 * i, a, 24, colour=PALE), text(400, 126 + 62 * i, b, 30, colour=BLACK, when=when)]
    trip += [text(60, 470, "Whole train", 24, colour=PALE)]
    for i, (a, v, top, c) in enumerate((("Traction", "train.traction_force", "train.traction_force_max", BLUE), ("Electric brake", "train.dynamic_brake_force", "train.dynamic_brake_force_max", ORANGE))):
        y = 500 + 56 * i
        trip += [text(100, y + 22, a, 22, colour=BLACK), bar(400, y, 400, 28, v, top, c, across=True), box(400, y, 400, 28, GRID, 2), text(820, y + 22, "{%s / 1000:0} kN" % v, 22, colour=BLACK)]
    return {"part": "screen_tdd", "id": "tdd", "size": [1024, 768], "background": PAPER, "always": always,
            "pages": {page: {"keys": go, "elements": e} for (page, _), e in zip(names, (overview, brakes, trip))}}


# ---- Timetable and radio

def timetable():
    dark, grey, paper = "#15181a", "#6d757a", "#dfe5dc"
    x = (0, 190, 372, 800, 1024)
    e = [text(95, 48, "{train.max_speed_kmh:0} km/h", 28, "centre", dark), text(454, 46, "Timetable", 27, "centre", dark), text(912, 50, "{world.time_of_day:time}", 34, "centre", dark)]
    e += [line([(0, 68), (1024, 68)], dark), line([(190, 0), (190, 68)], dark), line([(718, 0), (718, 68)], dark), line([(0, 100), (1024, 100)], dark)]
    e += [text(1008, 93, "Next stop: {track.stop.name}", 22, "right", dark)]
    e += [line([(a, 100), (a, 640)], dark if i == 1 else grey) for i, a in enumerate(x[1:-1])]
    # The place that is reached last is at the top, as in the real one: from below to above.
    e += [text(170, 624, "{track.speed_limit_kmh:0}", 32, "right", dark, "track.speed_limit_kmh > 0"), line([(178, 588), (190, 600), (178, 612), (166, 600)], dark, filled=True),
          text(354, 540, "{track.station.next.distance / 1000:0.0}", 30, "right", dark, "track.station.next.distance >= 0"), text(394, 540, "{track.station.next.name}", 30, colour=dark),
          text(354, 146, "{track.stop.distance / 1000:0.0}", 30, "right", dark, "track.stop.distance >= 0"), text(394, 146, "{track.stop.name}", 30, colour=dark)]
    e += [line([(0, 640), (1024, 640)], dark), box(0, 641, 1024, 50, "#d8d3b0"), text(20, 675, "{train.length:0} m   {train.mass / 1000:0} t", 25, colour=dark), box(0, 691, 1024, 77, "#9aa2a4"), line([(0, 691), (1024, 691)], dark)]
    e += [box(4 + 102 * i, 697, 98, 66, "#aeb5b6") for i in range(10)]
    return {"part": "screen_table", "id": "table", "size": [1024, 768], "background": paper, "pages": {"table": {"elements": e}}}


def radio():
    ink = "#1c2a28"
    e = [text(72, 36, "{world.time_of_day:time}", 26, colour=ink), text(420, 36, "Train radio", 26, "centre", ink), line([(60, 48), (620, 48)], ink)]
    e += [line([(60, 0), (60, 300)], ink), line([(620, 0), (620, 236)], ink), line([(60, 236), (816, 236)], ink)] + [line([(620, 48 * i), (816, 48 * i)], ink, 1) for i in range(1, 4)] + [line([(0, 75 * i), (60, 75 * i)], ink, 1) for i in range(1, 4)]
    e += [line([(14, 58), (46, 58), (46, 18)], ink, filled=True), box(20, 96, 30, 30, ink, round=15)] + [line([(60 + 84 * i, 236), (60 + 84 * i, 300)], ink, 1) for i in range(1, 9)]
    return {"part": "screen_radio", "id": "radio", "size": [816, 300], "background": "#9db3a6", "pages": {"radio": {"elements": e}}}


def information():
    """The small box beside the gauges: what the passengers are told."""
    ink = "#10240c"
    e = [text(16, 62, "Next stop:", 50, colour=ink), text(16, 128, "{track.stop.name}", 39, colour=ink), text(504, 180, "{world.time_of_day:clock}", 34, "right", ink)]
    return {"part": "screen_info", "id": "info", "size": [520, 196], "background": "#58a63a", "pages": {"info": {"elements": e}}}


# ---- Levers and buttons

def turn(axis, *points):
    return {"axis": axis, "points": [list(p) for p in points]}


def controls():
    own = []

    def press(part, name, actions=(), depth=0.0035, **more):
        c = {"part": part, "kind": "button", "name": name, "press": list(actions), "slide": turn("z", (0, 0), (1, -depth))}
        c.update(more)
        return c

    def switch(part, name, variable, positions, motion, start=0, later=True):
        """For a system that does not exist: only the switch moves."""
        own.append({"name": variable, "min": min(positions), "max": max(positions), "start": start, "whole": True})
        return {"part": part, "kind": "switch", "name": name + LATER * later, "variable": f"cab.own.{variable}", "positions": positions, "turn": motion}

    def flick(part, name, down=False, angle=20):
        """A small lever that springs back."""
        return {"part": part, "kind": "button", "name": name, "turn": turn("x", (0, 0), (1, -angle if down else angle))}

    to = lambda variable, value="1": {"set": variable, "to": value}
    rock = lambda low=0, high=1: turn("x", (low, -18), (high, 18))
    c = [
        # Both levers for traction and electric brake move the same value: whoever brakes takes the traction away.
        {"part": "lever_power", "kind": "lever", "name": "Traction", "variable": "cab.combined_lever", "positions": [0], "turn": turn("x", (0, -46), (1, 26))},
        {"part": "lever_dynamic", "kind": "lever", "name": "Electric brake", "variable": "cab.combined_lever", "positions": [0], "turn": turn("x", (-1, -30), (0, 20))},
        {"part": "lever_brake", "kind": "lever", "name": "Train brake", "variable": "cab.brake_lever", "positions": [0, -1, 1, 2], "turn": turn("x", (-1, 32), (0, 22), (1, -24), (2, -38))},
        {"part": "lever_direct", "kind": "lever", "name": "Direct brake", "variable": "cab.direct_brake", "positions": [0], "turn": turn("x", (0, 24), (1, -24))},
        {"part": "switch_direction", "kind": "switch", "name": "Direction: neutral, forwards, backwards", "variable": "cab.reverser", "positions": [0, 1, -1], "turn": turn("z", (-1, -42), (0, 0), (1, 38))},
        {**flick("switch_sand", "Sand"), "press": [to("cab.sander")], "release": [to("cab.sander", "0")]},
        press("button_parking", "Parking brake: apply or release", [to("cab.parking_brake", "cab.parking_brake ? 0 : 1")]),
        press("button_parking_on", "Apply the parking brake", [to("cab.parking_brake")]), press("button_parking_off", "Release the parking brake", [to("cab.parking_brake", "0")]),
        press("valve_emergency", "Emergency brake valve", [to("cab.brake_lever", "2")], 0.014),
        # From here on most of them do nothing yet.
        {**flick("switch_horn", "Horn"), "press": [to("cab.horn.low", "cab.own.fuse_horn")], "release": [to("cab.horn.low", "0")]}, flick("switch_release", "Release the brake of the locomotive" + LATER), {**flick("switch_doors_close", "Close the doors"), "press": [to("cab.doors.close")], "release": [to("cab.doors.close", "0")]},
        switch("switch_lamps", "Headlamps: dipped or full beam", "headlamps", [0, 1], rock()), {"part": "switch_wiper", "kind": "switch", "name": "Wiper", "variable": "cab.wiper", "positions": [0, 2], "turn": rock(0, 2)}, switch("switch_light", "Light in the cab", "cab_light", [0, 1], rock()),
        switch("switch_reading", "Light for the timetable", "reading_light", [0, 1], turn("x", (0, -14), (1, 14))),
        switch("switch_brightness", "Brightness of the gauges", "gauge_light", [0, 1, 2], turn("z", (0, 60), (2, -60))),
        switch("switch_door_side", "Doors to be released: none, right, both, left", "door_side", [0, 1, 2, 3], turn("z", (0, 0), (3, -270)), later=False),
        switch("switch_pantograph", "Current collector of the locomotive", "pantograph", [0, 1], rock()), {"part": "switch_main", "kind": "switch", "name": "Main switch of the locomotive", "variable": "cab.main_switch", "positions": [0, 1], "turn": rock()},
        press("button_pzb_order", "Train protection: order" + LATER), flick("switch_pzb_free", "Train protection: free" + LATER), flick("switch_pzb_watchful", "Train protection: acknowledge" + LATER),
        press("button_call", "Emergency call" + LATER), press("button_announce", "Announcement for the passengers" + LATER), press("button_doors_open", "Release the doors", [to("cab.doors.release_left", "cab.own.door_side >= 2"), to("cab.doors.release_right", "cab.own.door_side == 1 or cab.own.door_side == 2")]),
        press("button_override", "Override the passengers' emergency brake" + LATER),
    ]
    # First the key goes in, then it is turned, then a direction can be chosen. It waits below the desk until it is needed.
    c += [press("lock_key", "Key: insert", [to("cab.key", "cab.key == 0 ? 1 : cab.key")], 0),
          {"part": "switch_key", "kind": "switch", "name": "Key: turn, or take out in neutral", "variable": "cab.key", "positions": [0, 1, 2], "slide": turn("z", (0, -0.08), (1, 0), (2, 0)), "turn": turn("z", (0, 0), (1, 0), (2, -90))}]
    for side in ("right", "left"):
        c += [press(f"button_stop_{side}", "Emergency brake", [to("cab.brake_lever", "2")], 0.006), press(f"button_window_{side}", "Heating of the windscreen" + LATER)]
    c += [{"part": "pedal_sifa", "kind": "button", "name": "Vigilance device" + LATER, "turn": turn("x", (0, 0), (1, 5))}, {"part": "pedal_right", "kind": "button", "name": "Foot switch" + LATER, "turn": turn("x", (0, 0), (1, 4))}]
    # The panel behind the driver
    for part, name in (("lzb", "Continuous train control (LZB)"), ("pzb", "Train protection (PZB)"), ("sifa", "Vigilance device (Sifa)")):
        c.append(switch(f"switch_{part}", name + ": in use or cut out", f"{part}_in_use", [0, 1], turn("z", (0, -90), (1, 0)), 1))
    c += [press("button_battery_on", "Battery on" + LATER), press("button_battery_off", "Battery off" + LATER)]
    for part, name in (("light", "Fuse: reading light"), ("horn", "Fuse: horn")):
        c.append(switch(f"breaker_{part}", name, f"fuse_{part}", [0, 1], turn("x", (0, -35), (1, 0)), 1, part != "horn"))
    return own, c


def cab():
    own, c = controls()
    screens = [main_display(), technical_display(), timetable(), radio(), information()]
    lamps = [{"part": part, "on": "cab.parking_brake", "colour": "#ff3020"} for part in ("lamp_parking", "lamp_parking_rear")]
    # The needles stand at 0 in the model and go clockwise over 270 degrees. Their Y points into the panel, not to the driver.
    gauges = [{"part": f"needle_{part}", "value": f"loco.brake.{value}", "turn": turn("y", (0, 0), (top, 270))} for part, value, top in (("pipe", "pipe_pressure", 12), ("cylinder", "cylinder_pressure", 10))]
    missing, unknown = sorted(s for s in used if s not in GERMAN and any(ch.isalpha() for ch in s) and "{" not in s and len(s) > 2 and s not in ("bar", "km/h")), set(GERMAN) - used
    if missing or unknown:
        print("Without a translation:", missing, "- not on any screen:", sorted(unknown))
    return {"format": 1, "variables": own, "controls": c, "gauges": gauges, "lamps": lamps, "screens": screens, "languages": {"de": {k: v for k, v in GERMAN.items() if k in used}}}


def write(o, depth=0):
    """JSON with one thing on each line instead of one number."""
    s = json.dumps(o, ensure_ascii=False)
    pad = "  " * (depth + 1)
    if len(s) + 2 * depth <= 150 or depth > 6 or not isinstance(o, (dict, list)):
        return s
    if isinstance(o, dict):
        return "{\n" + ",\n".join(f"{pad}{json.dumps(k)}: {write(v, depth + 1)}" for k, v in o.items()) + "\n" + "  " * depth + "}"
    if not isinstance(o[0], (dict, list)):
        return s
    return "[\n" + ",\n".join(pad + write(v, depth + 1) for v in o) + "\n" + "  " * depth + "]"


if __name__ == "__main__":
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        f.write(write(cab()) + "\n")
