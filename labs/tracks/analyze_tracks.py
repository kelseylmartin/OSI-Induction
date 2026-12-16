"""Validate a small tracking export and summarize retained detections."""

import argparse
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean


def load_tracks(path):
    with path.open(encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, dict):
        raise ValueError("The JSON root must be an object.")
    indexes = {}
    for section in ("images", "categories"):
        items = data.get(section)
        if not isinstance(items, list):
            raise ValueError(f"{section} must be a list.")
        index = {}
        for item in items:
            if not isinstance(item, dict) or type(item.get("id")) is not int:
                raise ValueError(f"Every {section} entry needs an integer id.")
            if item["id"] in index:
                raise ValueError(f"Duplicate {section} id: {item['id']}.")
            index[item["id"]] = item
        indexes[section] = index

    for image in indexes["images"].values():
        if type(image.get("frame_index")) is not int or image["frame_index"] < 0:
            raise ValueError(f"Image {image['id']} needs a nonnegative frame_index.")
    for category in indexes["categories"].values():
        if not isinstance(category.get("name"), str) or not category["name"]:
            raise ValueError(f"Category {category['id']} needs a name.")

    annotations = data.get("annotations")
    if not isinstance(annotations, list):
        raise ValueError("annotations must be a list.")
    seen = set()
    for row in annotations:
        if not isinstance(row, dict) or type(row.get("id")) is not int:
            raise ValueError("Every annotation needs an integer id.")
        if row["id"] in seen:
            raise ValueError(f"Duplicate annotation id: {row['id']}.")
        seen.add(row["id"])
        if type(row.get("image_id")) is not int or row["image_id"] not in indexes["images"]:
            raise ValueError(f"Annotation {row['id']} references an unknown image.")
        if type(row.get("category_id")) is not int or row["category_id"] not in indexes["categories"]:
            raise ValueError(f"Annotation {row['id']} references an unknown category.")
        if type(row.get("track_id")) is not int:
            raise ValueError(f"Annotation {row['id']} needs an integer track_id.")
        score = row.get("score")
        if type(score) not in (int, float) or not math.isfinite(score) or not 0 <= score <= 1:
            raise ValueError(f"Annotation {row['id']} needs a score between 0 and 1.")
        box = row.get("bbox")
        if (
            not isinstance(box, list)
            or len(box) != 4
            or any(type(value) not in (int, float) or not math.isfinite(value) for value in box)
            or box[2] <= 0
            or box[3] <= 0
        ):
            raise ValueError(f"Annotation {row['id']} needs a bbox [x, y, width, height] with positive size.")
    return data, indexes["images"], indexes["categories"]


def summarize(data, images, categories, threshold):
    groups = defaultdict(list)
    for row in data["annotations"]:
        if row["score"] >= threshold:
            groups[(row["track_id"], row["category_id"])].append(row)

    summaries = []
    for (track_id, category_id), rows in sorted(groups.items()):
        frames = [images[row["image_id"]]["frame_index"] for row in rows]
        summaries.append({
            "track_id": track_id,
            "category": categories[category_id]["name"],
            "detections": len(rows),
            "first_frame": min(frames),
            "last_frame": max(frames),
            "mean_score": round(mean(row["score"] for row in rows), 3),
        })
    return summaries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Path to the synthetic tracks JSON")
    parser.add_argument("--threshold", type=float, default=0.0, help="Minimum confidence, from 0 to 1")
    parser.add_argument("--output", type=Path, default=Path("output/track_summary.csv"))
    args = parser.parse_args()
    if not math.isfinite(args.threshold) or not 0 <= args.threshold <= 1:
        parser.error("--threshold must be between 0 and 1")
    if args.input.resolve() == args.output.resolve():
        parser.error("--output must not overwrite the input JSON")
    try:
        data, images, categories = load_tracks(args.input)
        summaries = summarize(data, images, categories, args.threshold)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=[
                "track_id", "category", "detections", "first_frame", "last_frame", "mean_score"
            ])
            writer.writeheader()
            writer.writerows(summaries)
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    kept = sum(row["detections"] for row in summaries)
    print(f"Validated {len(images)} images and {len(data['annotations'])} annotations.")
    print(f"At threshold {args.threshold:g}: {kept} detections in {len(summaries)} track/category groups.")
    print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
