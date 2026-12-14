"""Reproduce the external still-image benchmark. See README.md for input archives."""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import sys
from xml.etree import ElementTree
from zipfile import ZipFile

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "02_Perception"))
from road_classes import category
from road_detection import Detector, MODEL_SPECS, MODELS, overlap


BDD = "BDD100K validation"
INDIA = "RDD2022 India train"
KAGGLE = "Kaggle potholes test"
DATA = {BDD: "bdd.zip", INDIA: "india.zip", KAGGLE: "potholes.zip"}
SEED = "v2v-eval-2026:"
VEHICLES = {"car", "bus", "truck", "other vehicle", "bicycle", "motorcycle"}
PEOPLE = {"pedestrian", "rider", "other person"}
THRESHOLDS = tuple(i / 100 for i in range(50, 100, 5))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def select(names, count=1000):
    """Deterministic sampling without consulting class, score or image content."""
    if len(names) < count or len(set(names)) != len(names):
        raise ValueError("Incomplete or ambiguous image list")
    ranked = sorted(names, key=lambda name: hashlib.sha256((SEED + name).encode()).digest())
    return sorted(ranked[:count])


def xml_truth(archive, path, label):
    xml = ElementTree.fromstring(archive.read(path))
    dimensions = tuple(int(xml.findtext("size/" + k)) for k in ("width", "height"))
    objects = []
    for obj in xml.findall("object"):
        if obj.findtext("name") == label:
            box = tuple(int(obj.findtext("bndbox/" + k)) for k in ("xmin", "ymin", "xmax", "ymax"))
            objects.append(("pothole", label, box))
    return xml.findtext("filename"), dimensions, objects


def bdd_truth(data, archive):
    """Join JPEGs to the validation metadata by filename, preserving fractional boxes."""
    samples = json.loads((data / "bddlabels.json").read_bytes())["samples"]
    metadata = {Path(s["filepath"]).name: s for s in samples}
    paths = {Path(p).name: p for p in archive.namelist() if p.endswith(".jpg")}
    if len(paths) != 10000 or paths.keys() != metadata.keys():
        raise ValueError("Expected matching BDD100K validation filenames")
    for name in select(list(paths)):
        sample = metadata[name]
        info = sample["metadata"]
        w, h = info["width"], info["height"]
        if archive.getinfo(paths[name]).file_size != info["size_bytes"]:
            raise ValueError(f"Different JPEG versions for {name}")
        boxes = []
        for obj in sample.get("detections", {}).get("detections", []):
            label = obj["label"]
            if label not in PEOPLE | VEHICLES:
                continue
            x, y, width, height = obj["bounding_box"]
            box = x * w, y * h, (x + width) * w, (y + height) * h
            boxes.append(("person" if label in PEOPLE else "vehicle", label, box))
        yield name, paths[name], (w, h), boxes, sample["timeofday"]["label"]


def examples(dataset, data, archive):
    if dataset == BDD:
        yield from bdd_truth(data, archive)
    elif dataset == INDIA:
        paths = {Path(p).name: p for p in archive.namelist()
                 if p.startswith("India/train/images/") and p.endswith(".jpg")}
        if len(paths) != 7706:
            raise ValueError("Expected the RDD2022 India training partition")
        for name in select(list(paths)):
            xml = "India/train/annotations/xmls/" + name[:-4] + ".xml"
            filename, size, boxes = xml_truth(archive, xml, "D40")
            if filename != name:
                raise ValueError(f"Annotation mismatch for {name}")
            yield name, paths[name], size, boxes, ""
    else:
        names = json.loads(archive.read("splits.json"))["test"]
        if len(set(names)) != 133 or len(names) != 133:
            raise ValueError("Expected the published 133-image test split")
        for xml in sorted(names):
            name, size, boxes = xml_truth(archive, "annotated-images/" + xml, "pothole")
            yield name, "annotated-images/" + name, size, boxes, ""


class BenchmarkDetector(Detector):
    """Run the relevant production branch and retain full-frame model outputs for comparison."""

    def __init__(self, damage):
        excluded = {label for names, _ in MODEL_SPECS.values() for label in names.values()
                    if (category(label) == "pothole") != damage}
        super().__init__(excluded)

    def detect(self, filename, inputs, width, height):
        result = super().detect(filename, inputs, width, height)
        if filename in self.networks:
            # Detector extends one list and calls the same model again on a road crop.
            self.first.setdefault(filename, result.copy())
        return result

    def predict(self, image):
        self.first = {}
        final = list(self(image))
        return {"pipeline": final, **self.first}


def match(truth, predictions, threshold):
    """For one class and image, assign a unique label to each prediction, highest score first."""
    remaining = set(range(len(truth)))
    for _, score, box in sorted(predictions, key=lambda item: -item[1]):
        best, index = max(((overlap(box, truth[i]), i) for i in remaining), default=(0, -1))
        if best >= threshold:
            remaining.remove(index)
            yield score, index
        else:
            yield score, None


def average_precision(ranked, total):
    """101-point interpolated AP of emitted detections at one IoU threshold."""
    if total == 0:
        return None
    hits = np.array([hit for _, hit in sorted(ranked, key=lambda row: -row[0])], dtype=int)
    tp = np.cumsum(hits)
    precision = tp / np.arange(1, len(tp) + 1)
    envelope = np.maximum.accumulate(precision[::-1])[::-1]
    # Use integer comparisons so recall exactly on a grid boundary is included.
    positions = np.searchsorted(tp * 100, np.arange(101) * total)
    return float(np.append(envelope, 0)[positions].mean())


def rates(tp, fp, fn):
    return (tp / (tp + fp) if tp + fp else None,
            tp / (tp + fn) if tp + fn else None,
            2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None)


def rounded(value):
    return None if value is None else round(value, 6)


def f1_interval(rows):
    """Percentile interval resampling whole images, keeping boxes from each frame together."""
    counts = np.asarray(rows, dtype=np.int64)
    rng = np.random.default_rng(20261215)
    estimates = []
    for _ in range(20):
        indices = rng.integers(len(rows), size=(100, len(rows)))
        tp, fp, fn = counts[indices].sum(axis=1).T
        denominator = 2 * tp + fp + fn
        valid = denominator > 0
        estimates.extend(2 * tp[valid] / denominator[valid])
    if not estimates:
        return None, None
    lo, hi = np.percentile(estimates, [2.5, 97.5])
    return rounded(float(lo)), rounded(float(hi))


class Scores:
    def __init__(self):
        self.rows = []
        self.ranked = defaultdict(list)

    def add(self, labels, predictions):
        truth = [box for _, box in labels]
        for threshold in THRESHOLDS:
            matches = list(match(truth, predictions, threshold))
            if len(matches) > 100:
                raise ValueError("Expected at most 100 detections per image and category")
            self.ranked[threshold].extend((score, i is not None) for score, i in matches)
            if threshold == 0.5:
                found = {i for _, i in matches if i is not None}
        tp = len(found)
        counts = (tp, len(predictions) - tp, len(truth) - tp)
        self.rows.append(counts)
        return counts, found

    def summarize(self):
        tp, fp, fn = map(sum, zip(*self.rows))
        precision, recall, f1 = rates(tp, fp, fn)
        lower, upper = f1_interval(self.rows)
        aps = [average_precision(self.ranked[t], tp + fn) for t in THRESHOLDS]
        return dict(images=len(self.rows), labeled_boxes=tp + fn, tp=tp, fp=fp, fn=fn,
                    precision=rounded(precision), recall=rounded(recall), f1=rounded(f1),
                    f1_lower_95=lower, f1_upper_95=upper,
                    ap50=rounded(aps[0]), ap75=rounded(aps[5]),
                    ap50_95=rounded(sum(aps) / len(aps)) if tp + fn else None)


def write_table(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def evaluate(data, output, predictor_factory=BenchmarkDetector):
    summaries, detail, groups = [], [], []
    for dataset, archive_name in DATA.items():
        damage = dataset != BDD
        predictor = predictor_factory(damage)
        scores = defaultdict(Scores)
        buckets = defaultdict(Counter)
        seen = set()
        with ZipFile(data / archive_name) as archive:
            for name, path, size, objects, light in examples(dataset, data, archive):
                raw = archive.read(path)
                sha = hashlib.sha256(raw).hexdigest()
                image = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
                if image is None or image.shape[1::-1] != size or name in seen:
                    raise ValueError(f"Invalid input for {name}")
                seen.add(name)
                outputs = predictor.predict(image)
                if len(seen) % 100 == 0:
                    print(dataset, len(seen), flush=True)
                for group in (("pothole",) if damage else ("vehicle", "person")):
                    labels = [(kind, box) for g, kind, box in objects if g == group]
                    for model, detections in outputs.items():
                        if group == "person" and model == "indian_vehicles.onnx":
                            continue
                        target = "pedestrian" if group == "person" else group
                        predicted = [p for p in detections if category(p[0]) == target]
                        counts, found = scores[group, model].add(labels, predicted)
                        if model != "pipeline":
                            continue
                        tp, fp, fn = counts
                        detail.append(dict(dataset=dataset, image=name, sha256=sha, time_of_day=light,
                                           category=group, tp=tp, fp=fp, fn=fn))
                        for i, (kind, box) in enumerate(labels):
                            x1, y1, x2, y2 = box
                            side = ((x2 - x1) * (y2 - y1)) ** 0.5 * 640 / max(size)
                            band = "<32" if side < 32 else "32-96" if side < 96 else ">=96"
                            for key, value in (("label", kind), ("size_px", band)):
                                bucket = buckets[group, key, value]
                                bucket["labels"] += 1
                                bucket["matched"] += int(i in found)
        for (group, model), totals in scores.items():
            summaries.append(dict(dataset=dataset, category=group, detector=model, **totals.summarize()))
        for (group, key, value), counts in sorted(buckets.items()):
            groups.append(dict(dataset=dataset, category=group, dimension=key, value=value,
                               **counts, recall=rounded(counts["matched"] / counts["labels"])))
    output.mkdir(parents=True, exist_ok=True)
    write_table(output / "scores.csv", summaries)
    write_table(output / "image_scores.csv", detail)
    write_table(output / "recall_by_group.csv", groups)
    files = [data / f for f in (*DATA.values(), "bddlabels.json")] + [MODELS / f for f in MODEL_SPECS]
    manifest = dict(python=sys.version.split()[0], opencv=cv2.__version__, numpy=np.__version__,
                    sha256={p.name: digest(p) for p in files})
    (output / "run.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True, help="Folder with the three archives and BDD labels")
    parser.add_argument("--output", type=Path, default=ROOT / "03_Detection_Reports" / "External")
    args = parser.parse_args()
    evaluate(args.data, args.output)
