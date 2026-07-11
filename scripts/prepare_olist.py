#!/usr/bin/env python3
import argparse
import csv
import hashlib
import json
import random
import zipfile
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path


def read_csv(archive: zipfile.ZipFile, filename: str):
    with archive.open(filename) as raw:
        text = (line.decode("utf-8-sig") for line in raw)
        yield from csv.DictReader(text)


def anonymous_id(value: str, prefix: str) -> str:
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()[:12]
    return f"{prefix}_{digest}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a small reproducible CrossCare sample from the Olist public dataset.")
    parser.add_argument("--zip", dest="zip_path", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--stats", required=True, type=Path)
    parser.add_argument("--limit", type=int, default=500)
    parser.add_argument("--reference-date", default="2026-07-01")
    args = parser.parse_args()

    reference_date = date.fromisoformat(args.reference_date)
    rng = random.Random(20260710)

    with zipfile.ZipFile(args.zip_path) as archive:
        customers = {row["customer_id"]: row for row in read_csv(archive, "olist_customers_dataset.csv")}
        translations = {
            row["product_category_name"]: row["product_category_name_english"]
            for row in read_csv(archive, "product_category_name_translation.csv")
        }
        products = {row["product_id"]: row for row in read_csv(archive, "olist_products_dataset.csv")}

        payments = defaultdict(float)
        for row in read_csv(archive, "olist_order_payments_dataset.csv"):
            payments[row["order_id"]] += float(row["payment_value"] or 0)

        items = defaultdict(list)
        for row in read_csv(archive, "olist_order_items_dataset.csv"):
            items[row["order_id"]].append(row)

        all_orders = list(read_csv(archive, "olist_orders_dataset.csv"))
        eligible = [row for row in all_orders if row["order_status"] in {"delivered", "shipped", "canceled"} and items[row["order_id"]]]
        rng.shuffle(eligible)
        selected = eligible[: args.limit]

    output = []
    status_counts = defaultdict(int)
    category_counts = defaultdict(int)

    for index, row in enumerate(selected):
        status = row["order_status"]
        status_counts[status] += 1
        if status == "delivered":
            delivered_at = reference_date - timedelta(days=index % 15)
            purchase_date = delivered_at - timedelta(days=5 + index % 18)
            estimated_delivery = purchase_date + timedelta(days=18)
            shipment_status = "delivered"
            last_event = "Package delivered to the anonymized customer"
        elif status == "shipped":
            delivered_at = None
            purchase_date = reference_date - timedelta(days=3 + index % 8)
            estimated_delivery = reference_date + timedelta(days=2 + index % 6)
            shipment_status = "in_transit"
            last_event = "Package departed the sorting center"
        else:
            delivered_at = None
            purchase_date = reference_date - timedelta(days=1 + index % 20)
            estimated_delivery = purchase_date + timedelta(days=18)
            shipment_status = "canceled"
            last_event = "Shipment canceled before carrier handoff"

        customer = customers[row["customer_id"]]
        order_items = []
        for item in items[row["order_id"]]:
            product = products.get(item["product_id"], {})
            raw_category = product.get("product_category_name") or "unknown"
            category = translations.get(raw_category, raw_category)
            category_counts[category] += 1
            order_items.append(
                {
                    "product_id": anonymous_id(item["product_id"], "prd"),
                    "title": f"Demo {category.replace('_', ' ').title()} Product",
                    "category": category,
                    "quantity": 1,
                    "unit_price": round(float(item["price"] or 0), 2),
                }
            )

        external_order_id = f"CC-{index + 1:06d}"
        output.append(
            {
                "order_id": external_order_id,
                "customer_id": anonymous_id(row["customer_id"], "cus"),
                "region": customer.get("customer_state", "unknown"),
                "status": status,
                "purchase_date": purchase_date.isoformat(),
                "delivered_at": delivered_at.isoformat() if delivered_at else None,
                "estimated_delivery": estimated_delivery.isoformat(),
                "total_amount": round(payments[row["order_id"]], 2),
                "currency": "CNY",
                "items": order_items,
                "shipment": {
                    "tracking_id": f"TRK-{index + 1:08d}",
                    "status": shipment_status,
                    "carrier": "CrossCare Demo Logistics",
                    "last_event": last_event,
                    "updated_at": datetime.combine(reference_date, datetime.min.time()).isoformat(),
                },
            }
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    args.stats.write_text(
        json.dumps(
            {
                "source": "https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce",
                "source_rows": len(all_orders),
                "sample_orders": len(output),
                "status_counts": dict(sorted(status_counts.items())),
                "top_categories": sorted(category_counts.items(), key=lambda item: item[1], reverse=True)[:10],
                "anonymized": True,
                "reference_date": args.reference_date,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"wrote {len(output)} orders to {args.output}")


if __name__ == "__main__":
    main()
