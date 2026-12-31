"""Measures of the double-deck coaches in metres. Front towards -Y, Z = 0 is the top of the rails, +X is the left side.

All places along the coach are from the middle between the two pivots. The driving trailer is longer at its front, so that the middle of
the whole vehicle, the origin of its model, lies elsewhere: see SHIFT.

[1] https://www.deutsche-reisezugwagen.de/wagendaten/780-dbpza/ and .../766-bd3ygeb-dbpbzfa/ (read 2026-12-31): length over buffers 26.800
    and 27.270, body 26.400 and 26.660, width 2.784, height 4.631, pivots 20.000, wheelbase 2.500.
[2] Side and end view in the rescue sheet "Mittelwagen Tiefeinstieg Do2010" (03/2018) on deutschebahn.com, measured. It is the coach that
    was built after this one, with the same body; its windows were checked in photos.
[3] Measured in photos, with the doors from [2] for the scale. Three photos agreed to about 5 cm.
Everything without a number is an estimate.
"""
PIVOTS, WHEELBASE = 20.0, 2.5  # [1]
WHEEL = 0.46  # [2] radius
SIDE = 1.392  # [1] half the width
TOP = 4.631  # [1]
END = 13.2  # [1] end of the body
BUFFER = 13.4  # [1] faces of the buffers
FRONT_BUFFER = 13.87  # [1] those of the driving trailer
NOSE = 13.46  # [1] the front of its body
SHIFT = (FRONT_BUFFER - BUFFER) / 2  # how far the model of the driving trailer is moved to the rear

SOLE, SILL, BELLY = 0.98, 0.52, 0.256  # [2] lower edge of the wall above the bogies and between them, and of the tub
SLOPE = 8.22, 7.90  # [2] where the lower edge goes down
TUB = 7.71  # [2]
BEND = 3.36  # [2] above it the wall leans inwards
EDGE = 4.22  # measured along the wall: the joint between wall and roof

# Windows: along the coach, and how high. [2], checked with [3]
PITCH = 1.388
WIDE, SMALL = 1.246, 0.80
UPPER = 3.18, 4.04
LOWER = 1.13, 2.08
MIDDLE = 2.10, 3.00
DOOR = 5.91, 7.44  # [2]
DOOR_Z = 0.55, 2.89
DOOR_WINDOWS = (6.16, 6.52), (6.83, 7.18)
DOOR_WINDOW_Z = 1.13, 2.52
DISPLAY = -0.63, 0.63, 2.52, 2.83  # [2]
# The lit part of the displays, from photos; the number of their points is an estimate: 144 x 24 on the side, 144 x 32 at the front
SIGN_SIDE = 1.140, 0.190
SIGN_FRONT = 0.840, 3.342, 3.673  # half the width, and the height from and to
LOUVRE = 11.33, 12.20, 1.165, 2.02  # [2] the grille below the last window
COOLER = 9.25, 11.01  # [2] the air conditioning on the roof

# Inside, [2]
FLOOR_LOW, FLOOR_MIDDLE, FLOOR_UP = 0.62, 1.34, 2.55
CEILING_LOW, CEILING_MIDDLE, CEILING_UP = 2.46, 3.50, 4.46
DECK = 7.67  # the upper deck ends here

# ---- The driver's cab. The desk was measured in photos, see cab.py; floor and wall behind are estimates.
FLOOR, BACK, CEILING = 1.45, -10.95, 3.49
DESK, HIGH, LEAN = 2.21, 0.186, 0.121  # as high as the hood has to be to hide the lower edge of the windscreen in [a] of cab.py; the panels with the displays are 0.222 m long and lean by 33 degrees
DRIVER, AHEAD = -0.10, 12.56  # the middle of the main display: to the right of the middle of the coach, and forwards
SHELF = 2.17  # below the lower edge of the side windows
EYE = 0.10, -11.84, 2.71  # of the driver, 1.26 m above the floor
