"""The class 101 in traffic red, as from 1999 on: the small train beside the round field."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frame
import ready


def build():
    ready.vehicle("class-101", "wb-traffic-red", ("#aebcc6", "#eef3f6", 2.5, 3.5))


# Places on the locomotive, from its measures.py and body.py, and where they are on the wall
POINTS = [
    ((-0.985, None, 1.905), (-2.790, 2.497)), ((0.985, None, 1.905), (-2.325, 2.487)),  # the light bars, below
    ((-0.985, None, 2.115), (-2.782, 2.556)), ((0.985, None, 2.115), (-2.312, 2.555)),  # and above
    ((-1.03, None, 2.565), (-2.765, 2.662)), ((1.03, None, 2.565), (-2.298, 2.664)),  # the windscreen, below
    ((-1.00, None, 3.475), (-2.722, 2.832)), ((1.00, None, 3.475), (-2.262, 2.843)),  # and above
    ((-0.875, -9.55, 1.055), (-2.800, 2.262)), ((0.875, -9.55, 1.055), (-2.405, 2.243)),  # buffers
    ((1.475, -8.47, 1.46), (-2.187, 2.345)), ((1.475, -8.30, 0.64), (-2.190, 2.158)),  # the edge between cheek and side
    ((1.475, -7.01, 1.46), (-2.083, 2.370)), ((1.475, -6.345, 1.46), (-2.025, 2.385)),  # the door
    ((1.475, "far", 3.345), (-1.870, 2.690)), ((1.475, "far", 1.46), (-1.870, 2.425)),  # upper and lower edge of the wall
]

if __name__ == "__main__":
    frame.main("class_101", build, POINTS)
