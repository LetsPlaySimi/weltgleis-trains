"""Writes cab.json: what the levers and switches of the cab do, and what the instruments and displays show.

python3 displays.py ../../vehicles/ic-driving-trailer/cab.json

Fields and switches of systems that the simulation does not have are there and stay empty; nothing shows a value that does not exist.
What each switch of the real one is for is partly an estimate, see cab.py.
"""
import json
import math
import sys

LINE, INK, FAINT, BACK = "#b9c6d6", "#e4e9ee", "#7f93ab", "#17386e"
BLUE, RED, YELLOW, ORANGE, RING = "#3f86e0", "#c8253c", "#e2d21c", "#e8902a", "#d3dade"
LATER = " (not simulated yet)"

GERMAN = {
    "Timetable": "Fahrplan", "Speed": "Geschw.", "Distance": "Entf.", "Station": "Betriebsstelle", "Time": "Zeit",
    "Train": "Zug", "Trip": "Fahrt", "Traction": "Zugkraft", "Electric brake": "E-Bremse", "Brake pipe": "Hauptluftleitung", "Brake cylinder": "Bremszylinder",
    "Length": "Länge", "Mass": "Masse", "Highest speed": "Höchstgeschwindigkeit", "Automatic drive": "AFB", "off": "aus",
    "Parking brake": "Feststellbremse", "applied": "angelegt", "released": "gelöst",
    "Next station": "Nächster Bahnhof", "Destination": "Ziel", "Distance to stop": "Entf. zum Halt", "Gradient": "Neigung", "Train radio": "Zugfunk",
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


def main_display():
    """The large display: the timetable, the forces and the brakes of the train, and what lies ahead."""
    dark, grey, paper = "#1c2024", "#8a9096", "#d9dcd6"
    names = [("table", "Timetable"), ("train", "Train"), ("trip", "Trip")]
    go = {f"main_key_{i + 1}": [{"page": page}] for i, (page, _) in enumerate(names)}
    # The timetable is black on white, as in the real one. The line that is reached last is at the top.
    e = [box(0, 0, 1024, 768, paper), box(0, 0, 1024, 52, "#aeb4b4"), text(20, 37, "Timetable", 26, colour=dark), text(1004, 37, "{world.time_of_day:time}", 26, "right", dark), line([(0, 52), (1024, 52)], dark)]
    columns = (0, 170, 330, 760, 1024)
    e += [box(0, 52, 1024, 44, "#c3c8c6")]
    e += [text(a + 14, 83, t, 21, colour=dark) for a, t in zip(columns, ("Speed", "Distance", "Station", "Time"))]
    e += [line([(0, 96), (1024, 96)], dark)] + [line([(x, 52), (x, 616)], grey) for x in columns[1:-1]] + [line([(0, 96 + 85 * i), (1024, 96 + 85 * i)], grey, 1) for i in range(1, 6)]
    e += [text(150, 573, "{track.speed_limit_kmh:0}", 34, "right", dark, "track.speed_limit_kmh > 0"),
          text(312, 573, "{track.station.next.distance / 1000:0.0}", 30, "right", dark, "track.station.next.distance >= 0"), text(346, 573, "{track.station.next.name}", 30, colour=dark),
          text(312, 148, "{track.stop.distance / 1000:0.0}", 30, "right", dark, "track.stop.distance >= 0"), text(346, 148, "{track.stop.name}", 30, colour=dark)]
    e += [box(0, 604, 1024, 6, "#2a5bd0"), box(0, 616, 1024, 74, "#aeb4b4"), line([(0, 616), (1024, 616)], dark), text(20, 664, "{train.length:0} m   {train.mass / 1000:0} t   {train.max_speed_kmh:0} km/h", 26, colour=dark)]
    e += [line([(0, 690), (1024, 690)], dark)] + [text(46 + 106 * i, 734, title, 19, "centre", dark) for i, (_, title) in enumerate(names)]
    foot = [line([(0, 56), (1024, 56)]), line([(0, 690), (1024, 690)]), text(24, 40, "{world.time_of_day:time}", 24)] + [text(46 + 106 * i, 734, title, 19, "centre") for i, (_, title) in enumerate(names)]
    head = lambda s: text(512, 40, s, 28, "centre")
    green = "#39b86a"
    train = foot + [head("Train")]
    train += column(90, 140, 330, "Traction", "kN", "train.traction_force", 300000, BLUE, "{train.traction_force / 1000:0}", 6)
    train += column(250, 140, 330, "Electric brake", "kN", "train.dynamic_brake_force", 300000, ORANGE, "{train.dynamic_brake_force / 1000:0}", 6)
    train += [line([(345, 80), (345, 670)])]
    train += column(440, 140, 330, "Brake pipe", "bar", "loco.brake.pipe_pressure", 6, green, "{loco.brake.pipe_pressure:0.0}", 6)
    train += column(600, 140, 330, "Brake cylinder", "bar", "loco.brake.cylinder_pressure", 6, green, "{loco.brake.cylinder_pressure:0.0}", 6)
    train += [line([(695, 80), (695, 670)])]
    for i, (a, b) in enumerate((("Length", "{train.length:0} m"), ("Mass", "{train.mass / 1000:0} t"), ("Highest speed", "{train.max_speed_kmh:0} km/h"))):
        train += [text(720, 130 + 90 * i, a, 20, colour=FAINT), text(720, 164 + 90 * i, b, 28)]
    train += [text(720, 400, "Automatic drive", 20, colour=FAINT), text(720, 434, "{cab.afb.speed_kmh:0} km/h", 28, when="cab.afb.speed_kmh > 0"), text(720, 434, "off", 28, when="cab.afb.speed_kmh == 0")]
    train += [text(720, 490, "Parking brake", 20, colour=FAINT), text(720, 524, "applied", 28, colour="#ff6a6a", when="cab.parking_brake"), text(720, 524, "released", 28, when="not cab.parking_brake")]
    trip = foot + [head("Trip")]
    for i, (a, b, when) in enumerate((("Next station", "{track.station.next.name}", None), ("Distance", "{track.station.next.distance / 1000:0.0} km", "track.station.next.distance >= 0"), ("Destination", "{track.stop.name}", None),
                                      ("Distance to stop", "{track.stop.distance / 1000:0.0} km", "track.stop.distance >= 0"), ("Gradient", "{track.gradient_permille:0.0} ‰", None))):
        trip += [text(60, 140 + 66 * i, a, 24, colour=FAINT), text(400, 140 + 66 * i, b, 30, when=when)]
    return {"part": "screen_main", "id": "main", "size": [1024, 768], "background": BACK,
            "pages": {page: {"keys": go, "elements": q} for (page, _), q in zip(names, (e, train, trip))}}


def radio():
    pale, blue = "#20262a", "#a9b3ae"
    e = [text(16, 40, "{world.time_of_day:time}", 30, colour=pale), text(400, 40, "Train radio", 30, "centre", pale), line([(0, 56), (800, 56)], pale)]
    e += [line([(x, 330), (x, 400)], pale) for x in (160, 320, 480, 640)] + [line([(0, 330), (800, 330)], pale), line([(560, 56), (560, 330)], pale)] + [line([(560, 56 + 55 * i), (800, 56 + 55 * i)], pale, 1) for i in range(1, 5)]
    return {"part": "screen_radio", "id": "radio", "size": [800, 400], "background": blue, "pages": {"radio": {"elements": e}}}


def turn(axis, *points):
    return {"axis": axis, "points": [list(p) for p in points]}


def needle(part, value, low, top, start=-130):
    return {"part": part, "value": value, "turn": turn("y", (low, start), (top, -start))}


def gauges():
    """The needles. There is no battery in the simulation: that one rests at zero."""
    lie = lambda part, at: {"part": part, "value": "0", "turn": turn("y", (0, at), (1, at))}
    return [needle("needle_speed", "loco.speed_kmh", 0, 250), needle("needle_target", "cab.afb.speed_kmh", 0, 250),
            needle("needle_force", "(train.traction_force - train.dynamic_brake_force) / 1000", -300, 300),
            needle("needle_pipe", "loco.brake.pipe_pressure", 0, 12), needle("needle_reservoir", "train.main_reservoir_pressure", 0, 12),
            needle("needle_cylinder", "loco.brake.cylinder_pressure", 0, 10), needle("needle_direct", "cab.direct_brake * 3.8", 0, 10), lie("needle_battery", -60),
            {"part": "hand_hour", "value": "world.time_of_day / 3600 % 12", "turn": turn("y", (0, 0), (12, 360))},
            {"part": "hand_minute", "value": "world.time_of_day / 60 % 60", "turn": turn("y", (0, 0), (60, 360))},
            {"part": "hand_second", "value": "floor(world.time_of_day % 60)", "turn": turn("y", (0, 0), (60, 360))}]


def controls():
    own = []

    def press(part, name, actions=(), depth=0.0035):
        return {"part": part, "kind": "button", "name": name, "press": list(actions), "slide": turn("z", (0, 0), (1, -depth))}

    def switch(part, name, variable, positions, motion, start=0):
        """For a system that does not exist: only the switch moves."""
        own.append({"name": variable, "min": min(positions), "max": max(positions), "start": start, "whole": True})
        return {"part": part, "kind": "switch", "name": name + LATER, "variable": f"cab.own.{variable}", "positions": positions, "turn": motion}

    def flick(part, name, angle=18):
        """A small lever that springs back."""
        return {"part": part, "kind": "button", "name": name, "turn": turn("x", (0, 0), (1, angle))}

    to = lambda variable, value="1": {"set": variable, "to": value}
    bar = turn("x", (0, -14), (1, 14))
    knob = turn("z", (0, 45), (1, -45))
    c = [
        {"part": "lever_power", "kind": "lever", "name": "Traction", "variable": "cab.combined_lever", "positions": [0], "turn": turn("x", (0, -30), (1, 34))},
        {"part": "lever_electric", "kind": "lever", "name": "Electric brake", "variable": "cab.combined_lever", "positions": [0], "turn": turn("x", (-1, -34), (0, 34))},
        {"part": "lever_brake", "kind": "lever", "name": "Train brake", "variable": "cab.brake_lever", "positions": [0, -1, 1, 2], "turn": turn("x", (-1, 38), (0, 26), (1, -26), (2, -40))},
        {"part": "lever_direct", "kind": "lever", "name": "Direct brake", "variable": "cab.direct_brake", "positions": [0], "turn": turn("x", (0, 0), (1, -28))},
        {"part": "lever_reverser", "kind": "lever", "name": "Direction", "variable": "cab.reverser", "positions": [0, 1, -1], "turn": turn("x", (-1, -26), (0, 0), (1, 26))},
        {"part": "knob_afb", "kind": "lever", "name": "Speed of the automatic drive (km/h)", "variable": "cab.afb.speed_kmh", "positions": [0], "turn": turn("z", (0, 130), (230, -130))},
        {**flick("switch_sand", "Sand"), "press": [to("cab.sander")], "release": [to("cab.sander", "0")]},
        {"part": "switch_parking", "kind": "switch", "name": "Parking brake", "variable": "cab.parking_brake", "positions": [0, 1], "turn": turn("x", (0, 0), (1, -16))},
        # First the key goes in, then it is turned, then a direction can be chosen. It waits below the desk until it is needed.
        press("lock_key", "Key: insert", [to("cab.key", "cab.key == 0 ? 1 : cab.key")], 0),
        {"part": "switch_key", "kind": "switch", "name": "Key: turn, or take out in neutral", "variable": "cab.key", "positions": [0, 1, 2], "slide": turn("z", (0, -0.08), (1, 0), (2, 0)), "turn": turn("z", (0, 0), (1, 0), (2, -90))},
        # From here on most of them do nothing yet.
        {**flick("switch_horn", "Horn", 12), "press": [to("cab.horn.low")], "release": [to("cab.horn.low", "0")]}, {**flick("switch_pillar_horn", "Horn"), "press": [to("cab.horn.low")], "release": [to("cab.horn.low", "0")]},
        flick("switch_pzb_order", "Train protection: order" + LATER), flick("switch_pzb_free", "Train protection: free" + LATER), flick("switch_pzb_watchful", "Train protection: acknowledge" + LATER),
        {**flick("switch_doors_left", "Release the doors on the left"), "press": [to("cab.doors.release_left")]}, {**flick("switch_doors_right", "Release the doors on the right"), "press": [to("cab.doors.release_right")]},
        {**flick("switch_doors_close", "Close the doors"), "press": [to("cab.doors.close")], "release": [to("cab.doors.close", "0")]},
        flick("switch_pantograph", "Pantograph of the locomotive" + LATER), {**flick("switch_main", "Main switch of the locomotive: off or on"), "press": [to("cab.main_switch", "cab.main_switch ? 0 : 1")]}, flick("switch_bridge", "Bridge the emergency brake" + LATER),
        switch("switch_heating", "Power for the coaches", "train_power", [0, 1], bar),
        switch("switch_lamps", "Headlamps", "headlamps", [0, 1], bar), switch("switch_beam", "High beam", "high_beam", [0, 1], bar), switch("switch_tail", "Tail lamps", "tail_lamps", [0, 1], bar),
        {"part": "switch_wipers", "kind": "switch", "name": "Wipers", "variable": "cab.wiper", "positions": [0, 2], "turn": turn("x", (0, -14), (2, 14))}, switch("switch_instruments", "Light of the instruments", "instrument_light", [0, 1], bar), switch("switch_light", "Light in the cab", "cab_light", [0, 1], bar),
        switch("switch_pillar_light", "Reading light", "reading_light", [0, 1], knob), switch("switch_pillar_heat", "Heating of the windscreen", "screen_heating", [0, 1], knob),
        press("button_pillar_test", "Test the lamps" + LATER), press("button_buzzer", "Call the crew" + LATER),
        {"part": "pedal_sifa", "kind": "button", "name": "Vigilance device" + LATER, "turn": turn("x", (0, 0), (1, 6))},
    ]
    for i, (name, variable) in enumerate((("Heating of the cab", "cab_heating"), ("Fan", "fan"), ("Air conditioning", "air_conditioning"), ("Heating at the feet", "foot_heating"), ("Heating of the seat", "seat_heating"), ("Light at the feet", "foot_light"), ("Light of the timetable", "table_light"))):
        c.append(switch(f"switch_cabinet_{i + 1}", name, variable, [0, 1], knob))
    for part, name, variable in (("switch_lzb", "Cut out the continuous train control (LZB)", "lzb_in_use"), ("switch_pzb", "Cut out the train protection (PZB)", "pzb_in_use"), ("switch_sifa", "Cut out the vigilance device (Sifa)", "sifa_in_use"), ("switch_battery", "Battery", "battery")):
        c.append(switch(part, name, variable, [0, 1], turn("z", (0, -90), (1, 0)), 1))
    return own, c


def cab():
    own, c = controls()
    screens = [main_display(), radio()]
    lamps = [{"part": part, "on": on, "colour": colour} for part, on, colour in (
        ("lamp_no_traction", "loco.traction_lock > 0", "#ffb020"), ("lamp_slip", "loco.wheel_slip", "#ffb020"), ("lamp_parking", "cab.parking_brake", "#ff3020"),
        ("lamp_brake", "loco.brake.cylinder_pressure > 0.3", "#ffb020"), ("lamp_sand", "cab.sander", "#eef4ff"))]
    unknown = set(GERMAN) - used
    if unknown:
        print("Not on any screen:", sorted(unknown))
    return {"format": 1, "variables": own, "controls": c, "gauges": gauges(), "lamps": lamps, "screens": screens, "languages": {"de": {k: v for k, v in GERMAN.items() if k in used}}}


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
