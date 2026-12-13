"""Astra Action Replay · local motion reference utilities. No remote generation."""
import argparse
import csv
import json
import math
import subprocess as sp
import tempfile
from contextlib import contextmanager
from fractions import Fraction as F
from pathlib import Path

import cv2
import numpy as np

cv2.setNumThreads(1)
MINT, GOLD, BLUE = (180, 241, 56), (62, 166, 255), (254, 176, 117)
EDGES = [(5, 6), (5, 7), (7, 9), (6, 8), (8, 10), (5, 11), (6, 12),
         (11, 12), (11, 13), (13, 15), (12, 14), (14, 16)]


def probe(path):
    if not path.is_file():
        raise ValueError(f'File missing: {path}')
    info = json.loads(sp.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_streams',
        '-show_entries', 'stream=width,height,r_frame_rate,avg_frame_rate:stream_side_data=rotation',
        '-of', 'json', str(path.resolve())]))
    v = info['streams'][0]
    fps = F(v['avg_frame_rate'])
    if fps <= 0 or abs(F(v['r_frame_rate'])-fps) > F(1, 1000):
        raise ValueError('Use constant frame rate (CFR) video')
    if any(x.get('rotation', 0) for x in v.get('side_data_list', [])):
        raise ValueError('Normalize rotation first, see docs/local.md')
    return fps, v['width'], v['height']


def frames(path, start=1, end=None):
    cap = cv2.VideoCapture(str(path.resolve()))
    try:
        i = 0
        while end is None or i < end:
            ok, im = cap.read()
            if not ok:
                break
            i += 1
            if i >= start:
                yield im
        if i < start or (end is not None and i < end):
            raise ValueError(f'Frame range exceeds decoded length {i}')
    finally:
        cap.release()


@contextmanager
def output(path, size, fps):
    w, h = size
    if w % 2 or h % 2:
        raise ValueError('Use even width and height')
    if path.exists():
        raise FileExistsError(f'Choose a new output: {path}')
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        dest = Path(tmp)/'out.mp4'
        with sp.Popen(['ffmpeg', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
                       '-s', f'{w}x{h}', '-r', str(fps), '-i', 'pipe:0', '-an',
                       '-threads', '3', '-c:v', 'libx264', '-crf', '16', '-preset',
                       'veryfast', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                       str(dest)], stdin=sp.PIPE) as proc:
            def write(im):
                if im.shape != (h, w, 3) or im.dtype != np.uint8:
                    raise ValueError(f'Unexpected decoded shape {im.shape}')
                proc.stdin.write(im.tobytes())
            yield write
        if proc.returncode:
            raise RuntimeError('FFmpeg encoding failed')
        dest.rename(path)


def draw(im, people, hero, check=False):
    h, w = im.shape[:2]
    lw = max(2, round(min(w, h)/185))
    for key in sorted(people, key=lambda x: x == hero):
        pts = people[key]
        color = MINT if key == hero else GOLD if int(key) % 2 == 0 else BLUE
        p = {j: (round(x), round(y)) for j, (x, y, score) in enumerate(pts)
             if score >= .32 and 0 <= x < w and 0 <= y < h and j not in (1, 2, 3, 4)}
        for a, b in EDGES:
            if a in p and b in p:
                cv2.line(im, p[a], p[b], color, lw, cv2.LINE_AA)
        if {0, 5, 6} <= p.keys():
            neck = tuple((np.array(p[5])+p[6])//2)
            cv2.line(im, neck, p[0], color, lw, cv2.LINE_AA)
        for j, xy in p.items():
            wrist = key == hero and j in (9, 10)
            radius = lw*(3 if wrist or j == 0 else 2)
            cv2.circle(im, xy, radius, color, -1, cv2.LINE_AA)
            if wrist:
                cv2.circle(im, xy, lw*2, (255, 255, 255), -1, cv2.LINE_AA)
        if check and p:
            x, y = p.get(0, next(iter(p.values())))
            text(im, '#'+key, (min(w-80, x+10), max(22, y-12)), color)


def text(im, label, xy, color):
    for c, thickness in [((10, 12, 13), 5), (color, 2)]:
        cv2.putText(im, label, xy, cv2.FONT_HERSHEY_SIMPLEX, .65, c, thickness, cv2.LINE_AA)


def save_data(folder, fps, start, rows, cuts):
    if not rows or not any(rows):
        raise ValueError('No people found. Check model, lighting and threshold.')
    if any(i < 1 or i > len(rows) for i in cuts):
        raise ValueError('Cut outside clip')
    path = folder/'poses.json'
    if path.exists():
        raise FileExistsError(path)
    folder.mkdir(parents=True, exist_ok=True)
    data = dict(fps=str(fps), start=start, cuts=cuts, frames=rows)
    path.write_text(json.dumps(data, allow_nan=False), encoding='utf-8')
    print(f'{path}: {len(rows)} frames, {fps} fps')


def render(source, path, out, hero, config=None):
    data = json.loads(path.read_text(encoding='utf-8'))
    rows, start = data['frames'], data['start']
    fps, w, h = probe(source)
    if fps != F(data['fps']):
        raise ValueError('Frame rate differs from tracking data')
    edits = json.loads(config.read_text(encoding='utf-8')) if config else {}
    changes = {int(i): str(k) for i, k in edits.get('hero', {}).items()}
    for n, key in changes.items():
        if not 1 <= n <= len(rows) or key not in rows[n-1]:
            raise ValueError(f'No track {key} at local frame {n}')
    for n, key, j, x, y in edits.get('points', []):
        if not (1 <= n <= len(rows) and 0 <= j < 17 and 0 <= x < w and 0 <= y < h):
            raise ValueError(f'Invalid correction at {n}')
        rows[n-1][str(key)][j] = [x, y, 1.]
    out.mkdir(parents=True, exist_ok=True)
    targets = [out/n for n in ('source.mp4', 'check.mp4', 'skeleton.mp4', 'review.csv')]
    if any(p.exists() for p in targets):
        raise FileExistsError(f'Use an empty directory: {out}')
    prev = {}
    with (output(targets[0], (w,h), fps) as original,
          output(targets[1], (w,h), fps) as check,
          output(targets[2], (w,h), fps) as bones,
          targets[3].open('x', newline='', encoding='utf-8') as log):
        report = csv.writer(log)
        report.writerow(['local_frame', 'source_frame', 'seconds', 'hero', 'ids', 'review'])
        stream = frames(source, start, start+len(rows)-1)
        for n, im in enumerate(stream, 1):
            people = rows[n-1]
            if n in data['cuts']:
                prev = {}
                hero = None
            hero = changes.get(n, hero)
            issues = []
            if hero not in people:
                issues.append('select_hero' if hero is None else 'missing_hero')
            for key, pts in people.items():
                for j in (9, 10):
                    x, y, score = pts[j]
                    if score < .32 or not (0 <= x < w and 0 <= y < h):
                        issues.append(f'{key}_{j}_uncertain')
                    elif key in prev and prev[key][j][2] >= .32:
                        if math.dist([x, y], prev[key][j][:2]) > .13*math.hypot(w, h):
                            issues.append(f'{key}_{j}_jump')
            report.writerow([n, n+start-1, f'{float((n-1)/fps):.5f}', hero,
                             ' '.join(people), ' '.join(issues)])
            original(im)
            black = np.zeros_like(im)
            draw(black, people, hero)
            bones(black)
            draw(im, people, hero, True)
            text(im, f'F{n} / {(n-1)/float(fps):.3f}s', (14, 30), (255,255,255))
            check(im)
            prev = people
    print(f'{out}: {len(rows)} frames. Review check.mp4 before using skeleton.mp4.')


def retime(path, target, half):
    rate, w, h = probe(path)
    with output(target, (w, h), rate if half else rate*2) as write:
        for frame in frames(path):
            write(frame)
            if half:
                write(frame)


def compare(paths, target, names):
    # Each input is sampled by its own presentation time. No matching by total length.
    streams = [frames(p) for p in paths]
    rates = [probe(p)[0] for p in paths]
    current = [next(v) for v in streams]
    indices, ended = [0]*4, [False]*4
    tick = 0
    with output(target, (1280, 816), 24) as write:
        while True:
            time = F(tick, 96)
            canvas = np.full((816,1280,3), 18, np.uint8)
            for j in range(4):
                while indices[j]+1 <= time*rates[j] and not ended[j]:
                    try:
                        current[j] = next(streams[j])
                        indices[j] += 1
                    except StopIteration:
                        ended[j] = True
                x, y = j%2*640, j//2*408
                h, w = current[j].shape[:2]
                scale = min(640/w, 360/h)
                a, b = max(1, round(w*scale)), max(1, round(h*scale))
                l, t = x+(640-a)//2, y+48+(360-b)//2
                canvas[t:t+b,l:l+a] = cv2.resize(current[j], (a,b))
                title = f'{names[j]}   F{indices[j]+1}   {float(time):.3f}s'
                text(canvas, title+('  HOLD' if ended[j] else ''), (x+14,y+32),
                     MINT if j == 1 else GOLD)
            if all(ended):
                break
            write(canvas)
            tick += 1
    print('0.25x. Time labels use original seconds. HOLD = last available frame.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='mode', required=True)
    demo = sub.add_parser('demo', help='Synthetic duet, no weights or API')
    demo.add_argument('out', type=Path)
    ext = sub.add_parser('extract', help='Detect people in a local CFR video')
    ext.add_argument('source', type=Path)
    ext.add_argument('out', type=Path)
    ext.add_argument('--yolo', type=Path, required=True)
    ext.add_argument('--rtm', type=Path)
    ext.add_argument('--start', type=int, default=1)
    ext.add_argument('--end', type=int)
    ext.add_argument('--cuts', nargs='+', type=int, default=[])
    ext.add_argument('--threshold', type=float, default=.22)
    ext.add_argument('--gamma', type=float, default=1.)
    ren = sub.add_parser('render', help='Render using saved tracks')
    for k in ['source', 'poses', 'out']:
        ren.add_argument(k, type=Path)
    ren.add_argument('--hero')
    ren.add_argument('--edits', type=Path)
    for k in ('half', 'restore'):
        p = sub.add_parser(k)
        p.add_argument('source', type=Path)
        p.add_argument('out', type=Path)
    cmp = sub.add_parser('compare', help='2x2 quarter-speed comparison')
    cmp.add_argument('inputs', nargs=4, type=Path)
    cmp.add_argument('out', type=Path)
    cmp.add_argument('--labels', nargs=4, default=['Source', 'Pose', 'A', 'B'])
    arg = parser.parse_args()
    if arg.mode == 'demo':
        from demo import build
        build(arg.out, output, save_data, render, compare)
    elif arg.mode == 'extract':
        from pose import extract
        if not (arg.start > 0 and (arg.end is None or arg.end >= arg.start)
                and 0 < arg.threshold < 1 and arg.gamma > 0):
            parser.error('Check start/end, threshold and gamma')
        fps, _, _ = probe(arg.source)
        if (arg.out/'poses.json').exists():
            parser.error('Choose a fresh output directory')
        stream = frames(arg.source, arg.start, arg.end)
        save_data(arg.out, fps, arg.start, list(extract(stream, arg)), arg.cuts)
    elif arg.mode == 'render':
        render(arg.source, arg.poses, arg.out, arg.hero, arg.edits)
    elif arg.mode == 'compare':
        compare(arg.inputs, arg.out, arg.labels)
    else:
        retime(arg.source, arg.out, arg.mode == 'half')


if __name__ == '__main__':
    main()
