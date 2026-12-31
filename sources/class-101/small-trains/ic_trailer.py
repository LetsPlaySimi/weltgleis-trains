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
    ((-1.14, None, 1.88), (2.358, 2.562)), ((1.14, None, 1.88), (2.747, 2.567)), ((-1.33, None, 3.155), (2.150, 2.885)),  # the grey field around the windscreen
    ((-0.965, None, 2.33), (2.358, 2.696)), ((0.965, None, 2.33), (2.667, 2.688)),  # the windscreen, below
    ((-1.155, None, 3.215), (2.204, 2.900)), ((1.155, None, 3.215), (2.583, 2.871)),  # and above
    ((-1.10, None, 1.80), (2.358, 2.533)), ((-0.635, None, 1.80), (2.475, 2.537)), ((-0.635, None, 1.53), (2.496, 2.462)),  # the lamps
    ((-0.74, None, 1.915), (2.450, 2.565)), ((0.74, None, 1.915), (2.690, 2.567)), ((-0.74, None, 2.075), (2.440, 2.628)),  # the grille
    ((None, -10.99, 3.04), (2.121, 2.868)), ((None, -11.39, 2.41), (2.150, 2.746)),  # the window of the cab, front edge
    ((None, -10.67, 2.42), (2.089, 2.733)), ((None, -10.27, 3.02), (2.054, 2.842)),  # and rear edge
    ((None, -8.175, 2.98), (1.968, 2.794)), ((None, -8.175, 1.94), (1.961, 2.638)),  # the narrow window before the door, front edge
    ((None, -7.335, 2.98), (1.942, 2.783)), ((None, -7.335, 1.94), (1.932, 2.632)),  # and rear edge
    ((None, -11.42, 1.31), (2.167, 2.482)), ((None, -11.234, 1.61), (2.150, 2.543)),  # the end of the red stripe
    ((-1.4125, -10.99, 0.90), (2.135, 2.377)), ((-1.4125, -8.175, 0.90), (1.965, 2.432)), ((-1.4125, -7.335, 0.90), (1.937, 2.440)),  # lower edge of the wall
    ((-1.4125, -8.175, 3.33), (1.972, 2.875)), ((-1.4125, -7.335, 3.33), (1.944, 2.861)),  # and the upper one
    ((-0.849, -9.19, 3.897), (2.100, 2.985)), ((-0.45, -9.873, 3.962), (2.225, 3.015)), ((0.15, -10.103, 3.943), (2.350, 2.998)),  # the outline of the roof
    ((0.90, -10.733, 3.653), (2.500, 2.922)), ((1.20, -11.088, 3.384), (2.580, 2.868)),
]

if __name__ == "__main__":
    frame.main("ic_trailer", build, POINTS, shorter=(-11.3, 0.65))
