"""The driving trailer of the Intercity trains of today (Bpmbdzf) in light grey with the red stripe: the small train beside the round field."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frame
import ready


def build():
    ready.vehicle("ic-driving-trailer", "wb-intercity", ("#c3ccd6", "#d5dbe2", 2.3, 3.3))


# Places on the coach, from its measures.py and nose.py, and where they are on the wall
POINTS = [
    ((-1.14, None, 1.88), (2.358, 2.558)), ((1.14, None, 1.88), (2.742, 2.568)),  # the grey field around the windscreen, below
    ((-0.965, None, 2.33), (2.345, 2.692)), ((0.965, None, 2.33), (2.690, 2.685)),  # the windscreen, below
    ((-1.155, None, 3.215), (2.200, 2.895)), ((1.155, None, 3.215), (2.580, 2.850)),  # and above
    ((-0.74, None, 1.915), (2.450, 2.565)), ((0.74, None, 1.915), (2.690, 2.567)),  # the grille below it
    ((-0.76, None, 0.47), (2.365, 2.280)),  # the opening for the coupling
    ((None, -10.99, 3.04), (2.110, 2.875)), ((None, -11.39, 2.41), (2.145, 2.750)),  # the window of the cab, front edge
    ((None, -10.67, 2.42), (2.095, 2.735)), ((None, -10.27, 3.02), (2.065, 2.855)),  # and rear edge
    ((-1.4125, "far", 3.33), (1.930, 2.860)), ((-1.4125, "far", 0.90), (1.930, 2.440)),  # upper and lower edge of the wall
]

if __name__ == "__main__":
    frame.main("ic_trailer", build, POINTS)
