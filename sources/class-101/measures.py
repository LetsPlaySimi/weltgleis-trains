"""Measures of the class 101 in metres. Front towards -Y, which is the end with cab 1. Z = 0 is the top of the rails.

[1] https://de.wikipedia.org/wiki/DB-Baureihe_101: length 19.100, wheelbase 2.650, wheels 1.250 / 1.170.
[2] http://bahnarchiv.de/lokdaten/elektrolokomotiven/101/index.php: pivots 10.950, body 2.950 wide, length 18.950.
[3] Side and top view in the rescue sheet "DB 101" (11/2008) on deutschebahn.com, measured. With 18.950 for its length the wheelbase and the
    pivots come out right, so it shows the shorter buffers of [2]; heights are to the same scale (buffers at 1.05).
[4] Measured in photos on Wikimedia Commons, with the others for the scale. Good to a few centimetres.
[5] Measured in "101 009 Intercity.jpg" on Wikimedia Commons, taken square to the side from far away. Where it differs from the drawing [3], such as
    the air inlets, the photo counts.
Everything without a number is an estimate.
"""
LENGTH = 19.10  # [1]
PIVOTS = 10.95  # [2]
WHEELBASE = 2.65  # [1]
WHEEL = 0.625  # [1] radius
SIDE = 1.475  # [2] half the width of the body

FACET = 1.12  # [3] half the width of the flat front
CAB_END = -5.92  # [3] where the roof of the machine room begins
NOSE_BOTTOM = 1.335  # [3] joint between the front and the apron
APRON = 0.64  # [3] lower edge of the apron
APRON_END = -8.27  # [5] joint between the apron and the frame
WALL_TOP = 3.345  # [3] edge between the side and the slope of the roof
ROOF = 3.95  # [3]
HUMP = 4.15  # [3] the highest place of the roof of the cab, and the upper edge of the covers beside the equipment
SOLE = 1.46  # [3] upper edge of the grey frame
SKIRT_TOP, SKIRT = 1.085, 0.69  # [3], [5]

# The middle of the front from below to the roof, [3]: y, z
FRONT = [(-9.050, 1.335), (-9.000, 1.60), (-8.930, 1.87), (-8.830, 2.20), (-8.665, 2.60), (-8.400, 3.03), (-8.130, 3.46), (-7.945, 3.71), (-7.750, 3.86), (-7.560, 3.93), (-7.350, 3.955)]
# The edge between the side and the slanted cheek, [3]
EDGE = [(-8.490, 1.335), (-8.440, 1.55), (-8.370, 1.80), (-8.240, 2.15), (-8.140, 2.40), (-7.940, 2.75), (-7.740, 3.05), (-7.545, 3.285), (-7.42, WALL_TOP)]
# The same two lines on the apron
APRON_FRONT = [(-9.050, 1.335), (-9.085, 1.24), (-9.065, 1.10), (-9.020, 0.95), (-8.860, 0.64)]
APRON_EDGE = [(-8.490, 1.335), (-8.520, 1.22), (-8.490, 1.08), (-8.440, 0.95), (-8.300, 0.64)]

DOOR = (-7.010, 1.60, -6.345, 3.275)  # [5] y, z, y, z
RAILS = (-7.070, -6.285)  # [5]

# ---- The cab. [6] A still picture of "Cab Ride Hamburg Hbf to Hamburg Altona BR 101 NJ 470.webm" on Wikimedia Commons, taken from the seat of
# the driver. Its camera was calculated back from the edges of the windscreens, and the two screens of 10.4 inches in it gave the scale; the
# round instruments then came out as 145 mm, and the usual size is 144. In the plan u is to the right of the driver (-x), v forwards (-y).
FLOOR = 1.62  # the sill of the door [5]
BACK = -6.06  # the wall to the machine room
CEILING = 3.64
IN = 0.045  # thickness of the wall
DESK = 2.49  # [6] height of the desk
EYE = (-0.62, -7.36, 2.93)
# The foot of the panels behind the desk from left to right, [6]
L0, L1, R1, R0 = (-0.200, 7.800), (0.400, 8.250), (0.835, 8.260), (1.335, 7.999)
RISE, LEAN = 0.254, 0.159  # [6] how high the panels are, and how far they lean away
SILL = 2.590  # [6] the ledge below the windscreens
# The front edge of the desk from left to right, [6]
FRONT_EDGE = [(-1.300, 7.625), (-0.900, 7.610), (-0.400, 7.590), (-0.100, 7.585), (0.060, 7.600), (0.200, 7.665), (0.330, 7.765), (0.420, 7.800), (0.600, 7.815), (0.790, 7.812), (0.880, 7.785), (0.975, 7.700), (1.070, 7.640), (1.200, 7.610), (1.340, 7.600)]
