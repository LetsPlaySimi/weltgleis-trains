"""Writes cab.json: what the levers and buttons of the cab do, and what the displays show.

python3 displays.py ../../vehicles/class-245/cab.json

The displays are drawn after photos of those in the classes 146, 185 and 186, which have the same ones; no photo of a display of the
class 245 was found, so its page about the engines is an estimate. Fields of systems that the simulation does not have (single engines,
fuel, train protection) are there and stay empty; nothing shows a value that does not exist.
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
    "Overview": "Grundbild", "Engines": "Motoren", "Trip": "Fahrt", "Electric brake": "E-Bremse", "Whole train": "Ganzer Zug",
    "Brake pipe": "Hauptluftleitung", "Brake cylinder": "Bremszylinder", "Direct brake": "Direkte Bremse", "Parking brake": "Federspeicher", "applied": "angelegt", "released": "gelöst",
    "Switch": "Schalter", "Speed of rotation": "Drehzahl", "Coolant": "Kühlwasser", "Oil pressure": "Öldruck", "Power": "Leistung", "Fuel": "Kraftstoff", "on": "ein", "off": "aus",
    "Automatic drive": "AFB", "Next station": "Nächster Bahnhof", "Next stop: {track.stop.name}": "Nächster Halt: {track.stop.name}",
    "Gradient": "Neigung", "Timetable": "Fahrplan", "Distance": "Entfernung", "Distance to stop": "Entfernung zum Halt",
    "Train radio": "Zugfunk",
}
for i in "1234":
    GERMAN[f"Engine {i}"] = f"Motor {i}"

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

FORCE, EBRAKE, END = 300, 150, 140  # kN at the ends of the ring at 140 degrees, as in physics.json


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
        {"type": "dial", "at": [cx, cy], "radius": 196, "value": "loco.speed_kmh", "min": 0, "max": 180, "from": -END, "to": END, "step": 5, "numbers": 20, "numberSize": 25, "colour": INK, "needleColour": RING,
         "marks": [{"value": "cab.afb.speed_kmh", "colour": BLUE, "when": "cab.afb.speed_kmh > 0 and cab.afb.speed_kmh <= 180"}]},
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
    drive += [text(490, 445, "{cab.afb.speed_kmh:0}", 25, "centre", "#9cc8ff", when="cab.afb.speed_kmh > 0")]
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
    names = [("overview", "Overview"), ("engines", "Engines"), ("brakes", "Brakes"), ("trip", "Trip")]
    always = [line([(0, 690), (1024, 690)], GRID)] + [text(51 + 102 * i, 738, title, 20, "centre", BLACK) for i, (_, title) in enumerate(names)]
    always += messages(330, 636, 400, 46, 1, 21) + [box(330, 636, 400, 46, GRID, 2), box(734, 636, 284, 46, GRID, 2)]
    go = {f"tdd_key_{i + 1}": [{"page": page}] for i, (page, _) in enumerate(names)}
    head = lambda s: [text(24, 44, s, 28, colour=BLACK), text(1000, 44, "{world.time_of_day:time}", 24, "right", BLACK), line([(0, 60), (1024, 60)], GRID)]
    overview = column(74, 60, 440, "Traction", "kN", "loco.traction_force", 300000, BLUE, "{loco.traction_force / 1000:0}", 6)
    overview += column(238, 60, 440, "Electric brake", "kN", "loco.dynamic_brake_force", 150000, ORANGE, "{loco.dynamic_brake_force / 1000:0}", 5)
    overview += column(402, 60, 440, "Brake pipe", "bar", "loco.brake.pipe_pressure", 10, BLUE, "{loco.brake.pipe_pressure:0.0}", 5)
    overview += column(566, 60, 440, "Fuel", "%", None, 100, BLUE, "", 5)
    overview += clock(868, 128, 96) + [text(868, 268, "{track.stop.name}", 24, "centre", BLACK), line([(720, 300), (1016, 300)], GRID)]
    for i in range(4):
        x = 726 + 74 * i
        overview += [text(x + 33, 336, str(i + 1), 24, "centre", BLACK), box(x, 350, 66, 84, "#dde3e4"), box(x, 350, 66, 84, GRID, 2), text(x + 33, 402, "–", 26, "centre", PALE),
                     line([(x + 8, 358), (x + 58, 426)], PALE, 3, when=f"cab.own.engine_{i + 1} == 0")]
    overview += [text(868, 470, "Engines", 21, "centre", BLACK), text(868, 546, "Automatic drive", 20, "centre", PALE), text(868, 584, "{cab.afb.speed_kmh:0} km/h", 28, "centre", BLACK, when="cab.afb.speed_kmh > 0"), text(868, 584, "off", 28, "centre", BLACK, when="cab.afb.speed_kmh == 0")]
    # The engines: only their switches exist.
    engines = head("Engines")
    rows = [("Switch", ""), ("Speed of rotation", "1/min"), ("Power", "kW"), ("Coolant", "°C"), ("Oil pressure", "bar")]
    for i, (a, unit) in enumerate(rows):
        y = 170 + 78 * i
        engines += [text(30, y, a, 24, colour=BLACK), text(330, y, unit, 20, "right", PALE), line([(20, y + 28), (1004, y + 28)], GRID, 1)]
    for i in range(4):
        x = 440 + 158 * i
        engines += [text(x, 106, f"Engine {i + 1}", 23, "centre", BLACK), box(x - 62, 142, 124, 44, FIELD, when=f"cab.own.engine_{i + 1}"), box(x - 62, 142, 124, 44, GRID, 2),
                    text(x, 172, "on", 24, "centre", "#ffffff", when=f"cab.own.engine_{i + 1}"), text(x, 172, "off", 24, "centre", BLACK, when=f"not cab.own.engine_{i + 1}")]
        for j in range(1, 5):
            y = 170 + 78 * j
            engines += [box(x - 62, y - 30, 124, 44, "#dde3e4"), box(x - 62, y - 30, 124, 44, GRID, 2), text(x, y + 1, "–", 24, "centre", PALE)]
    engines += [text(30, 590, "Fuel", 24, colour=BLACK), box(378, 562, 598, 40, "#dde3e4"), box(378, 562, 598, 40, GRID, 2), text(677, 591, "–", 24, "centre", PALE)]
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
            "pages": {page: {"keys": go, "elements": e} for (page, _), e in zip(names, (overview, engines, brakes, trip))}}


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
        {"part": "lever_afb", "kind": "lever", "name": "Speed of the automatic drive (km/h)", "variable": "cab.afb.speed_kmh", "positions": [0], "turn": turn("x", (0, -24), (160, 24))},
        {"part": "lever_power", "kind": "lever", "name": "Traction and electric brake", "variable": "cab.combined_lever", "positions": [0], "turn": turn("x", (-1, -28), (0, 0), (1, 28))},
        {"part": "lever_brake", "kind": "lever", "name": "Train brake", "variable": "cab.brake_lever", "positions": [0, -1, 1, 2], "turn": turn("x", (-1, 32), (0, 20), (1, -24), (2, -38))},
        {"part": "lever_direct", "kind": "lever", "name": "Brake of the locomotive", "variable": "cab.direct_brake", "positions": [0], "turn": turn("x", (0, 24), (1, -24))},
        press("button_forward", "Forwards", [to("cab.reverser")]), press("button_neutral", "Neutral", [to("cab.reverser", "0")]), press("button_reverse", "Backwards", [to("cab.reverser", "-1")]),
        {**flick("switch_sand", "Sand"), "press": [to("cab.sander")], "release": [to("cab.sander", "0")]},
        press("button_parking", "Parking brake: apply or release", [to("cab.parking_brake", "cab.parking_brake ? 0 : 1")]),
        press("button_parking_on", "Apply the parking brake", [to("cab.parking_brake")]), press("button_parking_off", "Release the parking brake", [to("cab.parking_brake", "0")]),
        press("button_emergency", "Emergency brake", [to("cab.brake_lever", "2")], 0.010), press("valve_emergency", "Emergency brake valve", [to("cab.brake_lever", "2")], 0.014),
        # From here on most of them do nothing yet.
        {**flick("switch_horn", "Horn"), "press": [to("cab.horn.low", "cab.own.fuse_horn_low")], "release": [to("cab.horn.low", "0")]},
        switch("switch_lamps", "Headlamps: dipped or full beam", "headlamps", [0, 1], rock()), switch("switch_signal_lamps", "Lamps at the front", "signal_lamps", [0, 1], rock()),
        switch("switch_light", "Light in the cab", "cab_light", [0, 1], rock()),
        switch("switch_engines", "Diesel engines: start (forwards) or stop (backwards)", "engines", [0, 1, -1], rock(-1)),
        {"part": "switch_compressor", "kind": "switch", "name": "Air compressor", "variable": "cab.compressor", "positions": [0, 1], "turn": rock()},
        switch("switch_train_power", "Power for the coaches", "train_power", [0, 1], turn("z", (0, 75), (1, -75))),
        {"part": "switch_doors", "kind": "switch", "name": "Release the doors: none, left, right", "variable": "cab.doors.release", "positions": [0, 1, 2], "turn": turn("x", (0, 0), (1, 18), (2, -18))},
        press("button_release", "Release the brake of the locomotive" + LATER), press("button_overcharge", "Equalise the brake pipe" + LATER),
        press("button_pzb_order", "Train protection: order" + LATER), flick("switch_pzb_free", "Train protection: free" + LATER), flick("switch_pzb_watchful", "Train protection: acknowledge" + LATER),
        press("button_call", "Emergency call" + LATER), press("button_override", "Override the passengers' emergency brake" + LATER), press("button_fault", "Acknowledge a fault" + LATER), press("button_fire", "Fire alarm" + LATER),
        press("button_gauges", "Light of the gauges" + LATER), press("button_heat_off", "Air conditioner off" + LATER), press("button_lamp_test", "Lamp test" + LATER),
    ]
    for key, name in (("cool", "Air conditioner: cool"), ("air", "Air conditioner: fresh air"), ("warm", "Air conditioner: heat"), ("fan_more", "Fan: faster"), ("fan_less", "Fan: slower"), ("warmer", "Warmer"), ("cooler", "Cooler"),
                      ("window", "Heating of the windscreen"), ("wiper", "Wiper")):
        c.append(press(f"button_air_{key}", name + LATER, depth=0.0022))
    # First the key goes in, then it is turned, then a direction can be chosen. It waits below the desk until it is needed.
    c += [press("lock_key", "Key: insert", [to("cab.key", "cab.key == 0 ? 1 : cab.key")], 0),
          {"part": "switch_key", "kind": "switch", "name": "Key: turn, or take out in neutral", "variable": "cab.key", "positions": [0, 1, 2], "slide": turn("z", (0, -0.08), (1, 0), (2, 0)), "turn": turn("z", (0, 0), (1, 0), (2, -90))}]
    # Beside both side windows. `s` is 1 on the driver's side.
    for side, s in (("right", 1), ("left", -1)):
        c += [flick(f"switch_watchful_{side}", "Train protection: acknowledge" + LATER), press(f"button_order_{side}", "Train protection: order" + LATER), press(f"button_free_{side}", "Train protection: free" + LATER),
              {"part": f"lever_shunt_{side}", "kind": "lever", "name": "Traction", "variable": "cab.combined_lever", "positions": [0], "turn": turn("z", (0, -45 * s), (1, 45 * s))},
              press(f"button_stop_{side}", "Emergency brake", [to("cab.brake_lever", "2")], 0.006)]
    c += [{"part": "pedal_sifa", "kind": "button", "name": "Vigilance device" + LATER, "turn": turn("x", (0, 0), (1, 5))}, {"part": "pedal_right", "kind": "button", "name": "Foot switch" + LATER, "turn": turn("x", (0, 0), (1, 4))}]
    # The panel behind the driver
    for part, name in (("lzb", "Continuous train control (LZB)"), ("pzb", "Train protection (PZB)"), ("sifa", "Vigilance device (Sifa)")):
        c.append(switch(f"switch_{part}", name + ": in use or cut out", f"{part}_in_use", [0, 1], turn("z", (0, -90), (1, 0)), 1))
    for i in range(1, 5):
        c.append(switch(f"switch_engine_{i}", f"Engine {i}: in use or cut out", f"engine_{i}", [0, 1], turn("z", (0, -90), (1, 0)), 1))
    c += [press("button_battery_on", "Battery on" + LATER), press("button_battery_off", "Battery off" + LATER)]
    for part, name in (("light", "Fuse: reading light"), ("horn_high", "Fuse: high horn"), ("horn_low", "Fuse: low horn")):
        c.append(switch(f"breaker_{part}", name, f"fuse_{part}", [0, 1], turn("x", (0, -35), (1, 0)), 1, part != "horn_low"))
    return own, c


def cab():
    own, c = controls()
    screens = [main_display(), technical_display(), timetable(), radio()]
    lamps = [{"part": f"lamp_{name}", "on": f"cab.reverser == {value}", "colour": "#eef4ff"} for name, value in (("forward", 1), ("neutral", 0), ("reverse", -1))]
    lamps += [{"part": part, "on": "cab.parking_brake", "colour": "#ff3020"} for part in ("lamp_parking", "lamp_parking_rear")]
    # The needles stand at 0 in the model and go clockwise over 270 degrees. Their Y points into the panel, not to the driver.
    gauges = [{"part": f"needle_{part}", "value": f"loco.brake.{value}", "turn": turn("y", (0, 0), (10, 270))} for part, value in (("pipe", "pipe_pressure"), ("cylinder", "cylinder_pressure"))]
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
