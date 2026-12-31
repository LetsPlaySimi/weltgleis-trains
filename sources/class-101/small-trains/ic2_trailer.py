"""The driving trailer of the double-deck Intercity 2 (DBpbzfa 668) in light grey with the red stripe: the small train in the middle of those of today."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frame
import ready


def build():
    ready.vehicle("intercity-2-driving-trailer", "wb-intercity", ("#c9d0d7", "#eef1f4", 2.3, 3.4))


# Places on the coach, from its measures.py and nose.py, and where they are on the wall
POINTS = [
    ((-0.15, None, 3.765), (3.292, 2.918)), ((0.15, None, 3.765), (3.350, 2.912)),  # the upper lamp
    ((-0.712, None, 3.36), (3.225, 2.845)), ((0.712, None, 3.36), (3.515, 2.838)),  # the windscreen, above
    ((-0.386, None, 2.27), (3.335, 2.592)), ((0.386, None, 2.27), (3.555, 2.595)),  # and below
    ((-0.603, None, 1.976), (3.330, 2.520)), ((0.603, None, 1.976), (3.595, 2.525)),  # the lamps
    ((-0.60, None, 1.335), (3.350, 2.375)), ((0.60, None, 1.335), (3.560, 2.390)),  # the opening for the coupling
    ((None, -11.235 + 0.235, 2.99), (2.975, 2.755)), ((None, -12.30 + 0.235, 1.75), (3.045, 2.460)),  # the window of the cab
    ((-1.392, "far", 3.36), (2.700, 2.720)), ((-1.392, "far", 0.98), (2.700, 2.400)),  # upper and lower edge of the wall
]

if __name__ == "__main__":
    frame.main("ic2_trailer", build, POINTS)
