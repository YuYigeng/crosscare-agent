import json
from datetime import UTC, date, datetime
from pathlib import Path

from sqlalchemy import select

from app.database import Base, SessionLocal, engine
from app.models import Customer, Order, OrderItem, Product, Shipment


DEFAULT_DATA = Path(__file__).resolve().parents[1] / "data/processed/orders_sample.json"


def parse_date(value: str | None) -> date | None:
    return date.fromisoformat(value) if value else None


def parse_datetime(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    return parsed.replace(tzinfo=UTC) if parsed.tzinfo is None else parsed


def seed_database(data_path: Path = DEFAULT_DATA) -> int:
    if not data_path.exists():
        raise FileNotFoundError(f"seed data not found: {data_path}")

    Base.metadata.create_all(bind=engine)
    rows = json.loads(data_path.read_text(encoding="utf-8"))
    inserted = 0

    with SessionLocal() as database:
        for row in rows:
            existing = database.scalar(select(Order).where(Order.external_id == row["order_id"]))
            if existing:
                continue

            customer = database.scalar(select(Customer).where(Customer.external_id == row["customer_id"]))
            if customer is None:
                customer = Customer(external_id=row["customer_id"], region=row.get("region", "unknown"))
                database.add(customer)
                database.flush()

            order = Order(
                external_id=row["order_id"],
                customer_id=customer.id,
                status=row["status"],
                purchase_date=parse_date(row["purchase_date"]),
                delivered_at=parse_date(row.get("delivered_at")),
                estimated_delivery=parse_date(row.get("estimated_delivery")),
                total_amount=row["total_amount"],
                currency=row.get("currency", "CNY"),
            )
            database.add(order)
            database.flush()

            for item in row.get("items", []):
                product = database.scalar(select(Product).where(Product.external_id == item["product_id"]))
                if product is None:
                    product = Product(
                        external_id=item["product_id"],
                        title=item["title"],
                        category=item.get("category", "unknown"),
                        description=item.get("description", "Public-data simulation product"),
                    )
                    database.add(product)
                    database.flush()
                database.add(
                    OrderItem(
                        order_id=order.id,
                        product_id=product.id,
                        quantity=item.get("quantity", 1),
                        unit_price=item.get("unit_price", 0),
                    )
                )

            shipment = row.get("shipment")
            if shipment:
                database.add(
                    Shipment(
                        tracking_id=shipment["tracking_id"],
                        order_id=order.id,
                        status=shipment["status"],
                        carrier=shipment.get("carrier", "Demo Logistics"),
                        last_event=shipment.get("last_event", ""),
                        updated_at=parse_datetime(shipment["updated_at"]),
                    )
                )
            inserted += 1

        database.commit()
    return inserted


if __name__ == "__main__":
    count = seed_database()
    print(f"seeded {count} orders")
