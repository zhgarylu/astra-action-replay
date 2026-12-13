"""CPU inference on local, trusted ONNX files. Coordinates are in source pixels."""
import cv2
import numpy as np
import onnxruntime as ort
from scipy.optimize import linear_sum_assignment

ort.disable_telemetry_events()


def session(path):
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 4
    opts.inter_op_num_threads = 1
    opts.add_session_config_entry('session.intra_op.allow_spinning', '0')
    return ort.InferenceSession(str(path), sess_options=opts,
                                providers=['CPUExecutionProvider'])


def run(model, x):
    name = model.get_inputs()[0].name
    return model.run(None, {name: np.ascontiguousarray(x, dtype=np.float32)})


def locate(model, rgb, threshold):
    h, w = rgb.shape[:2]
    scale = 640 / max(w, h)
    a, b = round(w * scale), round(h * scale)
    x, y = (640-a)//2, (640-b)//2
    pad = np.full((640, 640, 3), 114, np.uint8)
    pad[y:y+b, x:x+a] = cv2.resize(rgb, (a, b))
    raw = run(model, pad.transpose(2, 0, 1)[None] / 255.0)[0]
    if raw.ndim != 3 or raw.shape[:2] != (1, 56):
        raise ValueError(f'Expected YOLOv8 pose [1,56,N], got {raw.shape}')
    rows = raw[0].T
    rows = rows[rows[:, 4] >= threshold].copy()
    rows[:, :2] -= rows[:, 2:4] / 2
    kept = cv2.dnn.NMSBoxes(rows[:, :4].tolist(), rows[:, 4].tolist(), threshold, .53)
    for i in np.asarray(kept, dtype=int).ravel():
        row = rows[i]
        box = (row[:4] - [x, y, 0, 0]) / scale
        if min(box[2:]) < 2:
            continue
        kp = row[5:].reshape(17, 3).copy()
        kp[:, :2] = (kp[:, :2] - [x, y]) / scale
        yield box, kp


def refine(model, image, box, kp):
    x, y, w, h = box
    scale = min(192/w, 256/h) / 1.19
    offset = np.array([96, 128]) - scale * (np.array([x, y]) + box[2:]/2)
    affine = np.column_stack([np.eye(2)*scale, offset])
    crop = cv2.warpAffine(image, affine, (192, 256), borderValue=(20, 20, 20))
    z = (crop - [123.675, 116.28, 103.53]) / [58.395, 57.12, 57.375]
    u, v = run(model, z.transpose(2, 0, 1)[None])
    if u.shape != (1, 17, 384) or v.shape != (1, 17, 512):
        raise ValueError('Expected RTMPose SimCC x/y, 17 joints, 256x192')
    xy = (np.column_stack([u[0].argmax(1), v[0].argmax(1)])/2 - offset) / scale
    score = np.clip((np.minimum(u[0].max(1), v[0].max(1))-.10)*1.78, 0, 1)
    # Heuristic scores, not calibrated probabilities. Avoid averaging distant hands.
    close = np.linalg.norm(xy - kp[:, :2], axis=1) < .13 * max(w, h)
    use = (score > .34) & (close | (kp[:, 2] < .30))
    weight = np.where(close & (kp[:, 2] >= .30), .65, 1)
    kp[use, :2] += weight[use, None] * (xy[use] - kp[use, :2])
    kp[use, 2] = np.maximum(kp[use, 2], score[use])


class Tracker:
    """Keep local track numbers for a shot. No face recognition or re-identification."""
    def __init__(self):
        self.active = {}
        self.counter = 0

    def match(self, frame, boxes, reset=False):
        if reset:
            self.active.clear()
        self.active = {num: item for num, item in self.active.items()
                       if 0 < frame-item[0] <= 4}
        result = [None]*len(boxes)
        ids = list(self.active)
        if ids and boxes:
            new = np.stack(boxes)
            centers = new[:, :2] + new[:, 2:]/2
            costs = []
            for num in ids:
                last, box, vel = self.active[num]
                predicted = box[:2] + box[2:]/2 + vel*(frame-last)*.6
                dist = np.linalg.norm(centers-predicted, axis=1) / (4+.6*max(box[2:]))
                size = np.abs(np.log((new[:, 2:]+3)/(box[2:]+3))).sum(1)
                costs.append(dist + .33*size)
            for i, j in zip(*linear_sum_assignment(costs)):
                if costs[i][j] < .95:
                    result[j] = ids[i]
        for j, box in enumerate(boxes):
            num = result[j]
            if num is None:
                self.counter += 1
                num = result[j] = self.counter
                velocity = np.zeros(2)
            else:
                last, prev, _ = self.active[num]
                delta = box - prev
                velocity = (delta[:2]+delta[2:]/2)/(frame-last)
            self.active[num] = frame, box, velocity
        return result


def extract(frames, args):
    yolo = session(args.yolo)
    rtm = session(args.rtm) if args.rtm else None
    track = Tracker()
    lut = np.round((np.arange(256)/255)**args.gamma*255).astype('uint8')
    for n, im in enumerate(frames, 1):
        rgb = cv2.LUT(cv2.cvtColor(im, cv2.COLOR_BGR2RGB), lut)
        people = list(locate(yolo, rgb, args.threshold))
        ids = track.match(n, [b for b, _ in people], n in args.cuts)
        out = {}
        for uid, (box, kp) in zip(ids, people):
            if rtm:
                refine(rtm, rgb, box, kp)
            out[str(uid)] = kp.astype(float).round(3).tolist()
        yield out
