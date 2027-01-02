"""Writes cab.json: what the levers and buttons of the cab do, and what the displays show.

python3 displays.py ../../vehicles/class-620-a/cab.json ../../vehicles/class-620-b/cab.json

No photo shows the displays of this vehicle switched on. Thus their pages are estimates. The simulation has no single engines
and no train protection. Their fields and lamps are there and stay empty or dark; nothing shows a value that does not exist.
"""
import json
import math
import sys

LATER = " (not simulated yet)"
LINE, INK, FAINT, DARK = "#4a565e", "#f2f5f5", "#9fb0b8", "#0a0f13"
BLUE, RED, YELLOW, ORANGE, GREEN, FIELD = "#2f86d6", "#d0263a", "#e0c93a", "#e8902a", "#3fae5a", "#1a242b"

GERMAN = {
    "Drive": "Fahren", "Brake": "Bremse", "Trip": "Fahrt", "Train": "Zug", "Traction": "Zugkraft", "Retarder": "Retarder",
    "Train data": "Zugdaten", "Length": "Länge", "Mass": "Masse", "Highest speed": "Höchstgeschwindigkeit", "Destination": "Ziel", "Line": "Linie",
    "Brake applied": "Bremse angelegt", "Parking brake applied": "Federspeicher angelegt", "Direction neutral": "Fahrtrichtung wählen", "Desk not active": "Pult nicht aktiv",
    "Traction blocked: train brake": "Traktionssperre: Bremse", "Wheel slip": "Gleiten / Schleudern", "Ready": "Bereit",
    "Brake pipe": "Hauptluftleitung", "Brake cylinder": "Bremszylinder", "Parking brake": "Federspeicher", "applied": "angelegt", "released": "gelöst", "Lever": "Hebel",
    "Next station": "Nächster Bahnhof", "Next stop: {track.stop.name}": "Nächster Halt: {track.stop.name}", "Gradient": "Neigung", "Timetable": "Fahrplan", "Track": "Strecke",
    "Distance": "Entfernung", "Distance to stop": "Entfernung zum Halt", "Train radio": "Zugfunk", "Whole train": "Ganzer Zug", "Permitted speed": "Zulässige Geschwindigkeit",
    "Engines and doors: no data": "Motoren und Türen: keine Daten", "Forwards": "Vorwärts", "Backwards": "Rückwärts", "Neutral": "Neutral", "Direction": "Fahrtrichtung",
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


# ---- The main display: a touch screen

# The most important message first: text, color, when
MESSAGES = [
    ("Desk not active", BLUE, "cab.key < 2"),
    ("Parking brake applied", RED, "cab.parking_brake"),
    ("Wheel slip", ORANGE, "loco.wheel_slip"),
    ("Traction blocked: train brake", RED, "loco.traction_lock and cab.combined_lever > 0"),
    ("Direction neutral", BLUE, "cab.reverser == 0"),
    ("Brake applied", BLUE, "loco.brake.cylinder_pressure > 0.3"),
]


def messages(x, y, w, h, rows, size=24):
    e = []
    for i, (message, colour, when) in enumerate(MESSAGES):
        before = " + ".join(f"({m[2]})" for m in MESSAGES[:i])
        for row in range(min(i, rows - 1) + 1):
            shown = f"({when})" + (f" and ({before}) == {row}" if i else "")
            e += [box(x + 2, y + h * row + 2, w - 4, h - 4, colour, when=shown, round=6), text(x + 20, n(y + h * row + h / 2 + size * 0.36), message, size, colour="#ffffff", when=shown)]
    none = " + ".join(f"({m[2]})" for m in MESSAGES)
    return e + [text(x + 20, n(y + h / 2 + size * 0.36), "Ready", size, colour=FAINT, when=f"({none}) == 0")]


PAGES = ("drive", "Drive"), ("brake", "Brake"), ("trip", "Trip"), ("train", "Train")


def column(x, y, w, h, title, value, top, colour, shown, ticks, unit):
    e = [text(x + w / 2, y - 22, title, 24, "centre", FAINT), box(x, y, w, h, FIELD), bar(x, y, w, h, value, top, colour), box(x, y, w, h, LINE, 2)]
    for i in range(ticks + 1):
        ty = y + h - h * i / ticks
        e += [line([(x - 12, ty), (x, ty)], FAINT, 2), text(x - 20, n(ty + 7), f"{top / (1000 if top >= 1000 else 1) * i / ticks:g}", 20, "right", FAINT)]
    return e + [text(x + w / 2, y + h + 42, shown, 32, "centre"), text(x + w / 2, y + h + 70, unit, 20, "centre", FAINT)]


def main_display():
    always = [box(0, 0, 1024, 58, FIELD), text(24, 40, "{world.time_of_day:time}", 30), text(1000, 40, "{track.stop.name}", 28, "right"), line([(0, 58), (1024, 58)]), line([(0, 676), (1024, 676)])]
    head = lambda s: [text(512, 40, s, 28, "centre", FAINT)]
    tabs = []
    for i, (page, title) in enumerate(PAGES):
        here = f"cab.screen.main.page == {i}"
        used.add(title)
        tabs += [{"type": "button", "at": [12 + 252 * i, 690], "size": [244, 66], "text": title, "textSize": 28, "background": FIELD, "colour": INK, "press": [{"page": page}]}, box(12 + 252 * i, 690, 244, 5, BLUE, when=here)]
    drive = head("Drive")
    drive += column(110, 130, 84, 370, "Traction", "loco.traction_force", 120000, BLUE, "{loco.traction_force / 1000:0}", 6, "kN")
    drive += column(300, 130, 84, 370, "Retarder", "loco.dynamic_brake_force", 60000, ORANGE, "{loco.dynamic_brake_force / 1000:0}", 6, "kN")
    drive += [text(710, 210, "{loco.speed_kmh:0}", 120, "centre"), text(710, 258, "km/h", 30, "centre", FAINT),
              text(470, 340, "Permitted speed", 24, colour=FAINT), text(980, 340, "{track.speed_limit_kmh:0} km/h", 28, "right", when="track.speed_limit_kmh > 0"),
              text(470, 392, "Direction", 24, colour=FAINT), text(980, 392, "Forwards", 28, "right", when="cab.reverser > 0"), text(980, 392, "Neutral", 28, "right", when="cab.reverser == 0"), text(980, 392, "Backwards", 28, "right", when="cab.reverser < 0"),
              text(470, 444, "Lever", 24, colour=FAINT), text(980, 444, "{cab.combined_lever * 100:+0} %", 28, "right"),
              text(470, 496, "Engines and doors: no data", 22, colour=LINE)]
    drive += messages(0, 582, 1024, 46, 2)
    brake = head("Brake")
    for x, title, value, top in ((256, "Brake pipe", "loco.brake.pipe_pressure", 10), (768, "Brake cylinder", "loco.brake.cylinder_pressure", 6)):
        brake += [text(x, 112, title, 26, "centre", FAINT), {"type": "dial", "at": [x, 310], "radius": 170, "value": value, "min": 0, "max": top, "step": 0.2, "numbers": 1, "numberSize": 26, "colour": INK, "needleColour": RED},
                  text(x, 470, "{%s:0.0} bar" % value, 34, "centre")]
    brake += [text(60, 550, "Parking brake", 26, colour=FAINT), text(420, 550, "applied", 28, colour=RED, when="cab.parking_brake"), text(420, 550, "released", 28, colour=GREEN, when="not cab.parking_brake")]
    brake += messages(0, 582, 1024, 46, 2)
    trip = head("Trip")
    for i, (a, b, when) in enumerate((("Next station", "{track.station.next.name}", None), ("Distance", "{track.station.next.distance / 1000:0.0} km", "track.station.next.distance >= 0"), ("Destination", "{track.stop.name}", None),
                                      ("Distance to stop", "{track.stop.distance / 1000:0.0} km", "track.stop.distance >= 0"), ("Gradient", "{track.gradient_permille:0.0} ‰", None))):
        trip += [text(60, 140 + 78 * i, a, 26, colour=FAINT), text(420, 140 + 78 * i, b, 34, when=when), line([(60, 162 + 78 * i), (964, 162 + 78 * i)], FIELD, 2)]
    train = head("Train data")
    for i, (a, b) in enumerate((("Line", "{train.line}"), ("Destination", "{train.destination}"), ("Length", "{train.length:0} m"), ("Mass", "{train.mass / 1000:0} t"), ("Highest speed", "{train.max_speed_kmh:0} km/h"))):
        train += [text(60, 126 + 60 * i, a, 26, colour=FAINT), text(420, 126 + 60 * i, b, 32)]
    train += [text(60, 470, "Whole train", 26, colour=FAINT)]
    for i, (a, v, top, c) in enumerate((("Traction", "train.traction_force", "train.traction_force_max", BLUE), ("Retarder", "train.dynamic_brake_force", "train.dynamic_brake_force_max", ORANGE))):
        y = 500 + 62 * i
        train += [text(100, y + 28, a, 24), box(420, y, 380, 38, FIELD), bar(420, y, 380, 38, v, top, c, across=True), box(420, y, 380, 38, LINE, 2), text(820, y + 28, "{%s / 1000:0} kN" % v, 26)]
    return {"part": "screen_main", "id": "main", "size": [1024, 768], "background": DARK, "on": "cab.key > 0", "always": always + tabs,
            "pages": {page: {"elements": e} for (page, _), e in zip(PAGES, (drive, brake, trip, train))}}


# ---- Timetable and radio

def timetable():
    """Keys 1, 2 and 3 below the display choose its page."""
    dark, grey, paper = "#15181a", "#6d757a", "#dfe5dc"

    def rows(title, lines):
        r = [text(454, 46, title, 27, "centre", dark), text(912, 50, "{world.time_of_day:time}", 34, "centre", dark), line([(0, 68), (1024, 68)], dark)]
        for i, (name, value, when) in enumerate(lines):
            y = 130 + 84 * i
            r += [text(30, y, name, 28, colour=dark), text(430, y, value, 34, colour=dark, when=when), line([(0, y + 30), (1024, y + 30)], grey)]
        return r
    x = 0, 190, 372, 800, 1024
    e = [text(95, 48, "{train.max_speed_kmh:0} km/h", 28, "centre", dark), text(454, 46, "Timetable", 27, "centre", dark), text(912, 50, "{world.time_of_day:time}", 34, "centre", dark)]
    e += [line([(0, 68), (1024, 68)], dark), line([(190, 0), (190, 68)], dark), line([(718, 0), (718, 68)], dark), line([(0, 100), (1024, 100)], dark)]
    e += [text(1008, 93, "Next stop: {track.stop.name}", 22, "right", dark)]
    e += [line([(a, 100), (a, 640)], dark if i == 1 else grey) for i, a in enumerate(x[1:-1])]
    # The list is read from below to above. The last place is at the top, if it is not the next one.
    last = "track.stop.distance > track.station.next.distance + 50"
    e += [text(170, 624, "{track.speed_limit_kmh:0}", 32, "right", dark, "track.speed_limit_kmh > 0"), line([(178, 588), (190, 600), (178, 612), (166, 600)], dark, filled=True),
          text(354, 540, "{track.station.next.distance / 1000:0.0}", 30, "right", dark, "track.station.next.distance >= 0"), text(394, 540, "{track.station.next.name}", 30, colour=dark),
          text(354, 146, "{track.stop.distance / 1000:0.0}", 30, "right", dark, last), text(394, 146, "{track.stop.name}", 30, colour=dark, when=last)]
    e += [line([(0, 640), (1024, 640)], dark), box(0, 641, 1024, 50, "#d8d3b0"), text(20, 675, "{train.length:0} m   {train.mass / 1000:0} t", 25, colour=dark), box(0, 691, 1024, 77, "#9aa2a4"), line([(0, 691), (1024, 691)], dark)]
    e += [box(4 + 102 * i, 697, 98, 66, "#aeb5b6") for i in range(10)]
    dim = box(0, 0, 1024, 768, "#000000a0", when="cab.own.screen_light == 1")
    data = rows("Train data", [("Line", "{train.line}", None), ("Destination", "{train.destination}", None), ("Length", "{train.length:0} m", None), ("Mass", "{train.mass / 1000:0} t", None),
                               ("Highest speed", "{train.max_speed_kmh:0} km/h", None)])
    track = rows("Track", [("Permitted speed", "{track.speed_limit_kmh:0} km/h", "track.speed_limit_kmh > 0"), ("Gradient", "{track.gradient_permille:0.0} ‰", None), ("Next station", "{track.station.next.name}", None),
                           ("Distance", "{track.station.next.distance / 1000:0.0} km", "track.station.next.distance >= 0")])
    pages = {"table": e, "data": data, "track": track}
    keys = {f"table_key_{i + 1}": [{"page": page}] for i, page in enumerate(pages)}
    return {"part": "screen_table", "id": "table", "size": [1024, 768], "background": paper, "on": "cab.key > 0 and cab.own.screen_light < 2", "pages": {page: {"keys": keys, "elements": x + [dim]} for page, x in pages.items()}}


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

    def variable(name, low, high, start=0):
        own.append({"name": name, "min": low, "max": high, "start": start, "whole": True})

    def switch(part, name, called, positions, motion, start=0, later=True):
        """For a system that does not exist: only the switch moves."""
        variable(called, min(positions), max(positions), start)
        return {"part": part, "kind": "switch", "name": name + LATER * later, "variable": f"cab.own.{called}", "positions": positions, "turn": motion}

    def flick(part, name, angle=20, later=True, **more):
        """A small lever that springs back."""
        return {"part": part, "kind": "button", "name": name + LATER * later, "turn": turn("x", (0, 0), (1, angle)), **more}

    to = lambda what, value="1": {"set": what, "to": value}
    rock = lambda low=0, high=1: turn("x", (low, -18), (high, 18))
    variable("lamp_test", 0, 1)
    # Seen from the eyes of the driver, a lever that leans forward by more than approximately 15 degrees goes down on the screen again. Then the mouse cannot pull it to its end.
    c = [
        {"part": "lever_power", "kind": "lever", "name": "Traction and retarder", "variable": "cab.combined_lever", "positions": [0], "turn": turn("x", (-1, -25), (0, -4), (1, 14))},
        {"part": "lever_brake", "kind": "lever", "name": "Train brake", "variable": "cab.brake_lever", "positions": [0, -1, 1, 2], "turn": turn("x", (-1, 9), (0, 1), (1, -27), (2, -36))},
        {"part": "switch_direction", "kind": "switch", "name": "Direction: neutral, forwards, backwards", "variable": "cab.reverser", "positions": [0, 1, -1], "turn": turn("x", (-1, -20), (0, 0), (1, 20))},
        flick("switch_sand", "Sand", later=False, press=[to("cab.sander")], release=[to("cab.sander", "0")]),
        press("button_parking_on", "Apply the parking brake", [to("cab.parking_brake")]), press("button_parking_off", "Release the parking brake", [to("cab.parking_brake", "0")]),
        press("button_stop", "Emergency brake", [to("cab.brake_lever", "2")], 0.006),
        flick("switch_brake_test", "Lamp test", -20, later=False, press=[to("cab.own.lamp_test")], release=[to("cab.own.lamp_test", "0")]),
        switch("switch_screen_light", "Timetable display: bright, dim, off", "screen_light", [0, 1, 2], turn("z", (0, 60), (2, -60)), later=False),
        # Most of these do nothing yet.
        flick("switch_engine", "Engines: start or stop"), press("button_configuration", "Configuration of the train" + LATER),
        flick("switch_pzb_order", "Train protection: order"), flick("switch_pzb_free", "Train protection: free"), flick("switch_pzb_watchful", "Train protection: acknowledge"),
        flick("switch_microphone", "Microphone"), flick("switch_magnet_brake", "Magnetic track brake"),
        switch("switch_cab_light", "Light in the cab", "cab_light", [0, 1], rock()), switch("switch_gauge_light", "Light of the gauges", "gauge_light", [0, 1, 2], turn("z", (0, 60), (2, -60))),
        switch("switch_door_side", "Side of the doors: none, right, left", "door_side", [0, 1, -1], turn("z", (-1, 60), (0, 0), (1, -60)), later=False),
        press("button_doors_close", "Close the doors", [to("cab.doors.close")], release=[to("cab.doors.close", "0")]),
        press("button_doors_release", "Release the doors", [to("cab.doors.release_left", "cab.own.door_side == -1"), to("cab.doors.release_right", "cab.own.door_side == 1")]),
        press("button_doors_all", "Open all released doors", [to("cab.doors.open")], release=[to("cab.doors.open", "0")]), press("button_step", "Steps at the doors" + LATER),
        switch("switch_headlamps", "Headlamps: dipped or full beam", "headlamps", [0, 1], rock()), switch("switch_heating", "Heating of the cab", "heating", [0, 1], rock()), switch("switch_ventilation", "Fan", "fan", [0, 1], rock()),
        switch("switch_desk_light", "Light of the desk", "desk_light", [0, 1], rock()), switch("switch_temperature", "Temperature of the cab", "temperature", [0, 1, 2, 3], turn("z", (0, 90), (3, -90))),
        press("button_tunnel", "Passage of a tunnel" + LATER), press("button_wash", "Wash the windscreen" + LATER), {"part": "switch_wiper", "kind": "switch", "name": "Wiper: off, I, II, interval", "variable": "cab.wiper", "positions": [0, 2, 3, 1], "turn": turn("z", (0, 0), (1, -315), (2, -45), (3, -90))},
        press("button_fire", "Acknowledge the fire alarm" + LATER), switch("switch_override", "Override of the passengers' emergency brake: on, test, off", "brake_override", [1, 2, 0], turn("z", (0, 0), (1, -90), (2, -180)), 1),
        press("button_override", "Override the passengers' emergency brake now" + LATER),
        switch("switch_car_light", "Light in the cars", "car_light", [0, 1], rock(), 1), switch("switch_signal_lamps", "Lamps at the front: 0, 3, 4, 2", "signal_lamps", [0, 1, 2, 3], turn("z", (0, 0), (1, -50), (2, -95), (3, -310))),
        press("button_speech_request", "Speak to the cab" + LATER), press("button_announcement", "Announcement for the passengers" + LATER), press("button_intercom", "Speak to a passenger" + LATER),
        press("button_stop_request", "Request for a stop" + LATER), press("button_call", "Call" + LATER),
        {"part": "pedal_sifa", "kind": "button", "name": "Vigilance device" + LATER, "turn": turn("x", (0, 0), (1, 5))},
        # The cupboard at the right
        switch("switch_sifa", "Vigilance device (Sifa): in use or cut out", "sifa_in_use", [0, 1], turn("z", (0, -90), (1, 0)), 1), switch("switch_pzb", "Train protection (PZB): in use or cut out", "pzb_in_use", [0, 1], turn("z", (0, -90), (1, 0)), 1),
    ]
    for part, name in (("pzb", "train protection"), ("sifa", "vigilance device"), ("radio", "radio"), ("wiper", "wiper")):
        c.append(switch(f"breaker_{part}", f"Fuse: {name}", f"fuse_{part}", [0, 1], turn("x", (0, -35), (1, 0)), 1))
    # First the key goes in, then it is turned. Then the driver can choose a direction. Until then, the key is behind the panel.
    c += [press("lock_key", "Key: insert", [to("cab.key", "cab.key == 0 ? 1 : cab.key")], 0),
          {"part": "switch_key", "kind": "switch", "name": "Key: turn, or take out in neutral", "variable": "cab.key", "positions": [0, 1, 2], "slide": turn("z", (0, -0.08), (1, 0), (2, 0)), "turn": turn("z", (0, 0), (1, 0), (2, -90))}]
    return own, c


def lamps():
    """Lamps with a value in the simulation light when it is true. The others light only during the lamp test."""
    amber, white, blue, red, green = "#ffb020", "#f4f4ec", "#3aa0ff", "#ff3020", "#40e070"
    real = {"sand": "cab.sander", "slip": "loco.wheel_slip", "traction_lock": "loco.traction_lock", "cylinder": "loco.brake.cylinder_pressure > 3.0", "parking": "cab.parking_brake",
            "doors_left": "cab.doors.release_left", "doors_right": "cab.doors.release_right"}
    shades = {"sifa": white, "beam": blue, "sand": amber, "doors_left": white, "doors_right": white, "step": amber, "fault": white, "slip": blue, "direction_fault": red, "traction_lock": red,
              "brake_fault": red, "cylinder": amber, "magnet": amber, "brake_test": white, "parking": red,
              "pzb_55": blue, "pzb_70": blue, "pzb_85": blue, "pzb_40": blue, "pzb_60": blue, "pzb_befehl": white, "pzb_500hz": red, "pzb_1000hz": amber}
    return [{"part": f"lamp_{k}", "on": (f"cab.key == 2 and ({real[k]}) or " if k in real else "") + "cab.own.lamp_test", "colour": v} for k, v in shades.items()]


def cab():
    own, c = controls()
    screens = [main_display(), timetable(), radio()]
    # The needles stand at 0 in the model. Their Y points into the panel, so a positive angle is clockwise for the driver.
    gauges = [{"part": "needle_speed", "value": "loco.speed_kmh", "turn": turn("y", (0, 0), (160, 235))}]
    gauges += [{"part": f"needle_{part}", "value": f"loco.brake.{value}", "turn": turn("y", (0, 0), (12, 258))} for part, value in (("cylinder", "cylinder_pressure"), ("cylinder_rear", "cylinder_pressure"), ("pipe", "pipe_pressure"))]
    gauges.append({"part": "needle_reservoir", "value": "train.main_reservoir_pressure", "turn": turn("y", (0, 0), (12, 258))})
    missing, unknown = sorted(s for s in used if s not in GERMAN and any(ch.isalpha() for ch in s) and "{" not in s and len(s) > 2 and s not in ("bar", "km/h")), set(GERMAN) - used
    if missing or unknown:
        print("Without a translation:", missing, "- not on any screen:", sorted(unknown))
    return {"format": 1, "variables": own, "controls": c, "gauges": gauges, "lamps": lamps(), "screens": screens, "languages": {"de": {k: v for k, v in GERMAN.items() if k in used and k != v}}}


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
    for path in sys.argv[1:]:
        with open(path, "w", encoding="utf-8") as f:
            f.write(write(cab()) + "\n")
