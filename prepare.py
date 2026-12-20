"""Build the dashboard's monthly aggregates from the original Excel workbook.

Only aggregate metrics leave this process. All money fields use integer cents.
"""
import argparse
from collections import defaultdict
from datetime import date
from decimal import Decimal
import json
from pathlib import Path


def cents(value):
    amount = Decimal(str(value)) * 100
    if not amount.is_finite() or amount != amount.to_integral_value():
        raise ValueError("Expected a monetary value with at most two decimals")
    return int(amount)


def aggregate(orders, details):
    by_id = {}
    for order_id, when, region in orders:
        if order_id is None or not isinstance(when, date) or not region:
            raise ValueError("Incomplete order")
        if order_id in by_id:
            raise ValueError("Duplicate order ID would multiply order lines")
        by_id[order_id] = (when.strftime("%Y-%m"), region)
    rows = defaultdict(lambda: [0]*6)
    distinct = defaultdict(set)
    matched = set()
    missing = 0
    for order_id, product, sales, profit in details:
        if order_id not in by_id or not product:
            raise ValueError("Unknown order or missing product group")
        matched.add(order_id)
        if profit is None:
            missing += 1
            continue
        period, region = by_id[order_id]
        key = period, region, product
        revenue, net = cents(sales), cents(profit)
        for i, value in enumerate((1, revenue, net, net < 0, net < -10000, max(0, -net))):
            rows[key][i] += value
        distinct[key].add(order_id)
        # Each order has exactly one month and region, but may span products.
        distinct[period, region, None].add(order_id)
    return {
        "fields": ["month","region","product","lines","sales","profit","losses","severe","lossDollars","orders"],
        "rows": [[*key, *values, len(distinct[key])] for key, values in sorted(rows.items())],
        "orderCounts": sorted([m, r, len(ids)] for (m, r, p), ids in distinct.items() if p is None),
        "excluded": {"ordersWithoutDetails": len(by_id)-len(matched), "missingProfit": missing},
    }


def records(sheet, columns):
    it = iter(sheet.values)
    header = next(it)
    indices = [header.index(c) for c in columns]
    for row in it:
        if any(v is not None for v in row):
            yield tuple(row[i] for i in indices)


def build(source):
    from openpyxl import load_workbook
    book = load_workbook(source, read_only=True, data_only=True)
    try:
        return aggregate(records(book["Orders"], ["Order_ID","Order_Date","Region"]),
                         records(book["Details"], ["Order_ID","Sub_Category","Sales","Profit"]))
    finally:
        book.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("-o", "--out", type=Path, default=Path("monthly.json"))
    args = parser.parse_args()
    data = build(args.workbook)
    args.out.write_text(json.dumps(data, separators=(",",":"))+"\n", encoding="utf-8")
    print(len(data["rows"]), "monthly groups", data["excluded"])
