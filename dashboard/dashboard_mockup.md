# Dashboard Mockup: Vietnam Retail FP&A Management Pack

## Dashboard Objective

The dashboard should answer one management question: is the company growing profitably and converting that growth into cash?

The design should feel like a monthly business review pack, not a generic analytics dashboard. Each section should connect KPI movement to business implication and management action.

## 1. Executive KPI Cards

Top-row cards:

- Revenue Actual
- Revenue vs Budget %
- Gross Margin %
- Gross Margin vs Budget bps
- EBITDA
- EBITDA Margin %
- Free Cash Flow
- Working Capital

Card behavior:

- Show current month and YTD.
- Show actual, budget, and variance where budget exists.
- Use favorable / unfavorable color coding based on FP&A logic, not only mathematical direction.
- Revenue above budget is favorable only if gross margin and FCF are not deteriorating.
- OPEX ratio and working capital increases should be flagged as unfavorable when they outpace revenue growth.

## 2. Executive Narrative Strip

Purpose:

- Provide a one-line readout for leadership before they inspect visuals.

Example narrative:

> Revenue is ahead of budget, but gross margin and EBITDA are below plan due to lower-margin mix, 2025 OPEX expansion, and inventory-led cash absorption.

## 3. Revenue Trend

Visual:

- Line chart: monthly revenue actual vs budget.
- Optional slicers: year, business line, region.

FP&A readout:

- Identify whether revenue variance is volume-driven, seasonality-driven, or promotion-driven.
- Highlight months where revenue outperformance did not translate into EBITDA improvement.

## 4. P&L Variance Bridge

Visual:

- Waterfall or variance table from Revenue Variance to Gross Profit Variance to OPEX Variance to EBITDA Variance.

Business question:

- Why did EBITDA miss plan despite revenue being above budget?

Required measures:

- Revenue variance
- Gross profit variance
- Gross margin variance bps
- OPEX variance
- EBITDA variance

## 5. Margin by Business Line

Visual:

- Clustered bar chart: actual gross margin vs budget gross margin by business line.
- Add revenue size as label or tooltip.

FP&A readout:

- Consumer Electronics drives scale but dilutes margin.
- Pharmacy / Healthcare has stronger margin quality but smaller scale.
- Grocery is stable but structurally low margin.

Management implication:

- Use segment mix as a capital allocation input, not only a sales performance view.

## 6. Regional Variance Review

Visuals:

- Bar chart: revenue variance by region.
- Matrix: region by business line with revenue variance %, gross margin variance bps, EBITDA margin, and FCF.

Business question:

- Which markets should receive more capital, and which require productivity review before expansion?

Recommended drill path:

- Region -> Business line -> Month -> P&L variance -> Working capital.

## 7. OPEX and Operating Leverage

Visual:

- Monthly OPEX ratio line chart.
- Optional split between run-rate OPEX and expansion OPEX if data is extended.

FP&A readout:

- OPEX ratio expansion means growth is not scaling efficiently.
- Management should distinguish planned growth investment from cost creep.

## 8. Working Capital and Cash Conversion

Visuals:

- Working capital trend line.
- Stacked view of inventory, accounts receivable, and accounts payable.
- KPI cards for DSO proxy, DIO proxy, DPO proxy, and cash conversion cycle proxy.

Business question:

- Is inventory growth supporting sales, or is it absorbing cash faster than sell-through?

Management implication:

- Inventory days and aged stock should be reviewed with category teams before approving more purchases.

## 9. Free Cash Flow Trend

Visual:

- Monthly FCF bar chart with zero line.
- Negative months shown as unfavorable.

FP&A readout:

- Positive EBITDA does not guarantee cash generation.
- FCF weakness should trigger review of inventory, capex, and supplier terms.

## 10. Management Action Panel

Recommended action table:

| Priority | Issue | Evidence | Action | Owner |
|---|---|---|---|---|
| P1 | Margin dilution | Electronics GM below budget | Set promo margin floors and GMROI hurdle | Commercial Finance |
| P1 | Inventory cash drag | WC peak and weak FCF month | Tighten open-to-buy and aged stock review | Supply Chain / FP&A |
| P2 | OPEX pressure | OPEX ratio increased in 2025 | Gate expansion spend by productivity milestones | FP&A / Operations |
| P2 | Regional underperformance | Central Vietnam weakest vs budget | Review store productivity and assortment | Regional Operations |
| P3 | Portfolio mix | Pharmacy has stronger margin | Shift selective growth capital to higher-margin formats | Strategy / Finance |

## 11. Recommended Dashboard Layout

- Page 1: Executive Summary
- Page 2: P&L Performance and Variance
- Page 3: Business Line Profitability
- Page 4: Regional Performance
- Page 5: Working Capital and Cash Flow
- Page 6: Management Actions
