"""Measures of the class 218 in metres. Front (cab 1) towards -Y, Z = 0 is the top of the rails.

[1] https://de.wikipedia.org/wiki/DB-Baureihe_218 (read 2027-01-01): length 16.400, pivots 8.600, wheelbase 2.800.
[2] http://www.eisenbahnmedia.de/html/baureihe218/diemaschine23.htm (read 2027-01-01): width 3.136, height 4.275, and
    https://www.gkb.at/images/plakate_pdf/diesellok-218hoch.pdf: wheels 1.000.
[3] Measured in "Meiningen Bahnhof DB-Baureihe 218 side 2026-06-26 HBP.jpg" on Wikimedia Commons, taken square to the side. The four axles
    gave the scale and its perspective. Good to about 3 cm.
[4] Measured in "Diesellok 218201-2 frontal.JPG" on Wikimedia Commons, taken from the front. Good to about 4 cm.
Everything without a number is an estimate.
"""
import numpy as np

LENGTH = 16.4  # [1]
PIVOTS = 8.6  # [1]
WHEELBASE = 2.8  # [1]
WHEEL = 0.5  # [2] radius
SIDE = 1.568  # [2] half of the width
EAVES = 3.57  # [3] where the roof begins
SIDE_TOP = 1.450  # [4] half of the width there
BELT = 2.905  # [3] below it the walls are upright, above it they lean inwards
CREASE = 2.66  # [3] the same at the front; the line rises along the cab from here to the belt
SOLE = 1.595  # [3] the joint above the frame
BOTTOM = 1.165  # [3] lower edge of the frame
LOW = 0.890  # [3] and at the ends
DROP = (-7.02, -6.25)  # [3] between these the lower edge comes down
CAB = 6.03  # [3] up to here the sides of the cabs get narrower towards the front
NOSE = -7.700  # [3] the middle of the front at the crease
NOSE_TOP = -7.090  # [3] and at the eaves
NOSE_LOW = -7.655  # [3] and at the lower edge
WIDE, WIDE_TOP = 1.430, 1.195  # [4] half of the width of the front at the crease and at the eaves
BOW = 0.085  # so far is the middle of the front before its corners
CROWN = 0.575  # height of the roof above the eaves; with the louvres 4.20, [2] gives 4.275 over everything but the exhausts

DOOR = (-5.985, 1.735, -5.470, 3.335)  # [3] on the left side of a cab: y, z, y, z
DOOR_FAR = (-4.753, 1.735, -4.231, 3.335)  # [3] on its right side it is further back, since the driver sits there
RAILS = (-6.138, -5.328), (-4.881, -4.079)  # [3]
BAND = (-6.150, 5.275, 2.915, 3.545)  # [3] the long field with the windows on the left side: y, y, z, z

BUFFER_Z = 1.05
EYE = -0.62, -5.90, 3.13  # of the driver, 1.28 m above the floor

# ---- The cab. No drawing of it was found. The desk follows "Führerstand BR218.jpg" on Wikimedia Commons; the sizes are estimates, held
# together by the window, whose lower edge is level with the top of the shelf.
FLOOR, BACK = 1.850, -5.170  # the floor, and the wall behind the driver
IN = 0.050  # the lining inside the skin
DESK, SHELF = 2.560, 2.820
