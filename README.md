# Retail profitability · Tableau and Python

**A 15.4% net margin hid losses on 401 of 1,170 sales lines.** In the East, 27 of 60 phone lines lost money. Those losses totalled $3,136.63. The group still earned $3,383.64 in net profit once profitable lines were included.

[Explore the interactive dashboard](https://wilfried-attessi.github.io/#profitability) · [Version française](https://wilfried-attessi.github.io/fr.html#profitability) · [Web calculations](https://github.com/wilfried-attessi/wilfried-attessi.github.io/blob/main/retail-metrics.js)

## What I would investigate

Review pricing and cost allocation on phones in the East first. Check the underlying invoices before changing prices. The data identify where losses occur, but they cannot establish whether discounts, freight or another cost caused them.

| Full period | Sales lines | Lines at a loss | Loss over $100 | Net margin |
|---|---:|---:|---:|---:|
| All products | 1,170 | 401 (34.3%) | 196 | 15.4% |
| Phones · East | 60 | 27 (45.0%) | 18 | 9.2% |
| Chairs · North | 60 | 20 (33.3%) | 7 | 18.6% |

**Reconciliation note.** The earlier Tableau interpretation of the North / Chairs cell did not reproduce across the full date range. The web edition uses all 60 eligible lines. The tests below check both loss thresholds and the denominator. I also recomputed regional margins using total profit divided by total sales.

## Method

I used Tableau Prep and Tableau Desktop for the original analysis. I rebuilt the monthly groups from the source workbook in Python to check the totals and power a filterable web edition.

- Period runs from January 2022 through **May 15, 2023**. The final month is incomplete.
- Join 500 unique order headers to 1,200 detail rows by order ID. Exclude 46 unmatched headers and 30 detail rows missing profit. One more order then has no usable lines. The remaining **453 orders** generated **$709,361.44 in sales and $109,353.42 in net profit**.
- Count a loss when line profit is below zero. A severe loss is strictly below −$100. Both rates divide by all eligible lines in the same group.
- An order can contain several product groups. Separate monthly region totals preserve distinct order counts when the product filter is cleared.
- The [published aggregates](monthly.json) store money in integer cents. The file contains no names or order, customer or product IDs.

## Run the checks

From this directory, Python 3.10+ can check the published figures and synthetic edge cases without the workbook or any third-party packages.

```sh
python -m unittest -v
```

To rebuild privately with a compatible workbook, run the following commands. The workbook stays local.

```sh
python -m pip install "openpyxl>=3.1,<4"
python prepare.py path/to/workbook.xlsx -o rebuilt.json
```

The **Orders** sheet needs `Order_ID`, `Order_Date` and `Region`. The **Details** sheet needs `Order_ID`, `Sub_Category`, `Sales` and `Profit`. Duplicate order IDs and orphan detail records stop the build.
