"""Two original rehearsal figures. Ground truth coordinates, no pose model."""
import math
from fractions import Fraction

import cv2
import numpy as np

SIZE = (768, 432)


def joints(t, side):
    # A raises a hand, B replies. Both return to neutral.
    t -= .35 if side < 0 else 0
    p = min(1, max(0, (t-.2)/.7), max(0, (2.25-t)/.65))
    reach = (1-math.cos(math.pi*p))/2
    x = 207+42*reach
    y = 128 + 8*math.sin(math.pi*reach)
    xy = [(x+6,y-41)] + [(x,y-41)]*4 + [
        (x-28,y), (x+26,y), (x-52,y+51), (x+62+19*reach,y+51-62*reach),
        (x-35,y+98), (x+87+46*reach,y+98-151*reach),
        (x-21,y+100), (x+19,y+100), (x-46,y+164), (x+45,y+156),
        (153,357), (258+56*reach,357)]
    return [[round(a if side > 0 else SIZE[0]-a), round(b), 1.] for a,b in xy]


def puppet(im, p, color):
    xy = [tuple(pt[:2]) for pt in p]
    dark = (61, 48, 38)
    for m, k, f in [(11,13,15), (12,14,16)]:
        cv2.line(im, xy[m], xy[k], dark, 29, cv2.LINE_AA)
        cv2.line(im, xy[k], xy[f], dark, 24, cv2.LINE_AA)
        cv2.ellipse(im, xy[f], (24,10), 0, 0, 360, dark, -1, cv2.LINE_AA)
    cv2.fillConvexPoly(im, np.array([xy[i] for i in (5,6,12,11)]), color, cv2.LINE_AA)
    for a,b,c in [(5,7,9),(6,8,10)]:
        cv2.line(im, xy[a], xy[b], color, 24, cv2.LINE_AA)
        cv2.line(im, xy[b], xy[c], color, 20, cv2.LINE_AA)
        cv2.circle(im, xy[c], 13, dark, -1, cv2.LINE_AA)
    cv2.circle(im, xy[0], 30, dark, -1, cv2.LINE_AA)


def build(folder, output, save, render, compare):
    floor = np.full((432,768,3), (216,229,238), np.uint8)
    floor[316:] = (177,196,205)
    for j in range(40, 768, 98):
        cv2.line(floor, (j,0), (j,315), (195,211,223), 2)
    rows = []
    src = folder/'stage.mp4'
    with output(src, SIZE, 24) as write, output(folder/'late.mp4', SIZE, 24) as late:
        for i in range(72):
            row = {'1': joints(i/24,1), '2': joints(i/24,-1)}
            rows.append(row)
            for target, lag in [(write,0),(late,6)]:
                im = floor.copy()
                puppet(im, row['1'], (47,70,205))
                puppet(im, rows[max(i-lag, 0)]['2'], (199,103,36))
                target(im)
    save(folder, Fraction(24), 1, rows, [])
    render(src, folder/'poses.json', folder, '1')
    compare([folder/p for p in ['source.mp4','skeleton.mp4','check.mp4','late.mp4']],
            folder/'quad.mp4', ['Source', 'Pose', 'Overlay', 'B +6 frames'])
