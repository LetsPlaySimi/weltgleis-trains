"""Writes cab.json: what the levers and buttons of the cab do, and what the instruments and displays show.

python3 displays.py ../../vehicles/class-101/cab.json

The displays are laid out after [6] in measures.py. Fields of systems that the simulation does not have (line voltage, currents, train
protection) are there and stay empty; nothing shows a value that does not exist.
"""
import json
import math
import sys

INK, FAINT, LINE, BACK = "#b9bdbb", "#7f8583", "#8d9290", "#0d0f0f"
BLUE, YELLOW, RED = "#2b7fd6", "#d8c21f", "#d03a30"
LATER = " (not simulated yet)"

GERMAN = {
    "Force": "Kraft", "Sum:": "Summe:", "AFB off": "AFB aus", "State": "Zustand", "Train": "Zug", "Z/Br": "Z/Br",
    "Speed": "Geschwindigkeit", "Traction": "Zugkraft", "Electric brake": "E-Bremse", "Brake pipe": "Hauptluftleitung", "Brake cylinder": "Bremszylinder", "Direct brake": "Direkte Bremse", "Parking brake": "Federspeicher",
    "applied": "angelegt", "released": "gelöst", "Length": "Länge", "Mass": "Masse", "Highest speed": "Höchstgeschwindigkeit", "Destination": "Ziel", "Whole train": "Ganzer Zug", "Train data": "Zugdaten", "State of the locomotive": "Zustand der Lok",
    "Key not turned": "Schlüssel nicht gedreht", "No line voltage": "Keine Fahrleitungsspannung", "Parking brake on": "Federspeicher angelegt", "Wheel slip": "Schleudern/Gleiten", "Train brake": "Zugbremse", "Direction 0": "Richtung 0",
    "Timetable": "Fahrplan", "Station": "Betriebsstelle", "km/h": "km/h", "Stop": "Halt", "Gradient {track.gradient_permille:0.0} ‰": "Neigung {track.gradient_permille:0.0} ‰", "in km": "in km",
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


# ---- The display of the machine

def scale(x, y0, y1, values, step, size=17):
    """Small lines with numbers on the left of them. `values` are the lowest and the highest."""
    e, (lo, hi) = [], values
    v = lo
    while v <= hi:
        y = y0 + (y1 - y0) * (hi - v) / (hi - lo)
        e += [text(x - 12, n(y + 6), str(v), size, "right"), line([(x - 7, y), (x, y)], LINE, 2)]
        v += step
    return e


def clock(x, y, r):
    e = [{"type": "dial", "at": [x, y], "radius": r, "value": "0", "max": 60, "from": 0, "to": 360, "step": 5, "colour": INK, "needleColour": "#00000000"}]
    for radius, value, top in ((0.66, "world.time_of_day % 43200", 43200), (1.0, "world.time_of_day % 3600", 3600), (0.98, "world.time_of_day % 60", 60)):
        e.append({"type": "dial", "at": [x, y], "radius": n(r * radius), "value": value, "max": top, "from": 0, "to": 360, "colour": INK, "needleColour": INK if top != 60 else FAINT})
    return e


# What it says in the blue field, the most important first
MESSAGES = [("Key not turned", "cab.key < 2"), ("No line voltage", "loco.traction_lock == 2"), ("Parking brake on", "cab.parking_brake"), ("Wheel slip", "loco.wheel_slip"),
            ("Train brake", "loco.traction_lock == 4 and cab.combined_lever > 0"), ("Direction 0", "cab.reverser == 0 and cab.combined_lever != 0")]


def machine():
    top, low = 96, 470
    keys = 662
    always = [line([(0, keys), (1024, keys)], LINE, 2), line([(0, 560), (1024, 560)], LINE, 2)]
    always += [line([(x, keys), (x, 768)], LINE, 2) for x in range(102, 1000, 103)] + [line([(x, 560), (x, keys)], LINE, 2) for x in (300, 420, 760)]
    for i, name in ((1, "State"), (3, "Train"), (6, "Z/Br"), (9, "G")):
        always.append(text(51 + 103 * i, 706, name, 21, "centre"))
    always += [text(16, 620, "AFB {cab.afb.speed_kmh:0} km/h", 27, when="cab.afb.speed_kmh > 0"), text(16, 620, "AFB off", 27, colour=FAINT, when="cab.afb.speed_kmh == 0")]
    for i, (message, when) in enumerate(MESSAGES):
        shown = f"({when})" + "".join(f" and not ({w})" for _, w in MESSAGES[:i])
        always += [box(424, 574, 332, 74, BLUE, when=shown), text(590, 620, message, 24, "centre", "#ffffff", when=shown)]
    right = clock(896, 104, 84) + [text(896, 226, "{world.time_of_day:time}", 24, "centre")]
    volts = [text(98, 52, "kV", 20, "centre"), box(76, top, 44, low - top, LINE, 2), text(98, low + 34, "U", 20, "centre")] + scale(76, top, low, (0, 20), 5)
    amps = [text(702, 52, "A", 20, "centre"), box(680, top, 44, low - top, LINE, 2), text(702, low + 34, "I", 20, "centre")] + scale(680, top, low, (0, 600), 100)
    force = volts + amps + right + scale(226, top, low, (0, 80), 10) + [text(226, 52, "kN", 20, "centre")]
    # The simulation has one force for the locomotive; its four motors share it equally.
    for i in range(4):
        x = 238 + 98 * i
        force += [box(x, top, 40, low - top, "#2a2e2d", 2), bar(x, top, 40, low - top, "loco.traction_force / 4000", 80, BLUE), bar(x, top, 40, low - top, "loco.dynamic_brake_force / 4000", 80, YELLOW), text(x + 20, low + 34, f"FM{i + 1}", 20, "centre")]
    force += [text(896, 290, "Force", 24, "centre"), text(896, 322, "Sum:", 22, "centre"), text(896, 360, "{loco.traction_force / 1000:0} kN", 27, "centre", BLUE, when="loco.dynamic_brake_force <= 0"),
              text(896, 360, "{loco.dynamic_brake_force / 1000:0} kN", 27, "centre", YELLOW, when="loco.dynamic_brake_force > 0")]
    base = volts + amps + right
    state = [text(40, 58, "State of the locomotive", 28), *right]
    for i, (a, b) in enumerate((("Speed", "{loco.speed_kmh:0} km/h"), ("Traction", "{loco.traction_force / 1000:0} kN"), ("Electric brake", "{loco.dynamic_brake_force / 1000:0} kN"), ("Brake pipe", "{loco.brake.pipe_pressure:0.0} bar"),
                               ("Brake cylinder", "{loco.brake.cylinder_pressure:0.0} bar"), ("Direct brake", "{cab.direct_brake * 100:0} %"))):
        state += [text(40, 130 + 62 * i, a, 25, colour=FAINT), text(700, 130 + 62 * i, b, 28, "right")]
    state += [text(40, 502, "Parking brake", 25, colour=FAINT), text(700, 502, "applied", 28, "right", RED, when="cab.parking_brake"), text(700, 502, "released", 28, "right", when="not cab.parking_brake")]
    train = [text(40, 58, "Train data", 28), *right]
    for i, (a, b) in enumerate((("Length", "{train.length:0} m"), ("Mass", "{train.mass / 1000:0} t"), ("Highest speed", "{train.max_speed_kmh:0} km/h"), ("Destination", "{track.stop.name}"))):
        train += [text(40, 130 + 62 * i, a, 25, colour=FAINT), text(700, 130 + 62 * i, b, 28, "right")]
    train += [text(40, 410, "Whole train", 25, colour=FAINT), text(700, 410, "{train.traction_force / 1000:0} kN / {train.dynamic_brake_force / 1000:0} kN", 28, "right")]
    go = {"mtd_key_7": [{"page": "force"}], "mtd_key_2": [{"page": "state"}], "mtd_key_4": [{"page": "train"}], "mtd_key_0": [{"page": "base"}]}
    pages = {"force": force, "base": base, "state": state, "train": train}
    return {"part": "screen_mtd", "id": "mtd", "size": [1024, 768], "background": BACK, "always": always, "pages": {name: {"keys": go, "elements": e} for name, e in pages.items()}}


# ---- Timetable and radio

def timetable():
    """At night as on the photo: white on black, with a blue bar."""
    white, grey = "#e8e8e4", "#9a9a96"
    e = [line([(0, 58), (1024, 58)], white, 3), line([(180, 0), (180, 58)], white, 3), line([(820, 0), (820, 58)], white, 3), text(500, 41, "Timetable", 28, "centre", white), text(922, 41, "{world.time_of_day:time}", 28, "centre", white),
         line([(0, 100), (1024, 100)], white, 3)]
    columns = (0, 120, 330, 800)
    e += [line([(x, 100), (x, 640)], white, 3) for x in columns[1:]] + [line([(330 + 8, 100), (330 + 8, 640)], white, 2)]
    e += [text(a + 12, 88, t, 20, colour=grey) for a, t in zip(columns, ("km/h", "in km", "Station", "Stop"))]
    e += [line([(338, 100 + 90 * i), (800, 100 + 90 * i)], "#3a3a38", 1.5) for i in range(1, 6)]
    # What is reached last stands at the top, from below to above as in the real one.
    e += [text(108, 618, "{track.speed_limit_kmh:0}", 34, "right", white, "track.speed_limit_kmh > 0"),
          text(316, 528, "{track.station.next.distance / 1000:0.0}", 30, "right", white, "track.station.next.distance >= 0"), text(356, 528, "{track.station.next.name}", 30, colour=white),
          text(316, 168, "{track.stop.distance / 1000:0.0}", 30, "right", white, "track.stop.distance >= 0"), text(356, 168, "{track.stop.name}", 30, colour=white, when="track.stop.distance >= 0"), box(890, 140, 36, 30, white, 2, when="track.stop.distance >= 0")]
    e += [box(345, 598, 34, 20, white), box(0, 640, 1024, 52, "#2d4796"), text(20, 676, "{train.length:0} m   {train.mass / 1000:0} t   {train.max_speed_kmh:0} km/h", 26, colour=white), text(1004, 676, "Gradient {track.gradient_permille:0.0} ‰", 26, "right", white)]
    return {"part": "screen_table", "id": "table", "size": [1024, 768], "background": "#070707", "pages": {"table": {"elements": e}}}


def radio():
    pale, dim = "#a9adb0", "#5c6063"
    e = [text(150, 40, "{world.time_of_day:time}", 26, colour=pale), text(480, 40, "GSM-R", 28, "centre", pale), line([(110, 54), (860, 54)], dim, 2), line([(110, 0), (110, 391)], dim, 2)]
    e += [line([(110, 320), (956, 320)], dim, 2)] + [line([(x, 320), (x, 391)], dim, 2) for x in (230, 350, 470, 590, 710, 830)] + [line([(720, 54), (720, 320)], dim, 2), line([(720, 130), (956, 130)], dim, 2)]
    # Loudness, contrast and brightness
    e += [line([(30, 88), (80, 88), (80, 58)], pale, filled=True), box(37, 128, 36, 36, pale, 3, round=18), line([(55, 130), (55, 162)], pale, 14), box(43, 210, 24, 24, pale, 3, round=12)]
    return {"part": "screen_radio", "id": "radio", "size": [956, 391], "background": "#1b1d1f", "pages": {"radio": {"elements": e}}}


# ---- Levers and buttons

def turn(axis, *points):
    return {"axis": axis, "points": [list(p) for p in points]}


FIELDS = {"braking": "#ffb070", "train_power": "#fff2d0", "doors": "#ffd040", "sifa": "#fff2d0", "ebrake": "#ffe8b0", "main": "#ffe8b0", "alarm": "#ff4040", "55": "#70b8ff", "70": "#70b8ff", "85": "#70b8ff", "h": "#ff4040", "e40": "#fff2d0", "ende": "#ffd040",
          "b": "#70b8ff", "ue": "#70b8ff", "befehl": "#fff2d0", "500hz": "#ff4040", "1000hz": "#ffd040", "g": "#ff4040", "el": "#d0e8ff", "v40": "#fff2d0", "s": "#ff4040", "fault": "#fff2d0"}


def controls():
    own = [{"name": "lamp_test"}]

    def press(part, name, actions=(), depth=0.0030, **more):
        return {"part": part, "kind": "button", "name": name, "press": list(actions), "slide": turn("z", (0, 0), (1, -depth)), **more}

    def switch(part, name, positions, motion, start=0):
        """For a system that does not exist: only the switch moves."""
        variable = part.replace("switch_", "", 1)
        own.append({"name": variable, "min": min(positions), "max": max(positions), "start": start, "whole": True})
        return {"part": part, "kind": "switch", "name": name + LATER, "variable": f"cab.own.{variable}", "positions": positions, "turn": motion}

    def cam(part, name, count, step=45, start=0):
        """A rotary switch: its signs are `step` degrees apart, the first on the left."""
        half = (count - 1) / 2 * step
        return switch(part, name, list(range(count)), turn("z", (0, half), (count - 1, -half)), start)

    def flick(part, name, down=False, angle=17):
        """A small lever that springs back."""
        return {"part": part, "kind": "button", "name": name, "turn": turn("x", (0, 0), (1, -angle if down else angle))}

    to = lambda variable, value="1": {"set": variable, "to": value}
    test = {"press": [to("cab.own.lamp_test")], "release": [to("cab.own.lamp_test", "0")]}
    c = [
        {"part": "lever_afb", "kind": "lever", "name": "Speed of the automatic drive (km/h)", "variable": "cab.afb.speed_kmh", "positions": [0], "turn": turn("x", (0, -36), (230, 36))},
        # Traction and electric brake have a lever each, and the simulation has one value for both. Each lever goes over its half of it.
        {"part": "lever_power", "kind": "lever", "name": "Traction", "variable": "cab.combined_lever", "positions": [0], "turn": turn("x", (0, -36), (1, 36))},
        {"part": "lever_ebrake", "kind": "lever", "name": "Electric brake", "variable": "cab.combined_lever", "positions": [0], "turn": turn("x", (-1, -30), (0, 34))},
        {"part": "lever_brake", "kind": "lever", "name": "Train brake", "variable": "cab.brake_lever", "positions": [0, -1, 1, 2], "turn": turn("x", (-1, 44), (0, 32), (1, -24), (2, -40))},
        {"part": "lever_direct", "kind": "lever", "name": "Direct brake", "variable": "cab.direct_brake", "positions": [0], "turn": turn("x", (0, 0), (1, -24))},
        {"part": "lever_direction", "kind": "lever", "name": "Direction", "variable": "cab.reverser", "positions": [0, 1, -1], "turn": turn("x", (-1, -36), (0, -10), (1, 14))},
        press("lever_emergency", "Emergency brake", [to("cab.brake_lever", "2")], 0) | {"turn": turn("z", (0, 0), (1, 50))},
        {**flick("switch_sand", "Sand", True), "press": [to("cab.sander")], "release": [to("cab.sander", "0")]},
        press("button_parking_on", "Apply the parking brake", [to("cab.parking_brake")]), press("button_parking_off", "Release the parking brake", [to("cab.parking_brake", "0")]),
        press("button_lamp_test", "Test the lamps", depth=0.0012) | test, press("button_lamp_test_rear", "Test the lamps") | test,
        # The key of the driver's brake valve. First it goes in, then it is turned, then a direction can be chosen. It waits below the desk until it is needed.
        press("lock_key", "Key of the brake valve: insert", [to("cab.key", "cab.key == 0 ? 1 : cab.key")], 0),
        {"part": "switch_key", "kind": "switch", "name": "Key of the brake valve: turn, or take out in neutral", "variable": "cab.key", "positions": [0, 1, 2], "slide": turn("z", (0, -0.10), (1, 0), (2, 0)), "turn": turn("z", (0, 0), (1, 0), (2, -90))},
    ]
    # From here on most of them do nothing yet.
    two = turn("x", (0, -14), (1, 14))
    c += [{"part": "switch_compressor", "kind": "switch", "name": "Air compressor", "variable": "cab.compressor", "positions": [0, 1], "turn": two}, switch("switch_fans", "Fans", [0, 1], two), press("button_pzb_order", "Train protection: order (Befehl)" + LATER), flick("switch_pzb_free", "Train protection: free (Frei)" + LATER, True),
          flick("switch_pzb_watchful", "Train protection: acknowledge (Wachsam)" + LATER, True), switch("switch_pantograph", "Pantograph", [0, 1], two), {"part": "switch_main", "kind": "switch", "name": "Main switch", "variable": "cab.main_switch", "positions": [0, 1], "turn": two},
          switch("switch_train_power", "Power for the coaches", [0, 1], turn("z", (0, 40), (1, -40))), switch("switch_train_lights", "Lights of the train", [0, 1], two), flick("switch_release", "Release the brake" + LATER, True),
          switch("switch_headlamps", "Headlamps", [0, 1, 2, -1], turn("x", (-1, -20), (2, 20))), switch("switch_instrument_light", "Light of desk and instruments", [0, 1], two), switch("switch_cab_light", "Light in the cab", [0, 1], two),
          {"part": "switch_doors", "kind": "switch", "name": "Release of the doors: none, left, right", "variable": "cab.doors.release", "positions": [0, 1, 2], "turn": turn("z", (0, 0), (1, 45), (2, -45))}, press("button_blue", "Blue button" + LATER), press("button_overcharge", "Equalise the brake pipe" + LATER, depth=0.002),
          {**flick("switch_horn", "Horn"), "press": [to("cab.horn.low")], "release": [to("cab.horn.low", "0")]}, switch("switch_dim_digits", "Brightness of the digits", [0, 1], turn("x", (0, -7), (1, 7))), switch("switch_dim_dials", "Brightness of the dials", [0, 1], turn("x", (0, -7), (1, 7))),
          switch("switch_dim_lamps", "Brightness of the lamps", [0, 1], turn("x", (0, -7), (1, 7))),
          {"part": "pedal_sifa", "kind": "button", "name": "Vigilance device (Sifa)" + LATER, "turn": turn("x", (0, 0), (1, -3))}, press("pedal_horn", "Horn", [to("cab.horn.low")], 0.008, release=[to("cab.horn.low", "0")])]
    # Below the desk
    c += [cam("switch_afb", "Automatic drive on and off", 2), cam("switch_window_heating", "Heating of the windscreen", 3), cam("switch_floor_heating", "Heating of the floor", 3), cam("switch_foot_heating", "Heating at the feet", 3), cam("switch_fan", "Fan", 4),
          cam("switch_temperature", "Temperature", 5), cam("switch_climate", "Air conditioning", 4), cam("switch_pressure", "Protection from pressure waves", 2), cam("switch_dim_desk", "Brightness of the desk", 5), cam("switch_dim_cab", "Brightness of the cab", 5),
          {"part": "switch_wipers", "kind": "switch", "name": "Wipers: off, with pauses, 1, 2", "variable": "cab.wiper", "positions": [0, 1, 2, 3], "turn": turn("z", (0, 90), (3, -90))}]
    for side in ("right", "left"):
        c += [flick(f"switch_watchful_{side}", "Train protection: acknowledge (Wachsam)" + LATER, True), press(f"button_free_{side}", "Train protection: free (Frei)" + LATER),
              {"part": f"lever_shunt_{side}", "kind": "lever", "name": "Traction", "variable": "cab.combined_lever", "positions": [0], "turn": turn("z", (0, 28), (1, -28))},
              press(f"button_reading_{side}", "Reading lamp" + LATER, depth=0.002)]
    # The panel behind the driver
    c += [cam("switch_multiple", "Control of a second locomotive", 4, start=1), cam("switch_door_control", "Control of the doors", 3), cam("switch_signal_lamps", "Signal lamps", 3, start=1), cam("switch_lzb", "Continuous train control (LZB)", 2, start=1),
          cam("switch_battery", "Battery", 3, start=1), cam("switch_pantograph_choice", "Which pantograph", 4, start=1), cam("switch_brake_mode", "Kind of brake", 3, start=2), press("button_battery_test", "Test the battery" + LATER),
          cam("switch_ep_brake", "Electric control of the train brake", 2, 60, 1), cam("switch_el_pn", "Brake valve: electric or pneumatic", 2, 60), cam("switch_computer", "Central computer 1 or 2", 2, 60), cam("switch_machine_light", "Light in the machine room", 2, 60),
          cam("switch_wiper_circuit", "Circuit of the wipers", 6, 30)]
    return own, c


def gauges():
    # Y of the needles goes into the panel, so that a positive angle is clockwise for the driver.
    clock_ = lambda *points: turn("y", *points)
    return [
        # Clockwise degrees: braking up to 150 kN of the locomotive, driving up to 80 kN of each of the four motors
        {"part": "needle_force", "value": "loco.dynamic_brake_force > 0 ? -loco.dynamic_brake_force / 1000 * 118 / 150 : loco.traction_force / 4000 * 116 / 80", "turn": clock_((-118, -118), (116, 116))},
        {"part": "needle_speed", "value": "loco.speed_kmh", "turn": clock_((0, -121), (250, 121))}, {"part": "needle_set", "value": "cab.afb.speed_kmh", "turn": clock_((0, -121), (250, 121))},
        # One pressure for both bogies
        *[{"part": f"needle_cylinder_{i}", "value": "loco.brake.cylinder_pressure", "turn": clock_((0, -135), (10, 135))} for i in (1, 2)],
        {"part": "needle_pipe", "value": "loco.brake.pipe_pressure", "turn": clock_((0, -135), (12, 135))},
        # The battery is not simulated: its needle stays at zero.
        {"part": "needle_reservoir", "value": "train.main_reservoir_pressure", "turn": clock_((0, -135), (12, 135))}, {"part": "needle_battery", "value": "0", "turn": clock_((0, -45), (150, 45))},
    ]


def cab():
    own, c = controls()
    screens = [machine(), timetable(), radio()]
    lamps = [{"part": f"lamp_{name}", "on": "cab.own.lamp_test" + ({"ebrake": " or loco.dynamic_brake_force > 500", "main": " or not cab.main_switch"}.get(name, "")), "colour": colour} for name, colour in FIELDS.items()]
    lamps.append({"part": "lamp_parking", "on": "cab.parking_brake or cab.own.lamp_test", "colour": "#ffc020"})
    unknown = set(GERMAN) - used
    if unknown:
        print("Not on any screen:", sorted(unknown))
    return {"format": 1, "variables": own, "controls": c, "gauges": gauges(), "lamps": lamps, "screens": screens, "languages": {"de": {k: v for k, v in GERMAN.items() if k in used and k != v}}}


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
