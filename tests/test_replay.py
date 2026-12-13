import csv
import json
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parents[1]


class ReplayTests(unittest.TestCase):
    def test_demo_and_retiming(self):
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder)

            def run(*args):
                subprocess.run([sys.executable, str(ROOT/'replay.py'), *args], check=True)

            run('demo', dest)
            run('half', dest/'skeleton.mp4', dest/'half.mp4')
            run('restore', dest/'half.mp4', dest/'restored.mp4')
            for name, count, rate in [('source', 72, 24), ('skeleton', 72, 24),
                                      ('check', 72, 24), ('quad', 288, 24),
                                      ('half', 144, 24), ('restored', 144, 48)]:
                file = dest/(name+'.mp4')
                streams = json.loads(subprocess.check_output([
                    'ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(file)
                ]))['streams']
                self.assertEqual(len(streams), 1)
                self.assertEqual(streams[0]['codec_type'], 'video')
                self.assertEqual(int(streams[0]['nb_frames']), count)
                self.assertEqual(Fraction(streams[0]['avg_frame_rate']), rate)
            with (dest/'review.csv').open(encoding='utf-8') as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 72)
            self.assertEqual(rows[24]['seconds'], '1.00000')
            v = cv2.VideoCapture(str(dest/'skeleton.mp4'))
            ok, img = v.read()
            v.release()
            self.assertTrue(ok)
            self.assertLess(img[:32].mean(), 3)
            self.assertGreater(img.max(), 210)

    def test_short_cut(self):
        import numpy as np
        from pose import Tracker
        obj = np.array([10., 20., 40., 60.])
        tracker = Tracker()
        self.assertEqual(tracker.match(1, [obj]), [1])
        self.assertEqual(tracker.match(2, [obj+1]), [1])
        self.assertEqual(tracker.match(3, [obj+1], reset=True), [2])


if __name__ == '__main__':
    unittest.main()
