"""Measures of both coaches in metres. Front towards -Y, Z = 0 is the top of the rails, +X is the left side.

[1] https://www.deutsche-reisezugwagen.de/wagendaten/294-bpmz/ (Bpmz 294.4) and .../296-bpmz-bpmbdzf/ (Bpmbdzf 296.1), read 2026-12-31: length
    26.400, body 26.100 long and 2.825 wide, 4.050 high, pivots 19.000, wheelbase 2.500.
[2] Seating plans of Deutsche Bahn, 04/2008, https://www.seat61.com/reference/trainseatplans/DB-IC-cars-seat-plan.pdf: inner width 2.645,
    pitch of the seats 0.940, at a table 1.996, seat 0.460, two seats 1.075, aisle 0.535. All places along the coach are measured in the
    drawings, with the length for the scale; good to about 4 cm.
[3] Measured in photos on Wikimedia Commons, good to a few centimetres. The driving trailer: "IC Steuerwagen Bremen Hbf seite" (square to the
    side, the wheelbase gives the scale), "L01 331 ... Führerstand" (from the front, the buffers give it) and "L01 330" (its row of windows).
[5] Photo of the Bpmz 294.5 60 80 20-91 596-2 in Hamburg-Altona, 26.05.2015, on the page of [1]: the only one with a lit sign on the side.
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

WALL_TOP = 3.12  # [3] up to here the wall is flat
GUTTER = 3.33  # [3] where the colour of the wall ends
SOLE = 0.90  # [3] lower edge above the bogies, and where the grey begins below the doors and between the bogies
SKIRT = 0.50  # [3] lower edge between the bogies
APRON = 0.64  # [3] lower edge at the doors
APRON_END = 10.98  # [3]
BAY = 7.35  # [3] the skirt between the bogies reaches to here
CUT = 12.80, 1.25  # [3] the lower corner is cut out for the buffers: beyond this y, below this z

SIGN = 0.366, 0.204  # [5] the field with the lights in the sign for the destination, good to about 2 cm
DOOR = (11.86, 0.65, 12.72, 3.09)  # [2], [3]
DOOR_WINDOW = (12.06, 1.97, 12.50, 2.88)  # [2], [3]
WINDOW_PITCH = 1.908  # [2]
WINDOW = 1.42, 1.94, 2.98  # width [2], lower and upper edge [3], with the frame
SMALL = 0.84  # [2], [3] width of the narrow windows
SMALL_AT = 9.235  # [2] their middle
TOILET_AT = 11.16  # [2] middle of the window of the toilet

# The driving trailer
SEAM = -9.19  # [3] the nose is a part of its own
SIDE_DOOR = (-7.02, 0.62, -5.91, 3.09)  # [3]
SIDE_DOOR_WINDOW = (-6.79, 1.97, -6.18, 2.88)  # [3]
TRAILER_SMALL = -7.755, -5.135  # [3] middle of the narrow windows before and behind the door
TRAILER_FIRST = -3.53  # [3] middle of the first wide window
CAB_WINDOW = [(-11.39, 2.41), (-10.67, 2.42), (-10.27, 3.02), (-10.99, 3.04)]  # [3]
CAB_WALL = -9.42  # [2] behind the driver

# The inside
INSIDE = 1.3225  # [2] half of 2.645
FLOOR = 1.25
CEILING_Z, BEND_Z, RACK, LAMP = 3.42, 3.04, 2.96, 0.50
SEAT_WIDTH, SEAT_PITCH, TABLE_PITCH = 1.075, 0.940, 1.996  # [2]

# The cab. [4] Two photos through the glass door, https://www.bahnbilder.de/bild/Deutschland~Wagen~IC-Zuge+und+IC-Wagen/1453652/ and .../1453650/;
# the place of the camera was calculated from the windscreen, so what stands on the desk is right to about 5 cm.
CAB_STEP = 0.20  # [4] the floor of the cab is higher
CAB_FLOOR = FLOOR + CAB_STEP
DESK, PANEL_TOP = 2.20, 2.45  # [4]
CAB_IN = HALF - 0.06  # x of the lining
CAB_DOOR = 0.68, 3.46  # [4] half the width, and the upper edge
CAB_CEILING, HEADER = 3.56, -10.90  # [4]
EYE = -0.62, -10.84, 2.71
