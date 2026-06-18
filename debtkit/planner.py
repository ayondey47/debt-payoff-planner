"""Multi-debt payoff simulation.

Each month: interest accrues on every debt, every debt receives at least its
minimum payment, and any remaining budget is thrown at the single target debt
chosen by the strategy. When a debt is cleared its freed-up minimum rolls into
the budget (the "snowball" effect) for the rest of the plan.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Dict, List


@dataclass(frozen=True)
class Debt:
    name: str
    balance: float
    apr: float            # annual percentage rate as a decimal, e.g. 0.199
    minimum: float        # required minimum monthly payment

    def __post_init__(self) -> None:
        if self.balance < 0:
            raise ValueError("balance cannot be negative")
        if self.apr < 0:
            raise ValueError("apr cannot be negative")
        if self.minimum <= 0:
            raise ValueError("minimum must be positive")


@dataclass
class PayoffResult:
    strategy: str
    months: int
    total_interest: float
    total_paid: float
    order: List[str] = field(default_factory=list)  # order debts were cleared


_STRATEGIES: Dict[str, Callable[[Debt], float]] = {
    # Sort key for the *target* debt: snowball = smallest balance, avalanche =
    # highest APR (negated so it sorts first).
    "snowball": lambda d: d.balance,
    "avalanche": lambda d: -d.apr,
}


def simulate(
    debts: List[Debt],
    extra_payment: float = 0.0,
    strategy: str = "avalanche",
    *,
    max_months: int = 1200,
) -> PayoffResult:
    """Simulate paying off *debts* with *extra_payment* above the minimums.

    Returns a ``PayoffResult``. Raises ``ValueError`` if the minimum payments
    can't keep pace with interest (the balance never falls).
    """
    if strategy not in _STRATEGIES:
        raise ValueError(f"unknown strategy: {strategy!r}")
    if not debts:
        return PayoffResult(strategy, 0, 0.0, 0.0, [])
    if extra_payment < 0:
        raise ValueError("extra_payment cannot be negative")

    key = _STRATEGIES[strategy]
    # Mutable balances keyed by name; debt metadata stays immutable.
    balances = {d.name: d.balance for d in debts}
    by_name = {d.name: d for d in debts}
    total_interest = 0.0
    total_paid = 0.0
    cleared: List[str] = []
    base_budget = sum(d.minimum for d in debts) + extra_payment

    for month in range(1, max_months + 1):
        active = [n for n in balances if balances[n] > 1e-9]
        if not active:
            break

        # 1) Accrue interest.
        for n in active:
            interest = balances[n] * by_name[n].apr / 12.0
            balances[n] += interest
            total_interest += interest

        # 2) Available budget (freed minimums of cleared debts stay in the pot).
        budget = base_budget

        # 3) Pay minimums on every active debt.
        for n in active:
            pay = min(by_name[n].minimum, balances[n])
            balances[n] -= pay
            budget -= pay
            total_paid += pay

        # 4) Throw the rest at the single target, then cascade overflow.
        targets = sorted(
            [n for n in active if balances[n] > 1e-9], key=lambda n: key(by_name[n])
        )
        for n in targets:
            if budget <= 1e-9:
                break
            pay = min(budget, balances[n])
            balances[n] -= pay
            budget -= pay
            total_paid += pay

        # 5) Record any newly cleared debts.
        for n in active:
            if balances[n] <= 1e-9 and n not in cleared:
                balances[n] = 0.0
                cleared.append(n)

        if all(balances[n] <= 1e-9 for n in balances):
            return PayoffResult(strategy, month, round(total_interest, 2),
                                round(total_paid, 2), cleared)

    raise ValueError(
        "debts not paid off within max_months — minimum payments may be too low "
        "to cover interest"
    )


def compare(debts: List[Debt], extra_payment: float = 0.0) -> Dict[str, PayoffResult]:
    """Run both strategies and return ``{strategy: PayoffResult}``."""
    return {s: simulate(debts, extra_payment, s) for s in _STRATEGIES}
