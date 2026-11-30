---
name: uzbekistan-tax-pack
description: Use for any Uzbekistan tax or statutory question alongside IFRS work — VAT (QQS), profit tax, turnover tax, personal income tax (JShDS), social tax, property and land tax, tax regimes for LLCs, sole traders (YaTT) and self-employed, IFRS-to-tax bridge, deferred tax, and mapping IFRS accounts to the national chart of accounts (BHMS/NSBU 21). Trigger on "soliq", "QQS", "НДС", "aylanma solig'i", "foyda solig'i", "JShDS", "ijtimoiy soliq", "soliq.uz", "BHMS", "НСБУ", "1C".
---

# Uzbekistan tax & statutory pack

IFRS governs the financial statements; the **Tax Code of the Republic of Uzbekistan**
(Soliq kodeksi) governs taxes. Keep them separate and reconcile the two.

## Step 1 — Identify the taxpayer profile
Ask (or infer from documents):
1. Legal form: LLC/JSC (yuridik shaxs), sole trader (YaTT), self-employed, budget organisation, NGO.
2. Tax regime: **general** (VAT + profit tax) or **turnover tax** (aylanmadan olinadigan soliq).
3. Annual turnover (thresholds drive the regime) and activity (retail, catering, IT Park resident, SEZ, agriculture, export).
4. Reporting year — rates change by Budget Law each year.

## Step 2 — Load current rates
Read `references/rates.md`. It records the rates and the date they were checked.
**If the reporting period is later than the "checked" date, or the user's question
depends on an exact threshold, verify against official sources** (soliq.uz, lex.uz,
mf.uz) or a reputable local source before giving a final number. Never present a
remembered rate as current without that check.

## Step 3 — Compute
- Do all arithmetic in code (Python), not by hand. Show the base, rate and result.
- VAT: output VAT on taxable turnover − input VAT supported by e-invoices (ESF) = payable / refundable.
- Profit tax: IFRS profit before tax → permanent and temporary differences → taxable profit × rate.
- Payroll taxes: see the `payroll-accounting` skill.

## Step 4 — IFRS ↔ tax bridge (IAS 12)
Produce a reconciliation table:

| Line | IFRS amount | Adjustment | Tax base | Temporary / permanent |
|---|---|---|---|---|

Temporary differences → deferred tax (use `deferred-tax` skill). Typical sources in Uzbekistan:
depreciation rates (tax maximum rates vs IFRS useful life), provisions and ECL allowances
not deductible until realised, IFRS 16 leases (tax usually treats lease payments as expense),
revaluation of PP&E, FX differences timing.

## Step 5 — Map to the national chart of accounts
Statutory books in Uzbekistan use the chart of accounts under **BHMS (NSBU) No. 21**.
Use `references/nsbu21-mapping.md` to map IFRS lines to statutory account codes, e.g. when
the user exports from 1C or must file statutory forms alongside IFRS statements.

## Output
- Tax computation with base, rate, amount, filing period and deadline (if known and verified).
- Journal entries for tax accruals (e.g. Dr Income tax expense / Cr Profit tax payable).
- List of assumptions and items to confirm with a licensed tax consultant.

## Guardrails
- You are not a licensed tax consultant. Say so for binding conclusions, penalties or disputes.
- State the source and date for every rate you use.
- Special regimes (IT Park, SEZ, export, agriculture zero-rate) have conditions — check them before applying.
