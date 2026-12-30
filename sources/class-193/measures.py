"""Measures of the class 193 in metres. Front towards -Y, Z = 0 is the top of the rails.

[1] Siemens Mobility, data sheet "Vectron 230 km/h", 2024: length 18.980, width across handrails 3.012, height with lowered
    pantograph 4.248, pivots 9.500, wheelbase 3.000, wheels 1.250 / 1.160.
[2] Side and top view in the rescue sheet "TP BEV X4E 193" (11/2013) on deutschebahn.com, measured. Its height is squeezed; the scale was
    found with the height from [1], the axles and the buffers (1.05 m).
[3] Measured in photos on Wikimedia Commons, with [1] for the scale. Good to a few centimetres.
Everything without a number is an estimate.
"""
LENGTH = 18.98  # [1]
PIVOTS = 9.5  # [1]
WHEELBASE = 3.0  # [1]
WHEEL = 0.625  # [1] radius
SIDE = 1.42  # [3] half the width of the body without handrails
RAIL_OUT = 1.506  # [1] half of 3.012

# The nose, [2]. y at the middle of the front.
CREASE = 2.33  # where the front stops leaning forward and begins to lean back
NOSE_Y = -9.11
NOSE_BOTTOM = 1.38
LEAN = 0.2
SEAM = -7.937  # the front is a part of its own
CAB_END = -5.95
SHOULDER = 3.33
MASK = 1.10  # [3] half the width of the front between the corners
ROOF_TOP = 3.90

DOOR = (-7.03, 1.59, -6.376, 3.27)  # [2] y, z, y, z
DOOR_WINDOW = (-6.95, 2.51, -6.455, 3.17)  # [3] higher than in the drawing
SOLE = 1.46  # [2] upper edge of the frame of the body
BOTTOM = 1.01  # [2]
WALL_TOP = 3.27  # [2] beside the machine room

# The cab, estimates from [3]
FLOOR, BACK, CEILING = 1.62, -6.02, 3.66
BEHIND = BACK + 0.06  # ceiling and walls go on behind the rear wall, or the sun would shine through the joint
IN = 0.045  # the lining inside the skin
EYE = -0.62, -7.47, 2.88  # of the driver
