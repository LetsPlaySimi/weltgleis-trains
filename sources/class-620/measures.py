"""Measures of the class 620 in meters. The front is towards -Y, Z = 0 is the top of the rails, and +X is the left side.

The train has three vehicles: driving car A, middle car C (class 621) and driving car B. Each place along a car starts at the middle between
its two pivots. A driving car is longer at its front. Thus the middle of that vehicle, the origin of its model, is at a different place: see SHIFT.

[1] https://de.wikipedia.org/wiki/Alstom_Coradia_LINT (read 2026-12-31): length of the train 80.92, of the train with two cars 54.27,
    height 4.31, width 2.75, floor 0.80 and 1.18, wheelbase 1.90.
[2] Side view in the rescue sheet "620/622" (05/2013) on deutschebahn.com, measured.
[3] Measured in three photos. Their cameras were calculated from known places. The error is approximately 3 cm.
    https://commons.wikimedia.org/wiki/File:620_502_-_LINT_81.jpg (left side of car B),
    https://commons.wikimedia.org/wiki/File:DBAG_620_010-8_1.JPG (right side of the train),
    https://commons.wikimedia.org/wiki/File:620_512_Köln-Süd_2016-03-30.JPG (front).
A value without a number is an estimate.
"""
PIVOTS, WHEELBASE = 18.46, 1.90  # [2], [1]
WHEEL = 0.385  # [2] radius
SIDE = 1.375  # [1] half of the width
TOP = 3.89  # [3] the roof without the equipment
JOINT = 13.325  # [1] half of the length of the middle car: the middle of the bellows
END = 12.85  # [2] the end of the body
COUPLER = 13.81  # [1], [2] the face of the front coupler
SHIFT = (COUPLER - JOINT) / 2  # the model of a driving car is moved to the rear by this value

BEND = 3.10  # above it, the wall leans to the inside
BAND, SOLE, SILL = 1.19, 0.935, 0.62  # [3] red to white, white to gray, and the lower edge between the bogies
SEAM = -10.06  # [3] the joint between the front hood and the wall

# Windows: along the car, and the height. [2], [3]
LOW, HIGH = (1.525, 3.07), (1.75, 3.07)
WINDOWS = ((0.20, 1.87, LOW), (4.73, 6.00, HIGH), (6.35, 8.02, HIGH), (8.40, 10.06, HIGH), (10.45, 12.12, HIGH))
DOOR = 2.285, 3.86, 0.767, 3.05  # [2], [3]
SIGN_PLACE = 1.05  # the middle of the display behind the window
SIGN_SIDE = 1.30, 0.24, 2.76  # width, height, and the height of its middle
SIGN_FRONT = 1.20, 0.19, 2.015  # [3]

# The bogies are between these places. y and z of the lower edge of the wall [3]
GAP = [(7.68, 0.62), (7.87, 0.93), (10.60, 0.93), (10.72, 0.50), (12.82, 0.50)]

# Inside: floor [1], ceiling
FLOOR_LOW, FLOOR_HIGH, CEILING = 0.80, 1.18, 3.32
RAMP = 4.30  # the steps to the high floor

# The cab. Sources and errors: see cab.py
DESK, AHEAD = 2.33, -12.05  # height of the desk, and the place along the car of the front corners of its side panels
FLOOR, CEIL, BACK = 1.40, 3.38, -10.30  # estimates: floor and ceiling of the cab, and the wall behind the driver
EYE = 0.0, -11.33, 2.66  # an estimate: a seated driver
