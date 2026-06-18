"""debtkit — dependency-free debt payoff planner.

Simulates paying down multiple debts under the **snowball** (smallest balance
first) and **avalanche** (highest APR first) strategies, reporting months to
debt-free and total interest paid.
"""
from .planner import Debt, PayoffResult, simulate, compare

__all__ = ["Debt", "PayoffResult", "simulate", "compare"]
