# The Hidden Profitability Problem (Tableau)

A retail business shows a healthy **15.4% profit margin** ($109K profit on $709K sales). Underneath, **1 transaction in 3 loses money**. This project uses Tableau Prep and Tableau Desktop to find where, why, and what to do about it.

**Data:** 1,170 transactions · 179 customers · 17 months (Jan 2022 – May 2023)

## Key findings
| # | Finding | Evidence |
|---|---------|----------|
| 1 | **34.3% of transactions lose money** (401 of 1,170) | KPI with adjustable loss threshold |
| 2 | **North × Chairs: 12 of 12 transactions are heavy losses** (< −$100) | Region × sub-category loss heatmap |
| 3 | **East has the lowest sales ($163K) but the best margin discipline** | Region performance with metric selector |
| 4 | **12% of customers (21 "VIPs") average 10× the profit of casual buyers** | K-means clustering on lifetime value and profit |
| 5 | Losses are **systemic** across all five sub-categories, not one bad product line | Profit distribution box plots |
| 6 | Sales are **stable to growing** (~$50K/month forecast) | Monthly trend + Tableau forecast |

### Recommendations
1. Audit pricing and discounts on Chairs in the North region – 12/12 heavy losses is not random.
2. Study what the East region does differently and replicate it in North and West.
3. Retention play: moving 6 of the 58 Regular customers to VIP behaviour adds about **+$6.3K** profit.

## Approach
- **Data preparation (Tableau Prep):** inner join of Orders (500 rows) and Details (1,200 rows) on `Order_ID`; 46 orphan orders excluded; 19 missing cities set to "Unknown"; 30 rows with missing profit dropped after checking that they were spread evenly across regions and sub-categories; IDs converted to strings, Excel serial dates converted to dates.
- **Calculated fields:** profit ratio, unit price, gain/loss flag, loss severity bands, frequency-based segment, continuous Month-Year axis.
- **LOD expressions:** order profit, customer lifetime value, customer total profit, orders per customer, sub-category benchmark.
- **Interactivity:** three parameters – loss threshold slider, metric selector (Sales / Profit / Profit Ratio / Quantity), and Top N customers.
- **Customer clustering:** Tableau K-means on lifetime value and total profit → Casual (100), Regular (58), VIP (21).
- **Dashboard:** one executive view with insight-driven titles.

One lesson worth noting: Tableau's default Month aggregation merges January 2022 and January 2023, which made sales look like they were falling. Switching to a continuous Month-Year axis reversed the conclusion.

## Tools
Tableau Prep Builder · Tableau Desktop (LOD expressions, parameters, K-means, forecasting)
