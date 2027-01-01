"""Writes cab.json: what the levers and switches of the cab do, and what the instruments and the two displays show.

python3 displays.py ../../vehicles/class-111/cab.json

What the simulation does not have (pantograph, main switch, lights, horn, doors, train protection, heating) has its switches, which only move.
Its instruments stay at 0 and its lamps stay dark: nothing shows a value that does not exist.
"""
import json
import sys

LATER = " (not simulated yet)"
WHITE, GREY, FAINT, BLUE, INK, DIM = "#e8e8e4", "#9a9a96", "#3a3a38", "#2d4796", "#a9adb0", "#5c6063"
GERMAN = {
    "Timetable": "Fahrplan", "Station": "Betriebsstelle", "Stop": "Halt", "in km": "in km", "km/h": "km/h", "Gradient {track.gradient_permille:0.0} ‰": "Neigung {track.gradient_permille:0.0} ‰",
    "Train data": "Zugdaten", "Train": "Zug", "Destination": "Ziel", "Length": "Länge", "Mass": "Masse", "Highest speed": "Höchstgeschwindigkeit", "Traction of the train": "Zugkraft des Zuges", "Electric brakes of the train": "E-Bremsen des Zuges",
    "Key not turned": "Schlüssel nicht gedreht", "No line voltage": "Keine Fahrleitungsspannung", "Hand brake on": "Handbremse angelegt", "Wheel slip": "Schleudern/Gleiten", "Train brake": "Zugbremse", "Direction 0": "Richtung 0",
}
# What the lower edge of the timetable says, the most important first
MESSAGES = [("Key not turned", "cab.key < 2"), ("No line voltage", "loco.traction_lock == 2"), ("Hand brake on", "cab.parking_brake"), ("Wheel slip", "loco.wheel_slip"),
            ("Train brake", "loco.traction_lock == 4 and cab.combined_lever > 0"), ("Direction 0", "cab.reverser == 0 and cab.combined_lever != 0")]


def text(x, y, s, size=20, align="left", colour=WHITE, when=None):
    e = {"type": "text", "at": [x, y], "text": s, "size": size, "colour": colour}
    if align != "left":
        e["align"] = align
    if when:
        e["when"] = when
    return e


def box(x, y, w, h, colour, line=0, when=None, round=0):
    return {"type": "box", "at": [x, y], "size": [w, h], "colour": colour, **({"line": line} if line else {}), **({"round": round} if round else {}), **({"when": when} if when else {})}


def line(points, colour=WHITE, width=3):
    x, y = points[0]
    return {"type": "line", "at": [x, y], "points": [[a - x, b - y] for a, b in points], "line": width, "colour": colour}


def timetable():
    """White on black, as at night. Key 1 shows the timetable, key 2 the data of the train."""
    always = [line([(0, 58), (1024, 58)]), line([(180, 0), (180, 58)]), line([(820, 0), (820, 58)]), text(922, 41, "{world.time_of_day:time}", 28, "centre"), text(90, 41, "{train.line}", 28, "centre")]
    for i, (message, when) in enumerate(MESSAGES):
        shown = f"({when})" + "".join(f" and not ({w})" for _, w in MESSAGES[:i])
        always += [box(0, 700, 1024, 68, "#8a6a10", when=shown), text(512, 746, message, 34, "centre", when=shown)]
    columns = (0, 120, 330, 800)
    e = [text(500, 41, "Timetable", 28, "centre"), line([(0, 100), (1024, 100)])] + [line([(x, 100), (x, 640)]) for x in columns[1:]]
    e += [text(a + 12, 88, t, 20, colour=GREY) for a, t in zip(columns, ("km/h", "in km", "Station", "Stop"))]
    e += [line([(338, 100 + 90 * i), (800, 100 + 90 * i)], FAINT, 1.5) for i in range(1, 6)]
    # What is reached last stands at the top.
    e += [text(108, 618, "{track.speed_limit_kmh:0}", 34, "right", when="track.speed_limit_kmh > 0"), text(316, 528, "{track.station.next.distance / 1000:0.0}", 30, "right", when="track.station.next.distance >= 0"), text(356, 528, "{track.station.next.name}", 30),
          text(316, 168, "{track.stop.distance / 1000:0.0}", 30, "right", when="track.stop.distance >= 0"), text(356, 168, "{track.stop.name}", 30, when="track.stop.distance >= 0"), box(890, 140, 36, 30, WHITE, 2, when="track.stop.distance >= 0"),
          box(345, 598, 34, 20, WHITE), box(0, 640, 1024, 52, BLUE), text(20, 676, "{train.length:0} m   {train.mass / 1000:0} t   {train.max_speed_kmh:0} km/h", 26), text(1004, 676, "Gradient {track.gradient_permille:0.0} ‰", 26, "right")]
    data = [text(500, 41, "Train data", 28, "centre")]
    for i, (a, b) in enumerate((("Train", "{train.line}"), ("Destination", "{train.destination}"), ("Length", "{train.length:0} m"), ("Mass", "{train.mass / 1000:0} t"), ("Highest speed", "{train.max_speed_kmh:0} km/h"),
                                ("Traction of the train", "{train.traction_force / 1000:0} kN"), ("Electric brakes of the train", "{train.dynamic_brake_force / 1000:0} kN"))):
        y = 140 + 80 * i
        data += [text(30, y, a, 28, colour=GREY), text(994, y, b, 32, "right"), line([(0, y + 28), (1024, y + 28)], FAINT, 1.5)]
    go = {"table_key_1": [{"page": "table"}], "table_key_2": [{"page": "data"}]}
    return {"part": "screen_table", "id": "table", "size": [1024, 768], "background": "#070707", "always": always, "pages": {"table": {"keys": go, "elements": e}, "data": {"keys": go, "elements": data}}}


def radio():
    e = [text(150, 40, "{world.time_of_day:time}", 26, colour=INK), text(480, 40, "GSM-R", 28, "centre", INK), line([(110, 54), (956, 54)], DIM, 2), line([(110, 0), (110, 391)], DIM, 2), line([(110, 320), (956, 320)], DIM, 2)]
    e += [line([(x, 320), (x, 391)], DIM, 2) for x in (230, 350, 470, 590, 710, 830)] + [line([(720, 54), (720, 320)], DIM, 2), line([(720, 130), (956, 130)], DIM, 2)]
    return {"part": "screen_radio", "id": "radio", "size": [956, 391], "background": "#1b1d1f", "pages": {"radio": {"elements": e}}}


def turn(axis, *points):
    return {"axis": axis, "points": [list(p) for p in points]}


def controls():
    own = [{"name": "lamp_test"}]
    to = lambda variable, value="1": {"set": variable, "to": value}

    def press(part, name, actions=(), depth=0.0040, **more):
        return {"part": part, "kind": "button", "name": name, "press": list(actions), "slide": turn("z", (0, 0), (1, -depth)), **more}

    def switch(part, name, motion, positions=(0, 1), start=0):
        """For a system that does not exist: only the switch moves."""
        v = part.removeprefix("switch_")
        own.append({"name": v, "min": min(positions), "max": max(positions), "start": start, "whole": True})
        return {"part": part, "kind": "switch", "name": name + LATER, "variable": f"cab.own.{v}", "positions": list(positions), "turn": motion}

    def flick(part, name, angle=-17, **more):
        """A small lever that springs back."""
        return {"part": part, "kind": "button", "name": name, "turn": turn("x", (0, 0), (1, angle)), **more}

    c = [
        # The simulation has one value for traction and electric brake. Each of the two levers goes over its half of it.
        {"part": "lever_power", "kind": "lever", "name": "Traction", "variable": "cab.combined_lever", "positions": [0], "turn": turn("x", (0, -36), (1, 36))},
        {"part": "lever_ebrake", "kind": "lever", "name": "Electric brake", "variable": "cab.combined_lever", "positions": [0], "turn": turn("x", (-1, -34), (0, 30))},
        {"part": "lever_brake", "kind": "lever", "name": "Train brake", "variable": "cab.brake_lever", "positions": [0, -1, 1, 2], "turn": turn("x", (-1, 42), (0, 28), (1, -24), (2, -42))},
        {"part": "lever_direct", "kind": "lever", "name": "Brake of the locomotive", "variable": "cab.direct_brake", "positions": [0], "turn": turn("x", (0, 32), (1, -34))},
        {"part": "lever_direction", "kind": "lever", "name": "Direction", "variable": "cab.reverser", "positions": [0, 1, -1], "turn": turn("z", (-1, -24), (0, 0), (1, 24))},
        {"part": "wheel_hand_brake", "kind": "switch", "name": "Hand brake: apply or release", "variable": "cab.parking_brake", "positions": [0, 1], "turn": turn("z", (0, 0), (1, -300))},
        flick("switch_sand", "Sand", press=[to("cab.sander")], release=[to("cab.sander", "0")]),
        press("lock_key", "Key: insert", [to("cab.key", "cab.key == 0 ? 1 : cab.key")], 0),
        {"part": "switch_key", "kind": "switch", "name": "Key: turn, or take out in neutral", "variable": "cab.key", "positions": [0, 1, 2], "slide": turn("z", (0, -0.09), (1, 0), (2, 0)), "turn": turn("z", (0, 0), (1, 0), (2, -90))},
        press("button_lamp_test", "Test the lamps", [to("cab.own.lamp_test")], release=[to("cab.own.lamp_test", "0")]),
        # From here on nothing happens yet.
        press("button_sifa", "Vigilance device (Sifa)" + LATER, depth=0.006), {"part": "pedal_sifa", "kind": "button", "name": "Vigilance device (Sifa)" + LATER, "turn": turn("x", (0, 0), (1, -3))},
        flick("switch_pzb_order", "Train protection: order (Befehl)" + LATER), flick("switch_pzb_free", "Train protection: free (Frei)" + LATER), flick("switch_pzb_watchful", "Train protection: acknowledge (Wachsam)" + LATER),
        flick("switch_horn", "Horn" + LATER), flick("switch_wheel_slip", "Protection against wheel slip" + LATER), flick("switch_washer", "Water for the wipers" + LATER) | {"turn": turn("z", (0, 0), (1, -40))},
        press("button_overcharge", "Equalise the brake pipe" + LATER), press("button_reading", "Reading lamp" + LATER), press("button_battery_on", "Battery on" + LATER), press("button_battery_off", "Battery off" + LATER),
        switch("switch_tap_changer", "Tap changer by hand: down or up", turn("z", (-1, 40), (1, -40)), (0, 1, -1)),
    ]
    rock = turn("x", (0, -14), (1, 14))
    for part, name in (("pantograph", "Pantograph"), ("main", "Main switch"), ("compressor", "Air compressor"), ("fans", "Fans"), ("doors", "Doors"), ("train_lights", "Lights of the train"), ("headlamps", "Headlamps"), ("tail_lamps", "Tail lamps"),
                       ("cab_light", "Light in the cab"), ("heating", "Heating of the cab"), ("desk_light", "Light of the instruments"), ("foot_heating", "Heating at the feet"), ("window_heating", "Heating of the windscreen")):
        c.append(switch(f"switch_{part}", name, rock))
    c += [switch("switch_train_power", "Power for heating the coaches", turn("z", (0, 40), (1, -40))), switch("switch_wipers", "Wipers", turn("z", (0, 0), (2, -90)), (0, 1, 2)),
          switch("switch_pzb", "Train protection (PZB): in use or cut out", turn("z", (0, 90), (1, 0)), start=1), switch("switch_sifa", "Vigilance device (Sifa): in use or cut out", turn("z", (0, 90), (1, 0)), start=1)]
    return own, c


def cab():
    own, c = controls()
    # Y of the needles goes into the panel, so a positive angle is clockwise for the driver. The angles are those of the scales in desk.py.
    gauge = lambda part, value, *points: {"part": part, "value": value, "turn": turn("y", *points)}
    gauges = [
        # Braking up to 150 kN of the locomotive, driving up to 80 kN of each of its four motors, which share the force equally
        gauge("needle_force", "loco.dynamic_brake_force > 0 ? -loco.dynamic_brake_force / 1000 * 118 / 150 : loco.traction_force / 4000 * 116 / 80", (-118, -118), (116, 116)),
        gauge("needle_speed", "loco.speed_kmh", (0, -125), (180, 125)), gauge("needle_pipe", "loco.brake.pipe_pressure", (0, -135), (12, 135)),
        # One pressure for both bogies
        *[gauge(f"needle_cylinder_{i}", "loco.brake.cylinder_pressure", (0, -135), (10, 135)) for i in (1, 2)],
        # Main air reservoir, line voltage and current are not simulated: their needles stay at zero.
        gauge("needle_reservoir", "0", (0, -135), (12, 135)), gauge("needle_voltage", "0", (0, -110), (20, 110)), gauge("needle_current", "0", (0, -110), (600, 110)),
    ]
    works = {"ebrake": "loco.dynamic_brake_force > 500", "slip": "loco.wheel_slip", "parking": "cab.parking_brake"}
    colours = {"55": "#70b8ff", "70": "#70b8ff", "85": "#70b8ff", "1000hz": "#ffd040", "500hz": "#ff4040", "befehl": "#fff2d0", "sifa": "#fff2d0", "main": "#fff2d0", "train_power": "#fff2d0", "ebrake": "#ffd040", "slip": "#ff4040", "doors": "#ffd040", "parking": "#ff4040"}
    lamps = [{"part": f"lamp_{name}", "on": "cab.own.lamp_test" + (f" or {works[name]}" if name in works else ""), "colour": colour} for name, colour in colours.items()]
    return {"format": 1, "variables": own, "controls": c, "gauges": gauges, "lamps": lamps, "screens": [timetable(), radio()], "languages": {"de": {k: v for k, v in GERMAN.items() if k != v}}}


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
