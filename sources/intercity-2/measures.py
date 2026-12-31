"""Measures of the Intercity 2 coaches in metres. Front towards -Y, Z = 0 is the top of the rails, +X is the left side.

All places along the coach are from the middle between the two pivots. The driving trailer is longer at its front, so that the middle of
the whole vehicle, the origin of its model, lies elsewhere: see SHIFT.

[1] https://www.deutsche-reisezugwagen.de/wagendaten/682-dbpza/ and .../687-brye-dapza/, and for the driving trailer the table in
    https://de.wikipedia.org/wiki/Bombardier_Twindexx_Vario (read 2026-12-31): length over buffers 26.800 and 27.270, body 26.400,
    width 2.784, height 4.632, pivots 20.000, wheelbase 2.500.
[2] Side and end views in the rescue sheets "Mittelwagen Hocheinstieg Do2010" and "Steuerwagen Do2010" (03/2018) on deutschebahn.com,
    measured. The cross-section is that of the low-entry coaches in sources/double-deck: the end views agree.
[3] Measured in photos: the sides in two photos square to them, with the pivots for the scale, and the driving trailer in two photos
    whose cameras were calculated from known places. Good to about 4 cm.
Everything without a number is an estimate.
"""
PIVOTS, WHEELBASE = 20.0, 2.5  # [1]
WHEEL = 0.46  # [2] radius
SIDE = 1.392  # [1] half the width
TOP = 4.632  # [1]
END = 13.2  # [1] end of the body
BUFFER = 13.4  # [1] faces of the buffers
FRONT_BUFFER = 13.87  # [1] those of the driving trailer
NOSE = 13.56  # [2] the front of its body
SHIFT = (FRONT_BUFFER - BUFFER) / 2  # how far the model of the driving trailer is moved to the rear

SOLE, SILL, BELLY = 0.98, 0.52, 0.256  # [2] lower edge of the wall above the bogies and between them, and of the tub
SLOPE = 8.74, 7.97  # [3] where the lower edge goes down on the driving trailer
HIGH_SLOPE = 8.66, 8.20  # [3] the same on the other coaches
TUB = 7.71  # [2]
BEND = 3.36  # [2] above it the wall leans inwards
EDGE = 4.22  # measured along the wall: the joint between wall and roof

# Windows: along the coach, and how high. [2], checked with [3]
PITCH = 1.40
WIDE, SMALL = 1.246, 0.80
UPPER = 3.18, 4.04
LOWER = 1.13, 2.08
MIDDLE = 2.10, 3.00

# Doors: from, to, from, to; the windows of the two leaves from the joint between them, and how high
LOW_DOOR = (5.91, 7.44, 0.55, 2.89), (0.125, 0.485, 1.13, 2.52)  # [2], [3] the driving trailer: between the bogies
HIGH_DOOR = (8.945, 11.055, 0.83, 3.06), (0.205, 0.590, 1.42, 2.80)  # [2], [3] the other coaches: above the bogies
DISPLAY = -0.63, 0.63, 2.52, 2.83  # [2]
# The lit part of the displays, checked in photos: on the side 144 x 24 lights, counted in one ("Intercity2-10" on Wikimedia Commons), 8 mm apart.
SIGN_SIDE = 1.150, 0.1917
# At the front 144 x 28 lights, estimated: half the width, and the height from and to
SIGN_FRONT = 0.680, 3.437, 3.658
LOUVRE = 11.83, 12.68, 1.16, 2.00  # [2] the grille below the last window of the coaches
TRAILER_LOUVRE = 11.13, 11.96, 1.20, 2.02  # [2]
FRONT_LOUVRE = -9.62, -8.84, 1.57, 2.08  # [3]
COOLER = 9.25, 11.01  # [2] the air conditioning on the roof

# Inside, [2]
FLOOR_LOW, FLOOR_MIDDLE, FLOOR_UP = 0.62, 1.34, 2.55
CEILING_LOW, CEILING_MIDDLE, CEILING_UP = 2.46, 3.50, 4.46
DECK = 7.67  # the upper deck ends here

# ---- The driver's cab. The shape of the desk was measured in photos of the older driving trailer, see cab.py. The wall behind, the hood
# over the panels and the blind are seen through the windscreen in a photo from the front whose camera was calculated [3]; floor and ceiling
# are in the drawing [2], the floor with a step up for the driver (an estimate).
FLOOR, BACK, CEILING = 1.47, -10.53, 3.47
DESK, HIGH, LEAN = 2.33, 0.186, 0.121  # the hood is 2.56 high [3]; the panels with the displays are 0.222 m long and lean by 33 degrees
DRIVER, AHEAD = -0.10, 12.56  # the middle of the main display: to the right of the middle of the coach, and forwards
SHELF = 2.205  # below the lower edges of the windscreen and of the side windows
EYE = 0.04, -11.84, 2.80  # of the driver
