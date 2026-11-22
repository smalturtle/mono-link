import csv
import json
import os
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
EVAL_PATH = ROOT / "eval" / "eval_set.json"
OUT_PATH = ROOT / "artifacts" / "eval.csv"
BASE = os.environ.get("GRADE_URL", "http://127.0.0.1:8000/api/v1/grade")


def main() -> None:
    items = json.loads(EVAL_PATH.read_text(encoding="utf-8"))["items"]
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fluff_raw_high = 0
    rows = []
    with httpx.Client(timeout=60) as client:
        for item in items:
            response = client.post(
                BASE,
                json={"questionCode": "introduce-project", "answer": item["answer"]},
            )
            response.raise_for_status()
            body = response.json()
            raw_depth = body["scores_raw"]["depth"]
            depth = body["scores"]["depth"]
            human = item["human_scores"]["depth"]
            if item["is_fluff"] and raw_depth >= 3:
                fluff_raw_high += 1
            rows.append(
                {
                    "id": item["id"],
                    "depth_abs_diff_raw": abs(human - raw_depth),
                    "depth_raw": raw_depth,
                    "depth_validated": depth,
                    "fluff_raw_depth_ge_3": int(item["is_fluff"] and raw_depth >= 3),
                }
            )
    with OUT_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["id", "depth_abs_diff_raw", "depth_raw", "depth_validated", "fluff_raw_depth_ge_3"],
        )
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {OUT_PATH}")
    print(f"fluff_and_raw_depth_ge_3={fluff_raw_high}")


if __name__ == "__main__":
    main()
