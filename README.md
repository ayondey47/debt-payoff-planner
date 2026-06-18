# Debt Payoff Planner

[![tests](https://github.com/ayondey47/debt-payoff-planner/actions/workflows/tests.yml/badge.svg)](https://github.com/ayondey47/debt-payoff-planner/actions/workflows/tests.yml)

A dependency-free planner that simulates paying down multiple debts under the
two popular strategies — **snowball** (smallest balance first) and **avalanche**
(highest APR first) — and reports months to debt-free, total interest paid, and
the order debts are cleared. It models the real "snowball" effect: a cleared
debt's freed-up minimum rolls into the budget for the rest of the plan.

## Install

Python 3.10+ standard library only.

```bash
git clone https://github.com/ayondey47/debt-payoff-planner.git
cd debt-payoff-planner
```

## Usage

Each debt is `name:balance:apr%:minimum`. Add an extra monthly payment to throw
at the target debt:

```bash
python cli.py --extra 200 Card_A:5000:19.99:100 Card_B:1200:24.99:35 Loan:8000:7.5:150
```

```
3 debts, $14,200.00 total, $200/mo extra

Snowball     41 months (3.4 yrs)  interest $ 3,110.42  order: Card_B -> Card_A -> Loan
Avalanche    40 months (3.3 yrs)  interest $ 2,980.18  order: Card_B -> Card_A -> Loan

Avalanche saves $130.24 in interest.
```

Or read debts from a CSV with columns `name,balance,apr,minimum`:

```bash
python cli.py --csv debts.csv --extra 300
```

## Library use

```python
from debtkit import Debt, simulate, compare

debts = [Debt("Card A", 5000, 0.1999, 100), Debt("Loan", 8000, 0.075, 150)]
r = simulate(debts, extra_payment=200, strategy="avalanche")
r.months, r.total_interest, r.order

compare(debts, extra_payment=200)   # {'snowball': ..., 'avalanche': ...}
```

`simulate` raises `ValueError` if the minimum payments can't cover the monthly
interest (the balance would never fall). APRs are decimals in the library
(`0.1999`); the CLI takes them as percentages.

## Tests

```bash
python -m pytest
```

15 tests cover the zero-interest base case, interest accrual, extra payments
shortening payoff, avalanche targeting the highest APR and snowball the smallest
balance, avalanche paying ≤ snowball interest, the freed-minimum rollover, and
the unpayable-debt guard.

## License

MIT — see [LICENSE](LICENSE).
