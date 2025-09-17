#!/usr/bin/env python3
"""Generate sample queue payloads for the SambaPOS URA mock portal.

Running this script creates/updates queue.json files inside the data folder.
Each queue file contains lightweight records that the dashboard consumes.
"""
from __future__ import annotations

import argparse
import json
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
STATUSES = ("pending", "sent", "failed")

CUSTOMER_NAMES = [
    "Acme Ltd",
    "Sunrise Market",
    "Downtown Cafe",
    "Northwind Traders",
    "Contoso Retail",
    "Litware Imports",
    "Adventure Works",
]

INVOICE_PREFIXES = ["PND", "SNT", "FLD", "SBP"]
DESCRIPTORS = {
    "pending": "Awaiting URA confirmation",
    "sent": "Dispatched to URA",
    "failed": "Requires manual review",
}


def build_item(status: str, idx: int) -> dict[str, str]:
    """Return a deterministic-ish queue item for repeatability."""
    now = datetime.utcnow()
    timestamp = now - timedelta(minutes=random.randint(1, 180))
    return {
        "id": f"{status.upper()}-{idx:04d}",
        "title": f"Invoice {random.choice(INVOICE_PREFIXES)}-{1000 + idx}",
        "customer": random.choice(CUSTOMER_NAMES),
        "description": DESCRIPTORS.get(status, "Queue update"),
        "updated_at": timestamp.strftime("%Y-%m-%d %H:%M UTC"),
    }


def generate_status(status: str, count: int) -> list[dict[str, str]]:
    return [build_item(status, idx) for idx in range(1, count + 1)]


def write_queue(status: str, payload: Iterable[dict[str, str]]) -> None:
    target = DATA_DIR / status / "queue.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8") as fh:
        json.dump(list(payload), fh, indent=2)
        fh.write("\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "-c",
        "--count",
        type=int,
        default=5,
        help="Number of records to create per status (default: 5)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Optional random seed for reproducible output",
    )
    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)

    for status in STATUSES:
        payload = generate_status(status, args.count)
        write_queue(status, payload)

    print("Queue files written to", DATA_DIR)


if __name__ == "__main__":
    main()
