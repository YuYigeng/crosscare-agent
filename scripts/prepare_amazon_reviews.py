#!/usr/bin/env python3
import argparse
import gzip
import json
import urllib.request
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Stream a bounded Amazon Reviews'23 category sample.")
    parser.add_argument("--url", required=True, help="Direct .jsonl.gz review-category URL from the McAuley Lab site")
    parser.add_argument("--output", type=Path, default=Path("data/processed/amazon_reviews_50000.jsonl"))
    parser.add_argument("--limit", type=int, default=50000)
    args = parser.parse_args()

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(args.url) as response, gzip.GzipFile(fileobj=response) as archive, args.output.open("w", encoding="utf-8") as output:
        for index, raw_line in enumerate(archive):
            if index >= args.limit:
                break
            row = json.loads(raw_line)
            selected = {
                "rating": row.get("rating"),
                "title": row.get("title"),
                "text": row.get("text"),
                "parent_asin": row.get("parent_asin"),
                "verified_purchase": row.get("verified_purchase"),
                "timestamp": row.get("timestamp"),
                "source": "Amazon Reviews'23 / McAuley Lab",
            }
            output.write(json.dumps(selected, ensure_ascii=False) + "\n")
    print(f"wrote up to {args.limit} reviews to {args.output}")


if __name__ == "__main__":
    main()

