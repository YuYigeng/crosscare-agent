#!/usr/bin/env python3
import argparse
import csv
import random
import urllib.request
from pathlib import Path


SOURCE_URL = "https://huggingface.co/datasets/bitext/Bitext-retail-ecommerce-llm-chatbot-training-dataset/resolve/main/bitext-retail-ecommerce-llm-chatbot-training-dataset.csv?download=true"


def main() -> None:
    parser = argparse.ArgumentParser(description="Download and sample the CDLA-Sharing-1.0 Bitext ecommerce dataset.")
    parser.add_argument("--input", type=Path)
    parser.add_argument("--download-to", type=Path, default=Path("data/downloads/bitext_ecommerce.csv"))
    parser.add_argument("--output", type=Path, default=Path("data/processed/bitext_eval_600.csv"))
    parser.add_argument("--limit", type=int, default=600)
    args = parser.parse_args()

    source = args.input or args.download_to
    if args.input is None and not source.exists():
        source.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(SOURCE_URL, source)

    with source.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    rng = random.Random(20260710)
    rng.shuffle(rows)
    sample = rows[: args.limit]

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["instruction", "intent", "category", "tags", "response", "source"])
        writer.writeheader()
        for row in sample:
            writer.writerow(
                {
                    "instruction": row["instruction"],
                    "intent": row["intent"],
                    "category": row["category"],
                    "tags": row.get("tags", ""),
                    "response": row.get("response", ""),
                    "source": SOURCE_URL,
                }
            )
    print(f"wrote {len(sample)} Bitext rows to {args.output}")


if __name__ == "__main__":
    main()

