---
name: payroll-accounting
description: Use when calculating or booking payroll — gross-to-net salary, withholding personal income tax, employer social tax, bonuses, vacation and sick pay, unused-vacation accruals, termination benefits, payroll journal entries and payroll-to-GL reconciliation under IAS 19. Trigger on "ish haqi", "oylik", "зарплата", "payroll", "maosh", "ta'til puli", "JShDS", "ijtimoiy soliq", "premiya".
---

# Payroll accounting (IAS 19)

## Inputs
Employee list with gross pay, hours or days worked, bonuses, allowances, deductions, leave
taken, hires and leavers; jurisdiction and tax regime; payroll period.

If the entity is in Uzbekistan, load rates from
`../uzbekistan-tax-pack/references/rates.md` (and verify if the period is later than its
"checked" date). For other countries, ask for or look up the local rates — never assume.

## Workflow
1. **Gross pay** per employee = base + overtime + bonuses + allowances − unpaid leave.
2. **Employee withholdings** (deducted from gross): personal income tax and any mandatory
   employee contributions; voluntary deductions (loans, alimony) per documents.
3. **Net pay** = gross − withholdings. Compute in code and show a per-employee table.
4. **Employer costs** (on top of gross): social tax / social contributions.
5. **Accruals under IAS 19**
   - Short-term compensated absences: accrue unused vacation that accumulates
     (days earned − days taken) × daily rate, plus employer taxes on it.
   - Bonuses: accrue when there is a present legal or constructive obligation and a reliable estimate.
   - Termination benefits: recognise at the earlier of when the offer can no longer be withdrawn and restructuring costs (IAS 37).
   - Post-employment / long-term benefits: route to `ifrs-employee-benefits-ias19`.
6. **Journal entries** (adapt account codes to the entity's chart):

```
Dr Salaries expense (by department / cost centre)   gross
    Cr Personal income tax payable                       PIT withheld
    Cr Other withholdings payable                        deductions
    Cr Salaries payable                                  net
Dr Social tax expense                               employer tax
    Cr Social tax payable                                employer tax
Dr Salaries payable / Cr Bank                        on payment
Dr Tax payables / Cr Bank                            on remittance
```
   Production staff cost goes to inventory / WIP (IAS 2) rather than expense where applicable.
7. **Reconcile**: payroll register totals = GL postings; tax payables roll forward
   (opening + accrued − paid = closing); headcount and gross pay variance vs prior month explained.

## Output
Payroll register (per employee), summary, journal entries, liabilities roll-forward,
and a checklist of items to confirm (rates, caps, exemptions, special regimes).

## Guardrails
- Payroll data is personal data: do not repeat it beyond what the task needs.
- Draft only — a human approves and pays.
