"""Writes cab.json: what the levers and buttons of the cab do, and what the displays show.

python3 displays.py ../../vehicles/class-193/cab.json

The displays are drawn after photos and screenshots of the real ones. Fields of systems that the simulation does not have (train
protection, line voltage) are there and stay empty; nothing shows a value that does not exist.
"""
import json
import math
import sys

LINE, INK, FAINT, BACK = "#b9c6d6", "#e4e9ee", "#7f93ab", "#17386e"
BLUE, RED, YELLOW, ORANGE, RING = "#3f86e0", "#c8253c", "#e2d21c", "#e8902a", "#d3dade"
LATER = " (not simulated yet)"

GERMAN = {
    "Brake": "Bremsen", "Traction": "Zugkraft", "Main": "Haupt", "Data": "Daten", "Train data": "Zugdaten",
    "Length": "Länge", "Mass": "Masse", "Highest speed": "Höchstgeschwindigkeit", "Destination": "Ziel",
    "Brake applied": "Bremse angelegt", "Parking brake applied": "Federspeicher angelegt", "Direction neutral": "Fahrtrichtung neutral", "Key not turned": "Schlüssel nicht gedreht",
    "No line voltage": "Keine Fahrleitungsspannung", "Traction blocked: train brake": "Traktionssperre: Zugbremse", "Wheel slip": "Schleudern/Gleiten",
    "Overview": "Grundbild", "Brakes": "Bremse", "Trip": "Fahrt", "Electric brake": "E-Bremse", "Whole train": "Ganzer Zug",
    "Brake pipe": "Hauptluftleitung", "Brake cylinder": "Bremszylinder", "Direct brake": "Direkte Bremse", "Parking brake": "Federspeicher", "applied": "angelegt", "released": "gelöst",
    "Line voltage": "Fahrdrahtspannung", "Current": "Strom", "Automatic drive": "AFB", "off": "aus", "Next station": "Nächster Bahnhof",
    "Gradient": "Neigung", "Timetable": "Fahrplan", "Station": "Betriebsstelle", "Speed": "Geschw.", "Distance": "Entf.", "Distance to stop": "Entf. zum Halt", "Time": "Zeit",
    "Train radio": "Zugfunk",
}

CZECH = {
    "Brake": "Brzda", "Traction": "Tah", "Main": "Hlavní", "Data": "Data", "Train data": "Údaje o vlaku",
    "Length": "Délka", "Mass": "Hmotnost", "Highest speed": "Nejvyšší rychlost", "Destination": "Cíl",
    "Brake applied": "Brzda zabrzděna", "Parking brake applied": "Parkovací brzda zabrzděna", "Direction neutral": "Směr v neutrálu", "Key not turned": "Klíč není otočen",
    "No line voltage": "Chybí napětí v troleji", "Traction blocked: train brake": "Tah blokován: brzda vlaku", "Wheel slip": "Skluz kol",
    "Overview": "Přehled", "Brakes": "Brzdy", "Trip": "Jízda", "Electric brake": "El. brzda", "Whole train": "Celý vlak",
    "Brake pipe": "Hlavní potrubí", "Brake cylinder": "Brzdový válec", "Direct brake": "Přímočinná brzda", "Parking brake": "Parkovací brzda", "applied": "zabrzděna", "released": "odbrzděna",
    "Line voltage": "Napětí troleje", "Current": "Proud", "Automatic drive": "ARR", "off": "vyp.", "Next station": "Příští stanice",
    "Gradient": "Sklon", "Timetable": "Jízdní řád", "Station": "Stanice", "Speed": "Rychl.", "Distance": "Vzdál.", "Distance to stop": "Vzdál. k zastavení", "Time": "Čas",
    "Train radio": "Vlakové rádio",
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

FORCE, EBRAKE, END = 350, 240, 140  # kN at the ends of the ring at 140 degrees; the brake of this version has 240


def segment(cx, cy, r0, r1, a, b, colour, when=None):
    k = max(2, round(abs(b - a) / 5) + 1)
    out = [polar(cx, cy, r1, a + (b - a) * i / (k - 1)) for i in range(k)]
    back = [polar(cx, cy, r0, b + (a - b) * i / (k - 1)) for i in range(k)]
    return line(out + back, colour, filled=True, when=when)


def force_ring(cx, cy):
    r0, r1 = 134, 184
    e = []
    for side, top, step, value, colour in ((-1, EBRAKE, 20, "loco.dynamic_brake_force", ORANGE), (1, FORCE, 25, "loco.traction_force", BLUE)):
        count = top // step
        wide = END / count
        for i in range(count):
            e.append(segment(cx, cy, r0, r1, side * wide * i, side * wide * (i + 1), RING))
        # In quarters of a segment, from the first noticeable force on
        fine = count * 4
        for i in range(fine):
            level = (i + 0.5) * top / fine * 1000
            e.append(segment(cx, cy, r0, r1, side * END * i / fine, side * END * (i + 1) / fine, colour, f"{value} > {level:.0f}"))
        for i in range(count + 1):
            e.append(line([polar(cx, cy, r0 - 1, side * wide * i), polar(cx, cy, r1 + 1, side * wide * i)], BACK, 2))
        for v in range(40 if side < 0 else 50, top + 1, 40 if side < 0 else 50):
            x, y = polar(cx, cy, 108, side * END * v / top)
            e.append(text(n(x), n(y + 7), str(v), 19, "centre"))
    e.append(text(cx, cy - 101, "0", 19, "centre"))
    e.append(text(cx, cy + 10, "kN", 28, "centre"))
    # What the lever asks for
    e.append({"type": "dial", "at": [cx, cy], "radius": 202, "value": "0", "min": -1, "max": 1, "from": -END, "to": END, "needleColour": "#00000000", "colour": INK,
              "marks": [{"value": "cab.combined_lever > 0 ? cab.combined_lever * train.traction_force_max / 1000 / %d : cab.combined_lever * train.dynamic_brake_force_max / 1000 / %d" % (FORCE, EBRAKE), "colour": YELLOW}]})
    e += [box(cx - 49, cy + 72, 68, 42, RING), box(cx + 21, cy + 72, 28, 42, RING), text(cx - 15, cy + 101, "{cab.combined_lever * 100:+0}", 23, "centre", "#17263c"),
          text(cx + 35, cy + 101, "%", 22, "centre", "#17263c"), box(cx - 4, cy + 118, 8, 66, RING), text(cx - 18, cy + 178, "Brake", 21, "right"), text(cx + 24, cy + 178, "Traction", 21)]
    return e


def speed(cx, cy):
    return [
        {"type": "dial", "at": [cx, cy], "radius": 194, "value": "loco.speed_kmh", "min": 0, "max": 220, "from": -END, "to": END, "step": 5, "numbers": 20, "numberSize": 23, "colour": INK, "needleColour": RING,
         "marks": [{"value": "cab.afb.speed_kmh", "colour": BLUE, "when": "cab.afb.speed_kmh > 0"}]},
        box(cx - 39, cy - 39, 78, 78, RING, round=39), text(cx, cy + 10, "{loco.speed_kmh:0}", 28, "centre", "#17263c"),
        box(cx - 33, cy + 69, 66, 33, LINE, 2), text(cx, cy + 94, "km/h", 25, "centre")]


# Up to three messages, the most important first: text, colour, when
MESSAGES = [
    ("Key not turned", BLUE, "cab.key < 2"),
    ("No line voltage", RED, "loco.traction_lock == 2"),
    ("Parking brake applied", RED, "cab.parking_brake"),
    ("Wheel slip", ORANGE, "loco.wheel_slip"),
    ("Traction blocked: train brake", BLUE, "loco.traction_lock == 4 and cab.combined_lever > 0"),
    ("Direction neutral", BLUE, "cab.reverser == 0 and cab.combined_lever != 0"),
    ("Brake applied", BLUE, "loco.brake.cylinder_pressure > 0.3"),
]


def messages(x, y, w, h):
    e = []
    for i, (message, colour, when) in enumerate(MESSAGES):
        before = " + ".join(f"({m[2]})" for m in MESSAGES[:i])
        for row in range(min(i, 2) + 1):
            shown = f"({when})" + (f" and {before} == {row}" if i == 1 else f" and ({before}) == {row}" if i else "")
            e += [box(x + 1, y + h * row + 1, w - 2, h - 2, colour, when=shown), text(x + w / 2, y + h * row + h - 13, message, 20, "centre", "#ffffff", when=shown)]
    return e


def main_display():
    left, middle, right, top = 85, 530, 962, 470
    frame = [line([(left, 0), (left, 674)]), line([(middle, 0), (middle, 674)]), box(387, 8, 141, 26, LINE, 2), text(457, 29, "{world.time_of_day:time}", 22, "centre")]
    # Places for signs of the train protection
    frame += [box(92, 36, 61, 61, LINE, 2), box(465, 36, 61, 61, LINE, 2), box(93, 409, 55, 55, LINE, 2), box(470, 409, 55, 55, LINE, 2)]
    frame += [box(262, 357, 99, 53, LINE, 2), line([(295, 357), (295, 410)]), line([(328, 357), (328, 410)])]
    # The row of indicators, all of them for systems that do not exist yet
    frame += [line([(left, top), (right, top)]), line([(left, top + 63), (right, top + 63)])]
    frame += [line([(x, top), (x, top + 63)]) for x in (148, 212, 276, 340, 404, 467, 594, 657, 721, 785, 849, 884)]
    frame += [line([(0, y), (left, y)]) for y in (430, 511, 552, 593, 633)]
    # Messages
    frame += [box(middle, 533, 352, 41, LINE, 2), box(middle, 574, 352, 41, LINE, 2), box(middle, 615, 352, 41, LINE, 2), line([(882, 590), (right, 590)]), box(900, 614, 62, 60, LINE, 2)]
    sand = [line([(894, 522), (956, 522)], YELLOW, 3, when="cab.sander"), line([(898, 518), (908, 502), (922, 494), (936, 500), (944, 512), (952, 518)], YELLOW, filled=True, when="cab.sander")]
    keys = [text(18, 722, "Main", 23), text(258, 722, "Data", 23, "centre")]
    drive = frame + speed(312, 236) + force_ring(746, 244) + messages(middle, 533, 352, 41) + sand
    drive += [text(497, 443, "{cab.afb.speed_kmh:0}", 25, "centre", "#9cc8ff", when="cab.afb.speed_kmh > 0")]
    rows = [("Length", "{train.length:0} m"), ("Mass", "{train.mass / 1000:0} t"), ("Highest speed", "{train.max_speed_kmh:0} km/h"), ("Destination", "{track.stop.name}")]
    data = [text(40, 60, "Train data", 32), box(387, 8, 141, 26, LINE, 2), text(457, 29, "{world.time_of_day:time}", 22, "centre"), line([(40, 80), (962, 80)])]
    for i, (a, b) in enumerate(rows):
        data += [text(60, 150 + 62 * i, a, 26, colour=FAINT), text(430, 150 + 62 * i, b, 30)]
    go = {"ccd_key_1": [{"page": "main"}], "ccd_key_3": [{"page": "data"}]}
    return {"part": "screen_ccd", "id": "ccd", "size": [1024, 768], "background": BACK, "always": keys,
            "pages": {"main": {"keys": go, "elements": drive}, "data": {"keys": go, "elements": data}}}


# ---- The second display

def column(x, y, h, title, unit, value, top, colour, shown, ticks, w=46):
    """A bar with a scale."""
    e = [text(x + w / 2, y - 34, title, 18, "centre"), text(x + w / 2, y - 12, unit, 18, "centre", FAINT)]
    if value:
        e.append(bar(x, y, w, h, value, top, colour))
        e.append(text(x + w / 2, y + h + 28, shown, 22, "centre"))
    e.append(box(x, y, w, h, LINE, 2))
    for i in range(ticks + 1):
        ty = y + h - h * i / ticks
        e.append(line([(x - 9, ty), (x, ty)]))
        e.append(text(x - 13, n(ty + 6), f"{(float(top) / (1000 if float(top) >= 1000 else 1)) * i / ticks:g}", 16, "right"))
    return e


def second_display():
    names = [("overview", "Overview"), ("brakes", "Brakes"), ("trip", "Trip")]
    always = [text(24, 40, "{world.time_of_day:time}", 24), line([(0, 56), (1024, 56)]), line([(0, 690), (1024, 690)])]
    always += [text(46 + 106 * i, 728, title, 19, "centre") for i, (_, title) in enumerate(names)]
    go = {f"tdd_key_{i + 1}": [{"page": page}] for i, (page, _) in enumerate(names)}
    head = lambda s: text(512, 40, s, 28, "centre")
    green = "#39b86a"
    overview = [head("Overview")]
    overview += column(80, 140, 380, "Line voltage", "kV", None, 30, LINE, "", 6)
    overview += column(230, 140, 380, "Current", "A", None, 600, LINE, "", 6)
    overview += [line([(320, 80), (320, 670)])]
    overview += column(410, 140, 380, "Traction", "kN", "loco.traction_force", 350000, BLUE, "{loco.traction_force / 1000:0}", 7)
    overview += column(560, 140, 380, "Electric brake", "kN", "loco.dynamic_brake_force", 240000, ORANGE, "{loco.dynamic_brake_force / 1000:0}", 6)
    overview += [line([(650, 80), (650, 670)])]
    overview += column(740, 140, 380, "Brake pipe", "bar", "loco.brake.pipe_pressure", 6, green, "{loco.brake.pipe_pressure:0.0}", 6)
    overview += column(910, 140, 380, "Brake cylinder", "bar", "loco.brake.cylinder_pressure", 6, green, "{loco.brake.cylinder_pressure:0.0}", 6)
    overview += [text(345, 640, "Automatic drive", 20, colour=FAINT), text(620, 640, "{cab.afb.speed_kmh:0} km/h", 24, "right", when="cab.afb.speed_kmh > 0"), text(620, 640, "off", 24, "right", when="cab.afb.speed_kmh == 0")]
    brakes = [head("Brakes")]
    for x, title, value in ((260, "Brake pipe", "loco.brake.pipe_pressure"), (764, "Brake cylinder", "loco.brake.cylinder_pressure")):
        brakes += [{"type": "dial", "at": [x, 290], "radius": 180, "value": value, "min": 0, "max": 6, "step": 0.2, "numbers": 1, "numberSize": 26, "colour": INK, "needleColour": RING},
                   text(x, 440, "{%s:0.0} bar" % value, 28, "centre"), text(x, 100, title, 24, "centre", FAINT)]
    brakes += [text(80, 560, "Direct brake", 22, colour=FAINT), bar(330, 540, 300, 26, "cab.direct_brake", 1, ORANGE, across=True), box(330, 540, 300, 26, LINE, 2), text(655, 561, "{cab.direct_brake * 100:0} %", 22),
               text(80, 620, "Parking brake", 22, colour=FAINT), text(330, 620, "applied", 24, colour="#ff6a6a", when="cab.parking_brake"), text(330, 620, "released", 24, when="not cab.parking_brake")]
    trip = [head("Trip")]
    for i, (a, b, when) in enumerate((("Next station", "{track.station.next.name}", None), ("Distance", "{track.station.next.distance / 1000:0.0} km", "track.station.next.distance >= 0"), ("Destination", "{track.stop.name}", None),
                                      ("Distance to stop", "{track.stop.distance / 1000:0.0} km", "track.stop.distance >= 0"), ("Gradient", "{track.gradient_permille:0.0} ‰", None))):
        trip += [text(60, 140 + 66 * i, a, 24, colour=FAINT), text(400, 140 + 66 * i, b, 30, when=when)]
    trip += [text(60, 500, "Whole train", 24, colour=FAINT)]
    for i, (a, v, top, c) in enumerate((("Traction", "train.traction_force", "train.traction_force_max", BLUE), ("Electric brake", "train.dynamic_brake_force", "train.dynamic_brake_force_max", ORANGE))):
        y = 535 + 60 * i
        trip += [text(100, y + 22, a, 22), bar(400, y, 400, 28, v, top, c, across=True), box(400, y, 400, 28, LINE, 2), text(820, y + 22, "{%s / 1000:0} kN" % v, 22)]
    return {"part": "screen_tdd", "id": "tdd", "size": [1024, 768], "background": BACK, "always": always,
            "pages": {page: {"keys": go, "elements": e} for (page, _), e in zip(names, (overview, brakes, trip))}}


# ---- Timetable and radio

def timetable():
    dark, grey, paper = "#1c2024", "#8a9096", "#d9dcd6"
    e = [box(0, 0, 1024, 52, "#aeb4b4"), text(20, 37, "Timetable", 26, colour=dark), text(1004, 37, "{world.time_of_day:time}", 26, "right", dark), line([(0, 52), (1024, 52)], dark)]
    columns = (0, 170, 330, 760, 1024)
    e += [box(0, 52, 1024, 44, "#c3c8c6")]
    e += [text(a + 14, 83, t, 21, colour=dark) for a, t in zip(columns, ("Speed", "Distance", "Station", "Time"))]
    e += [line([(0, 96), (1024, 96)], dark)] + [line([(x, 52), (x, 690)], grey) for x in columns[1:-1]] + [line([(0, 96 + 85 * i), (1024, 96 + 85 * i)], grey, 1) for i in range(1, 7)]
    # The line that is reached last is at the top, as in the real one: from below to above.
    e += [text(150, 658, "{track.speed_limit_kmh:0}", 34, "right", dark, "track.speed_limit_kmh > 0"),
          text(312, 573, "{track.station.next.distance / 1000:0.0}", 30, "right", dark, "track.station.next.distance >= 0"), text(346, 573, "{track.station.next.name}", 30, colour=dark),
          text(312, 148, "{track.stop.distance / 1000:0.0}", 30, "right", dark, "track.stop.distance >= 0"), text(346, 148, "{track.stop.name}", 30, colour=dark)]
    e += [box(0, 610, 1024, 6, "#2a5bd0"), box(0, 690, 1024, 78, "#aeb4b4"), line([(0, 690), (1024, 690)], dark), text(20, 738, "{train.length:0} m   {train.mass / 1000:0} t   {train.max_speed_kmh:0} km/h", 26, colour=dark)]
    return {"part": "screen_table", "id": "table", "size": [1024, 768], "background": paper, "pages": {"table": {"elements": e}}}


def radio():
    pale, blue = "#e6ecff", "#2b3690"
    e = [text(16, 40, "{world.time_of_day:time}", 30, colour=pale), text(400, 40, "Train radio", 30, "centre", pale), line([(0, 56), (800, 56)], pale)]
    e += [line([(x, 330), (x, 400)], pale) for x in (160, 320, 480, 640)] + [line([(0, 330), (800, 330)], pale), line([(560, 56), (560, 330)], pale)] + [line([(560, 56 + 55 * i), (800, 56 + 55 * i)], pale, 1) for i in range(1, 5)]
    return {"part": "screen_radio", "id": "radio", "size": [800, 400], "background": blue, "pages": {"radio": {"elements": e}}}


# ---- Levers and buttons

def turn(axis, *points):
    return {"axis": axis, "points": [list(p) for p in points]}


def controls():
    own = []

    def press(part, name, actions=(), depth=0.0035, **more):
        c = {"part": part, "kind": "button", "name": name, "press": list(actions), "slide": turn("z", (0, 0), (1, -depth))}
        c.update(more)
        return c

    def switch(part, name, variable, positions, motion, start=0):
        """For a system that does not exist: only the switch moves."""
        own.append({"name": variable, "min": min(positions), "max": max(positions), "start": start, "whole": True})
        return {"part": part, "kind": "switch", "name": name + LATER, "variable": f"cab.own.{variable}", "positions": positions, "turn": motion}

    def flick(part, name, down=False, angle=18):
        """A small lever that springs back."""
        return {"part": part, "kind": "button", "name": name, "turn": turn("x", (0, 0), (1, -angle if down else angle))}

    to = lambda variable, value="1": {"set": variable, "to": value}
    c = [
        {"part": "lever_afb", "kind": "lever", "name": "Speed of the automatic drive (km/h)", "variable": "cab.afb.speed_kmh", "positions": [0], "turn": turn("x", (0, -38), (230, 38))},
        {"part": "lever_power", "kind": "lever", "name": "Traction and electric brake", "variable": "cab.combined_lever", "positions": [0], "turn": turn("x", (-1, -38), (0, 0), (1, 38))},
        {"part": "lever_brake", "kind": "lever", "name": "Train brake", "variable": "cab.brake_lever", "positions": [0, -1, 1, 2], "turn": turn("x", (-1, 36), (0, 24), (1, -26), (2, -40))},
        {"part": "lever_direct", "kind": "lever", "name": "Direct brake", "variable": "cab.direct_brake", "positions": [0], "turn": turn("x", (0, 0), (1, -24))},
        press("button_forward", "Forwards", [to("cab.reverser")]), press("button_neutral", "Neutral", [to("cab.reverser", "0")]), press("button_reverse", "Backwards", [to("cab.reverser", "-1")]),
        {**flick("switch_sand", "Sand"), "press": [to("cab.sander")], "release": [to("cab.sander", "0")]},
        press("button_parking_on", "Apply the parking brake", [to("cab.parking_brake")]), press("button_parking_off", "Release the parking brake", [to("cab.parking_brake", "0")]),
        press("button_emergency", "Emergency brake", [to("cab.brake_lever", "2")], 0.009),
        # From here on most of them do nothing yet.
        flick("switch_release", "Release the brake of the locomotive" + LATER), {**flick("switch_horn", "Horn"), "press": [to("cab.horn.low", "cab.own.fuse_horn_low")], "release": [to("cab.horn.low", "0")]},
        switch("switch_lamps", "Headlamps", "headlamps", [0, 1, -1], turn("x", (-1, -18), (1, 18))),
        switch("switch_light", "Light in the cab", "cab_light", [0, 1], turn("x", (0, 0), (1, 18))),
        switch("switch_pantograph", "Pantograph", "pantograph", [0, 1], turn("x", (0, 0), (1, 18))),
        {**flick("switch_main", "Main switch: off or on"), "press": [to("cab.main_switch", "cab.main_switch ? 0 : 1")]},
        switch("switch_heating", "Power for the coaches", "train_power", [0, 1], turn("z", (0, 45), (1, -45))),
        switch("switch_train_control", "Continuous train control", "train_control", [0, 1], turn("z", (0, -90), (1, 0))),
        {"part": "switch_compressor", "kind": "switch", "name": "Air compressor", "variable": "cab.compressor", "positions": [0, 1], "turn": turn("z", (0, 60), (1, -60))},
        press("button_pzb_order", "Train protection: order" + LATER), flick("switch_pzb_free", "Train protection: free" + LATER), flick("switch_pzb_watchful", "Train protection: acknowledge" + LATER),
        press("button_doors_left", "Release the doors on the left", [to("cab.doors.release_left")]), press("button_doors_close", "Close the doors", [to("cab.doors.close")], release=[to("cab.doors.close", "0")]), press("button_doors_right", "Release the doors on the right", [to("cab.doors.release_right")]),
        press("button_overcharge", "Equalise the brake pipe" + LATER), press("button_brake_off", "Cut out the driver's brake valve" + LATER),
        press("button_lamp_foot", "Light at the feet" + LATER),
    ]
    # First the key goes in, then it is turned, then a direction can be chosen. It waits below the desk until it is needed.
    c += [press("lock_key", "Key: insert", [to("cab.key", "cab.key == 0 ? 1 : cab.key")], 0),
          {"part": "switch_key", "kind": "switch", "name": "Key: turn, or take out in neutral", "variable": "cab.key", "positions": [0, 1, 2], "slide": turn("z", (0, -0.08), (1, 0), (2, 0)), "turn": turn("z", (0, 0), (1, 0), (2, -90))}]
    # Beside both doors, for looking out of the window. `s` is 1 where the door is on the right of the panel.
    for side, s in (("right", 1), ("left", -1)):
        c += [{**flick(f"switch_horn_{side}", "Horn"), "press": [to("cab.horn.low", "cab.own.fuse_horn_low")], "release": [to("cab.horn.low", "0")]}, {**flick(f"switch_doors_{side}", "Close the doors of the train"), "press": [to("cab.doors.close")], "release": [to("cab.doors.close", "0")]},
              flick(f"switch_watchful_{side}", "Train protection: acknowledge" + LATER), press(f"button_order_{side}", "Train protection: order" + LATER),
              press(f"button_forward_{side}", "Forwards", [to("cab.reverser")]), press(f"button_reverse_{side}", "Backwards", [to("cab.reverser", "-1")]),
              {"part": f"lever_shunt_{side}", "kind": "lever", "name": "Traction", "variable": "cab.combined_lever", "positions": [0], "turn": turn("z", (0, -30 * s), (1, 30 * s))},
              press(f"button_sos_{side}", "Emergency brake", [to("cab.brake_lever", "2")], 0.0012),
              {"part": f"lever_brake_{side}", "kind": "lever", "name": "Direct brake", "variable": "cab.direct_brake", "positions": [0], "turn": turn("z", (0, 32), (1, -32)) if s > 0 else turn("z", (0, -32), (1, 32))},
              press(f"pedal_window_{side}", "Vigilance device" + LATER, depth=0.006)]
    c += [{"part": "pedal_sifa", "kind": "button", "name": "Vigilance device" + LATER, "turn": turn("x", (0, 0), (1, 6))}, press("pedal_round", "Foot switch" + LATER, depth=0.010)]
    # The panel behind the driver
    for part, name, variable in (("switch_lzb", "Cut out the continuous train control (LZB)", "lzb_in_use"), ("switch_pzb", "Cut out the train protection (PZB)", "pzb_in_use"), ("switch_sifa", "Cut out the vigilance device (Sifa)", "sifa_in_use")):
        c.append(switch(part, name, variable, [0, 1], turn("z", (0, -90), (1, 0)), 1))
    c.append(switch("switch_signal_lamps", "Lamps", "signal_lamps", [0, 1, -1], turn("z", (-1, 45), (1, -45))))
    c += [press("button_battery_on", "Battery on" + LATER), press("button_battery_off", "Battery off" + LATER)]
    for part, name in (("light", "Fuse: reading light"), ("horn_high", "Fuse: high horn"), ("horn_low", "Fuse: low horn")):
        c.append(switch(f"breaker_{part}", name, f"fuse_{part}", [0, 1], turn("x", (0, -35), (1, 0)), 1) | ({"name": name} if part == "horn_low" else {}))
    return own, c


def cab():
    own, c = controls()
    screens = [main_display(), second_display(), timetable(), radio()]
    lamps = [{"part": f"lamp_{name}", "on": f"cab.reverser == {value}", "colour": "#eef4ff"} for name, value in (("forward", 1), ("neutral", 0), ("reverse", -1))]
    lamps.append({"part": "lamp_parking", "on": "cab.parking_brake", "colour": "#ff3020"})
    languages = {code: {k: v for k, v in words.items() if k in used} for code, words in (("de", GERMAN), ("cs", CZECH))}
    unknown = (set(GERMAN) | set(CZECH)) - used
    if unknown:
        print("Not on any screen:", sorted(unknown))
    return {"format": 1, "variables": own, "controls": c, "lamps": lamps, "screens": screens, "languages": languages}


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
