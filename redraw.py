"""Redraw one calibrated segment from the episode-01 skeleton-frames.zip."""
import argparse
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile

import cv2
import numpy as np

COLORS = {"background": (108, 163, 226), "partner": (255, 168, 50), "lead": (39, 255, 198)}
BLACK = (0, 0, 0)


def draw(frame):
    rgb = np.zeros((1080, 1920, 3), np.uint8)
    image = rgb[132:948]

    def dot(point, radius, color):
        cv2.circle(image, tuple(point), radius, color, -1, cv2.LINE_AA)

    for role, color in COLORS.items():
        nodes, hands = {}, set()
        for width, points, hand in frame[role]["lines"]:
            path = np.asarray(points, dtype=np.int32)
            cv2.polylines(image, [path], False, BLACK, width + 4, cv2.LINE_AA)
            cv2.polylines(image, [path], False, color, width, cv2.LINE_AA)
            for point in map(tuple, points):
                nodes[point] = max(nodes.get(point, 0), round(width * 1.08))
            if hand:
                hands.add(tuple(points[-1]))
        for point, radius in nodes.items():
            if point not in hands:
                dot(point, radius + 2, BLACK)
                dot(point, radius, tuple(int(min(255, v * .84 + 41)) for v in color))
        for center, radius in frame[role]["heads"]:
            dot(center, radius + 2, BLACK)
            dot(center, radius, color)
            dot(center, round(radius * .81), tuple(int(v * .23) for v in color))
        for point in hands:
            radius = max(15, round(nodes[point] * 1.55))
            dot(point, radius + 3, BLACK)
            dot(point, radius, color)
            dot(point, round(radius * .63), (227, 255, 248))
    return rgb


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("segment", type=int, choices=range(1, 11))
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-loglevel", "error", "-n", "-f", "rawvideo", "-pix_fmt",
           "rgb24", "-s", "1920x1080", "-framerate", "24000/1001", "-i", "-",
           "-an", "-vf", "scale=out_color_matrix=bt709,format=yuv420p",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-bf", "0",
           "-colorspace", "bt709", "-movflags", "+faststart", str(args.output.resolve())]
    with ZipFile(args.archive) as archive, archive.open(f"pose-{args.segment:02}.jsonl") as rows:
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
            for row in rows:
                encoder.stdin.write(draw(json.loads(row)).tobytes())
        if encoder.returncode:
            raise SystemExit(encoder.returncode)


if __name__ == "__main__":
    main()
