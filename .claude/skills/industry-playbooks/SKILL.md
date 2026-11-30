---
name: industry-playbooks
description: Use at the start of any engagement to adapt the accounting to the client's industry — retail, wholesale and distribution, import/export trade, manufacturing, construction, IT and SaaS, e-commerce and marketplaces, logistics and transport, hospitality and restaurants, healthcare, education, agriculture, real estate, professional services, fintech, NGOs, startups. Gives the key IFRS issues, chart-of-accounts focus, KPIs and which skills to load for each sector.
---

# Industry playbooks

First identify the industry (ask if unclear — one business can mix several). Then apply the
playbook: key risks, IFRS standards, accounts to watch, KPIs, and the skills to load.

## Sectors with a dedicated pack — load it
| Industry | Load |
|---|---|
| Retail, shops, POS | `retail-and-pos-accounting-pack`, `pos-and-cash-drawer-management`, `inventory-costing` |
| Restaurants, cafés, hotels | `hospitality-and-restaurant-pack`, `inventory-costing` |
| Clinics, pharmacies, healthcare | `clinic-and-healthcare-accounting-pack` |
| Schools, training centres | `school-and-education-accounting-pack` |
| Agriculture, farms, cooperatives | `agribusiness-and-cooperative-pack`, `ias-agriculture`, `ias-government-grants` |
| Real estate, rentals, developers | `real-estate-and-property-pack`, `ifrs-investment-property-ias40`, `lease-accounting` |
| Construction contractors | `construction-contract-accounting`, `earned-value-mgmt`, `revenue-recognition` |
| Consulting, law, agencies | `professional-services-time-and-materials`, `project-and-contract-accounting` |
| Fintech, payments, crypto | `fintech-and-payments-pack`, `crypto-accounting`, `ifrs-financial-instruments` |
| NGOs, foundations | `ngo-and-fund-accounting` |
| Public sector | `ipsas-public-sector-overlay` |

## Sectors covered here

### Manufacturing
- **IFRS**: IAS 2 cost of conversion (direct materials, labour, fixed overhead absorbed at
  normal capacity — unabsorbed overhead expensed), IAS 16 componentisation of machinery,
  IAS 36 impairment of idle plant, IAS 37 warranty provisions.
- **Accounts**: raw materials, WIP, finished goods, production overhead pool, scrap.
- **KPIs**: gross margin by product, cost per unit, capacity utilisation, scrap %, inventory turnover.
- **Load**: `cost-accounting-methods`, `inventory-costing`, `product-profitability`, `cvp-breakeven`, `fixed-asset-accounting`.

### Wholesale & distribution
- **IFRS**: IFRS 15 volume rebates and returns (variable consideration, refund liability),
  principal vs agent, IAS 2 NRV for slow-moving stock, IFRS 9 ECL on dealer receivables.
- **KPIs**: DSO, DIO, DPO, cash conversion cycle, margin by customer.
- **Load**: `pricing-discounts-rebates-and-refunds`, `accounts-receivable-and-credit-management`, `working-capital-analysis`, `inventory-costing`.

### Import / export trade
- **IFRS**: IAS 21 — record at spot rate on transaction date, revalue monetary items at
  closing rate; IAS 2 landed cost (purchase price + customs duties + non-recoverable taxes +
  freight + insurance); Incoterms decide when control transfers (IFRS 15 / IAS 2 goods in transit).
- **Tax**: import VAT, customs; export zero-rating — see `uzbekistan-tax-pack`.
- **Load**: `functional-and-presentation-currency`, `fx-management-and-hedging`, `inventory-costing`.

### IT, software & SaaS
- **IFRS**: IFRS 15 — licence vs SaaS (right to access → over time), implementation services
  (distinct or not), multi-element contracts, contract costs (capitalise incremental costs of
  obtaining a contract); IAS 38 — capitalise development only when all six criteria are met.
- **Tax**: check IT Park resident regime conditions.
- **KPIs**: MRR/ARR, churn, CAC, LTV, deferred revenue roll-forward.
- **Load**: `revenue-recognition`, `ifrs-intangible-assets-ias38`, `ifrs-share-based-payment-ifrs2`.

### E-commerce & marketplaces
- **IFRS**: principal vs agent (marketplace commission → net revenue), returns and refund
  liability, loyalty points (separate performance obligation), payment-provider clearing accounts.
- **Accounts**: clearing accounts per payment provider/marketplace — reconcile daily.
- **KPIs**: AOV, return rate, contribution margin per order, fulfilment cost %.
- **Load**: `revenue-recognition`, `automated-reconciliation`, `inventory-costing`, `pricing-discounts-rebates-and-refunds`.

### Logistics & transport
- **IFRS**: IFRS 16 for leased trucks/warehouses, IAS 16 components (engines, tyres) and
  major overhauls, IFRS 15 revenue over time for in-transit shipments, fuel cost tracking.
- **KPIs**: cost per km/tonne-km, fleet utilisation, empty-run %, revenue per vehicle.
- **Load**: `lease-accounting`, `fixed-asset-accounting`, `revenue-recognition`, `management-accounting-dimensions`.

### Startups & small businesses
- Keep it simple: cash vs accrual decision, chart of accounts, monthly close, burn and runway.
- Consider **IFRS for SMEs** if no public accountability (`ifrs-for-smes-equivalents`).
- **Load**: `chart-of-accounts-design-and-governance`, `source-document-bookkeeping`, `month-end-and-year-end-close-playbook`, `budget-forecast`, `treasury-management`.

## Every industry — baseline
Chart of accounts → source-document bookkeeping → bank reconciliation → payroll → month-end
close → financial statements → tax computation. Always add `uzbekistan-tax-pack` (or the
relevant country rules) for local tax.
