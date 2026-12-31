"""Measures of both coaches in metres. Front towards -Y, Z = 0 is the top of the rails, +X is the left side.

[1] https://www.deutsche-reisezugwagen.de/wagendaten/294-bpmz/ (Bpmz 294.4) and .../296-bpmz-bpmbdzf/ (Bpmbdzf 296.1), read 2026-12-31: length
    26.400, body 26.100 long and 2.825 wide, 4.050 high, pivots 19.000, wheelbase 2.500.
[2] Seating plans of Deutsche Bahn, 04/2008, https://www.seat61.com/reference/trainseatplans/DB-IC-cars-seat-plan.pdf: inner width 2.645,
    pitch of the seats 0.940, at a table 1.996, seat 0.460, two seats 1.075, aisle 0.535. All places along the coach are measured in the
    drawings, with the length for the scale; good to about 4 cm.
[3] Measured in photos, good to a few centimetres.
Everything without a number is an estimate.
"""
LENGTH = 26.4  # [1]
PIVOTS = 19.0  # [1]
WHEELBASE = 2.5  # [1]
WHEEL = 0.46  # radius, https://de.wikipedia.org/wiki/Bvmz-Wagen_der_Deutschen_Bundesbahn, a sister design
HALF = 1.4125  # [1] half the width
TOP = 4.05  # [1]
END = 13.02  # [2] the end wall; the rubber around the gangway reaches the length of the coach
TAPER, NARROW = 11.78, 0.065  # [2] from here to the end the body gets narrower, by this on each side

WALL_TOP = 3.30  # up to here the wall is flat
GUTTER = 3.42  # [3] where the colour of the wall ends
SOLE = 0.98  # [3] lower edge above the bogies
SKIRT = 0.62  # [3] lower edge between the bogies
APRON = 0.68  # [3] lower edge at the doors
APRON_END = 10.98  # [3]
BAY = 7.35  # [3] the skirt between the bogies reaches to here
CUT = 12.80, 1.30  # [3] the lower corner is cut out for the buffers: beyond this y, below this z

DOOR = (11.86, 0.70, 12.72, 3.16)  # [2], [3]
DOOR_WINDOW = (12.06, 2.02, 12.50, 2.98)  # [2], [3]
WINDOW_PITCH = 1.908  # [2]
WINDOW = 1.40, 2.02, 3.00  # width [2], lower and upper edge [3]
SMALL = 0.80  # [2] width of the narrow windows
SMALL_AT = 9.235  # [2] their middle
TOILET_AT = 11.16  # [2] middle of the window of the toilet

# The inside
INSIDE = 1.3225  # [2] half of 2.645
FLOOR = 1.25
CEILING_Z, BEND_Z, RACK, LAMP = 3.42, 3.06, 2.98, 0.62
SEAT_WIDTH, SEAT_PITCH, TABLE_PITCH = 1.075, 0.940, 1.996  # [2]
