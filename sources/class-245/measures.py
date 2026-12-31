"""Measures of the class 245 in metres. Front (cab 1) towards -Y, Z = 0 is the top of the rails.

[1] https://de.wikipedia.org/wiki/Bombardier_Traxx#Baureihe_245 (read 2026-12-31): length 18.900, width 2.977, height 4.256, pivots 10.440,
    wheelbase 2.600, wheels 1.250 / 1.170.
[2] Side and top view in the rescue sheet "BR 245 DB AG" (12/2025) on deutschebahn.com, measured with the pivots from [1] as the scale:
    96.4 pixels for a metre in the enlarged picture. Its height agrees with [1]. Good to about 2 cm.
[3] Measured in photos on Wikimedia Commons. Good to a few centimetres.
[4] Bahnhof_Bredstedt_2023c.jpg on Wikimedia Commons, 245 206 seen from a bridge: its camera was calculated from known points, and places on
    the roof measured with it. DB-Diesellok_245_037_in_Langenargen.jpg in the same way for bogies and plough. Good to about 5 cm.
Everything without a number is an estimate.
"""
LENGTH = 18.9  # [1]
PIVOTS = 10.44  # [1]
WHEELBASE = 2.6  # [1]
WHEEL = 0.625  # [1] radius
SIDE = 1.4885  # [1] half of the width, beside the machine room
CAB_END = -6.075  # [2] joint between cab and machine room
TAPER = 0.047  # [2] the cabs get narrower towards the front: metres of half the width for a metre

NOSE_BOTTOM = 1.375  # [2]
CREASE = 1.86  # [2] below it the front is upright
# The middle of the front from below to the roof, y and z [2]
PROFILE = [(-9.030, 1.375), (-9.030, 1.77), (-9.018, 1.86), (-8.985, 1.98), (-8.930, 2.20), (-8.880, 2.36), (-8.812, 2.517), (-8.734, 2.683), (-8.657, 2.849), (-8.579, 3.015),
           (-8.480, 3.180), (-8.382, 3.346), (-8.285, 3.500), (-8.200, 3.600), (-8.100, 3.680), (-7.960, 3.735), (-7.70, 3.752), (-6.075, 3.824)]
# The line between the slope and the side, y and z [2]
EDGE = [(-8.530, 1.375), (-8.524, 1.77), (-8.511, 1.853), (-8.470, 1.95), (-8.392, 2.185), (-8.299, 2.434), (-8.185, 2.683), (-8.091, 2.849), (-7.998, 3.015), (-7.894, 3.180),
        (-7.846, 3.250), (-7.80, 3.285), (-7.745, 3.300), (-6.075, 3.300)]
MASK_LOW, MASK_HIGH = 1.185, 1.110  # half of the width of the front below [3] and of the roof of the cab [2]
CANT = 3.30  # [2] lower edge of the roof

DOOR = (-7.093, 1.562, -6.395, 3.262)  # [2] y, z, y, z
RAILS = (-7.183, -6.293)  # [2] the handrails beside the door, in upright hollows
SOLE = 1.385  # [2] upper edge of the frame below the cab
SOLE_MID = 1.554  # [2] and below the machine room
BOTTOM = 0.963  # [2]
SKIRT = (-8.828, 0.813, -7.865)  # [2] front, lower edge and rear of the deep part of the frame

ROOF_BREAK = (1.152, 3.73)  # [2] x, z where the roof of the machine room bends
ROOF_TOP = (0.46, 4.18)  # [2] [3]
JOINTS = (-2.72, 2.03)  # [2] [4] between the three parts of the roof, each right beside a fan

SUNK = 0.10  # [4] so far is the roof of the cab at its rear below the edges beside it, less and less towards the front
SUNK_FROM = -7.60

BUFFER_Z = 1.05
EYE = -0.57, -7.47, 2.83  # of the driver, 1.25 m above the floor

# ---- The cab. No drawing of it was found: its desk was measured in photos of the class 186, see cab.py; the rest are estimates.
FLOOR, BACK, CEILING = 1.575, -6.140, 3.560  # the floor is at the height of the door's sill
BEHIND = BACK + 0.045  # the lining goes on behind the rear wall, or the sun would shine through the joint
IN = 0.060  # the lining inside the skin
DESK, TOP = 2.395, 2.638  # height of the desk and of the panels behind it, whose upper edge is level with the windscreen's lower one
DRIVER, DISPLAY = 0.570, 8.280  # the middle of the main display: to the right of the middle of the vehicle, and forwards
