"""Measures of the class 111 in metres. Front (cab 1) towards -Y, Z = 0 is the top of the rails.

[1] https://de.wikipedia.org/wiki/DB-Baureihe_111 (read 2027-01-01): length 16.750, pivots 7.900, wheelbase 3.400, width 3.130, height 4.489
    with lowered pantographs, wheels 1.250.
[2] Side and top view in the rescue sheet "DB 111" (11/2008) on deutschebahn.com, measured. Good to about 5 cm.
[3] Measured in "111 016 Einfahrt KM (seite).jpg" on Wikimedia Commons, taken nearly square to the side; the two axles of a bogie gave the
    scale. Good to about 4 cm.
[4] Measured in "DB111 Front.JPG" on Wikimedia Commons, taken from the front; the headlamps gave the scale, their height is from [3]. Good
    to about 4 cm.
Everything without a number is an estimate.
"""
import numpy as np

LENGTH = 16.75  # [1]
PIVOTS = 7.9  # [1]
WHEELBASE = 3.4  # [1]
WHEEL = 0.625  # [1] radius
SIDE = 1.565  # [1] half of the width
EAVES = 3.62  # [3] where the front and the side end and the roof begins
BELT = 2.75  # [3] below it the walls are upright, above it they lean inwards
BEND = 3.25  # [3] from here on they bend towards the roof
CREASE = 2.72  # [3] the same at the front, just below the windscreens
SOLE = 1.750  # [3] the joint above the lower part, which stands out a little at the cabs
GREY_TOP = 1.455  # [3] the red ends here
BOTTOM = 1.115  # [2], [3] lower edge of the frame
LOW = 0.830  # [2], [3] and at the ends
DROP = (-6.920, -6.150)  # [3] between these the lower edge comes down
CAB = 6.05  # [2] up to here the sides of the cabs get narrower towards the front
NOSE = -7.720  # [2] the ridge in the middle of the front, upright part
BOW = 0.120  # [2] so far is the ridge before the corners: the front is pointed
LIP = 0.030  # [4] the lower part is wider by this at the cabs
ROOF = 3.880  # [2], [3] the middle of the roof

DOOR = (-5.980, 1.795, -5.300, 3.520)  # [3] y, z, y, z; the same on both sides and at both ends
RAILS = (-6.030, -5.220)  # [3]
GUTTER = (-6.760, -5.040, 3.575)  # [3] above the door and the window of the cab

BUFFER_Z = 1.05
EYE = -0.62, -6.20, 3.05  # of the driver

# The cab: estimates after the photo "Führerstand Baureihe 111.jpg" on Wikimedia Commons, held together by the windows and the doors
FLOOR, BACK = 1.800, -5.170  # the floor, and the wall behind the driver
IN = 0.050  # the lining inside the skin
DESK, TOP = 2.530, 2.825  # the desk, and the upper edge of the panels behind it
