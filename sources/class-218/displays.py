"""Writes cab.json: what the handles and switches of the cab do, and what the instruments and the display show.

python3 displays.py ../../vehicles/class-218/cab.json

What the simulation does not have (lights, diesel engine, train protection, heating) has its switches, which only move. Its
instruments stay at 0 and its lamps stay dark: nothing shows a value that does not exist.
"""
import json
import sys

LATER = " (not simulated yet)"
PAPER, BLACK, PALE, GRID, BLUE = "#d8dedf", "#14191c", "#566168", "#9aa5aa", "#1f5fa8"
GERMAN = {
    "Timetable": "Fahrplan", "Next station": "Nächster Bahnhof", "Distance": "Entfernung", "Distance to stop": "Entfernung zum Halt",
    "Next stop: {track.stop.name}": "Nächster Halt: {track.stop.name}", "Gradient": "Neigung", "Mass": "Masse", "Length": "Länge",
}


def text(x, y, s, size=20, align="left", colour=BLACK, when=None):
    e = {"type": "text", "at": [x, y], "text": s, "size": size, "colour": colour}
    if align != "left":
        e["align"] = align
    if when:
        e["when"] = when
    return e


def box(x, y, w, h, colour, line=0):
    return {"type": "box", "at": [x, y], "size": [w, h], "colour": colour, **({"line": line} if line else {})}


def timetable():
    """Dark writing on a light ground, 640 x 480."""
    e = [box(0, 0, 640, 480, PAPER), box(0, 0, 640, 56, "#b9c3c6"), text(20, 38, "Timetable", 28), text(620, 38, "{world.time_of_day:time}", 28, "right"),
         text(20, 100, "{train.line} {train.destination}", 26), box(0, 120, 640, 2, GRID),
         text(20, 160, "Next station", 20, colour=PALE), text(20, 200, "{track.station.next.name}", 32),
         text(20, 246, "Distance", 20, colour=PALE), text(620, 246, "{track.station.next.distance / 1000:0.0} km", 28, "right"), box(0, 266, 640, 2, GRID),
         text(20, 310, "Next stop: {track.stop.name}", 24, colour=BLUE), text(20, 350, "Distance to stop", 20, colour=PALE), text(620, 350, "{track.stop.distance / 1000:0.0} km", 26, "right", BLUE),
         box(0, 372, 640, 2, GRID)]
    for x, s, v in ((20, "Gradient", "{track.gradient_permille:+0.0} ‰"), (230, "Mass", "{train.mass / 1000:0} t"), (440, "Length", "{train.length:0} m")):
        e += [text(x, 405, s, 18, colour=PALE), text(x, 442, v, 28)]
    return {"part": "screen_timetable", "id": "timetable", "size": [640, 480], "pages": {"main": {"elements": e}}}


def turn(axis, *points):
    return {"axis": axis, "points": [list(p) for p in points]}


def controls():
    own = []
    to = lambda variable, value="1": {"set": variable, "to": value}

    def press(part, name, actions=(), depth=0.004, **more):
        return {"part": part, "kind": "button", "name": name, "press": list(actions), "slide": turn("z", (0, 0), (1, -depth)), **more}

    def switch(part, name, motion, start=0):
        """For a system that does not exist: only the switch moves."""
        v = part.removeprefix("switch_")
        own.append({"name": v, "min": 0, "max": 1, "start": start, "whole": True})
        return {"part": part, "kind": "switch", "name": name + LATER, "variable": f"cab.own.{v}", "positions": [0, 1], "turn": motion}

    notches = 15
    c = [
        # The wheel has 15 notches over 300 degrees and is turned clockwise for more power.
        {"part": "lever_power", "kind": "lever", "name": "Power", "variable": "cab.combined_lever", "positions": [round(i / notches, 4) for i in range(notches + 1)], "turn": turn("z", (0, 0), (1, -300))},
        {"part": "lever_dynamic", "kind": "lever", "name": "Hydrodynamic brake", "variable": "cab.combined_lever", "positions": [0], "turn": turn("x", (-1, -32), (0, 12))},
        {"part": "lever_reverser", "kind": "lever", "name": "Direction", "variable": "cab.reverser", "positions": [0, 1, -1], "turn": turn("z", (-1, 40), (0, 0), (1, -40))},
        {"part": "lever_brake", "kind": "lever", "name": "Train brake", "variable": "cab.brake_lever", "positions": [0, -1, 1, 2], "turn": turn("z", (-1, -52), (0, -26), (1, 40), (2, 72))},
        {"part": "lever_direct", "kind": "lever", "name": "Brake of the locomotive", "variable": "cab.direct_brake", "positions": [0], "turn": turn("z", (0, -40), (1, 40))},
        press("button_parking", "Parking brake: apply or release", [to("cab.parking_brake", "cab.parking_brake ? 0 : 1")]),
        press("button_emergency", "Emergency brake", [to("cab.brake_lever", "2")], 0.010),
        press("button_sand", "Sand", [to("cab.sander")], release=[to("cab.sander", "0")]),
        press("lock_key", "Key: insert", [to("cab.key", "cab.key == 0 ? 1 : cab.key")], 0),
        {"part": "switch_key", "kind": "switch", "name": "Key: turn, or take out in neutral", "variable": "cab.key", "positions": [0, 1, 2], "slide": turn("z", (0, -0.09), (1, 0), (2, 0)), "turn": turn("z", (0, 0), (1, 0), (2, -90))},
        press("button_horn", "Horn", [to("cab.horn.low")], release=[to("cab.horn.low", "0")]), press("button_engine_start", "Start the engine" + LATER), press("button_engine_stop", "Stop the engine" + LATER),
        press("button_lamp_test", "Lamp test" + LATER), press("button_fault", "Acknowledge a fault" + LATER),
        press("button_pzb_watchful", "Train protection: acknowledge" + LATER), press("button_pzb_free", "Train protection: free" + LATER), press("button_pzb_order", "Train protection: order" + LATER),
        press("button_battery_on", "Battery on" + LATER), press("button_battery_off", "Battery off" + LATER),
        {"part": "pedal_sifa", "kind": "button", "name": "Vigilance device" + LATER, "turn": turn("x", (0, 0), (1, 5))},
    ]
    rock = turn("x", (0, -18), (1, 18))
    for part, name in (("lamps_front", "Lamps at the front"), ("lamps_rear", "Lamps at the rear"), ("lamp_top", "Full beam"), ("light_cab", "Light in the cab"), ("light_desk", "Light of the instruments"),
                       ("light_engine", "Light in the machine room"), ("washer", "Water for the wipers"), ("heat_cab", "Heating of the cab"), ("fan", "Fan"), ("coolers", "Fans of the cooler"),
                       ("fuel_pump", "Fuel pump"), ("heating", "Power for heating the coaches"), ("sand_rail", "Protection against wheel slip")):
        c.append(switch(f"switch_{part}", name, rock))
    for part, name, variable, on in (("wiper", "Wipers", "cab.wiper", 2), ("compressor", "Air compressor", "cab.compressor", 1)):
        c.append({"part": f"switch_{part}", "kind": "switch", "name": name, "variable": variable, "positions": [0, on], "turn": turn("x", (0, -18), (on, 18))})
    for part, name in ((10, "Fan"), (19, "Air to the feet"), (28, "Air to the windscreen"), (37, "Warm air"), (46, "Cold air")):
        c.append(switch(f"switch_heater_{part}", name, turn("z", (0, 60), (1, -60))))
    for part, name in (("pzb", "Train protection (PZB): in use or cut out"), ("sifa", "Vigilance device (Sifa): in use or cut out")):
        c.append(switch(f"switch_{part}", name, turn("z", (0, 90), (1, 0)), 1))
    return own, c


def cab():
    own, c = controls()
    # The needles stand at 0 in the model and go clockwise over 270 degrees. Their Y points into the panel, not to the driver.
    gauges = [{"part": part, "value": value, "turn": turn("y", (0, 0), (high, 270))} for part, value, high in (
        ("needle_speed", "loco.speed_kmh", 160), ("needle_force", "max(loco.traction_force, loco.dynamic_brake_force) / 1000", 200),
        ("needle_pipe", "loco.brake.pipe_pressure", 10), ("needle_cylinder", "loco.brake.cylinder_pressure", 10))]
    lamps = [{"part": "lamp_parking", "on": "cab.parking_brake", "colour": "#ff3020"}]
    return {"format": 1, "variables": own, "controls": c, "gauges": gauges, "lamps": lamps, "screens": [timetable()], "languages": {"de": GERMAN}}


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
