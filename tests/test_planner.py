import pytest

from debtkit import Debt, simulate, compare


def test_single_debt_no_interest():
    # $1000 at 0% APR, $100 min, no extra => 10 months, no interest.
    d = [Debt("loan", 1000, 0.0, 100)]
    r = simulate(d, extra_payment=0, strategy="avalanche")
    assert r.months == 10
    assert r.total_interest == pytest.approx(0.0)
    assert r.total_paid == pytest.approx(1000.0)
    assert r.order == ["loan"]


def test_interest_accrues():
    d = [Debt("card", 1000, 0.12, 100)]  # 1%/month
    r = simulate(d, strategy="avalanche")
    assert r.total_interest > 0
    assert r.total_paid == pytest.approx(1000 + r.total_interest, abs=0.01)


def test_extra_payment_shortens_payoff():
    d = [Debt("card", 5000, 0.18, 100)]
    slow = simulate(d, extra_payment=0)
    fast = simulate(d, extra_payment=300)
    assert fast.months < slow.months
    assert fast.total_interest < slow.total_interest


def test_avalanche_targets_highest_apr():
    debts = [
        Debt("low_apr_big", 5000, 0.05, 100),
        Debt("high_apr_small", 2000, 0.25, 50),
    ]
    r = simulate(debts, extra_payment=500, strategy="avalanche")
    # Highest APR should be cleared first.
    assert r.order[0] == "high_apr_small"


def test_snowball_targets_smallest_balance():
    debts = [
        Debt("big", 8000, 0.20, 150),
        Debt("small", 1000, 0.10, 50),
    ]
    r = simulate(debts, extra_payment=300, strategy="snowball")
    assert r.order[0] == "small"


def test_avalanche_pays_less_interest_than_snowball():
    debts = [
        Debt("A", 5000, 0.24, 100),   # high APR, large
        Debt("B", 1000, 0.06, 40),    # low APR, small
    ]
    results = compare(debts, extra_payment=200)
    assert results["avalanche"].total_interest <= results["snowball"].total_interest


def test_freed_minimum_rolls_over():
    # Two debts; once the small one clears, its $50 min should accelerate the
    # other. Both must be paid off (order has both names).
    debts = [Debt("A", 600, 0.0, 50), Debt("B", 2000, 0.0, 50)]
    r = simulate(debts, extra_payment=0, strategy="snowball")
    assert set(r.order) == {"A", "B"}
    assert r.order[0] == "A"  # smaller cleared first


def test_unpayable_debt_raises():
    # Minimum below monthly interest => never pays off.
    d = [Debt("trap", 10000, 0.30, 50)]  # interest ~$250/mo > $50 min
    with pytest.raises(ValueError):
        simulate(d, extra_payment=0)


def test_empty_debts():
    r = simulate([], strategy="avalanche")
    assert r.months == 0
    assert r.total_interest == 0.0


def test_unknown_strategy():
    with pytest.raises(ValueError):
        simulate([Debt("a", 100, 0.0, 10)], strategy="lottery")


def test_negative_extra_rejected():
    with pytest.raises(ValueError):
        simulate([Debt("a", 100, 0.0, 10)], extra_payment=-50)


@pytest.mark.parametrize("bad", [
    dict(balance=-1),
    dict(apr=-0.01),
    dict(minimum=0),
])
def test_invalid_debt(bad):
    kwargs = dict(name="x", balance=100, apr=0.1, minimum=10)
    kwargs.update(bad)
    with pytest.raises(ValueError):
        Debt(**kwargs)


def test_compare_returns_both():
    debts = [Debt("A", 2000, 0.2, 50), Debt("B", 3000, 0.1, 60)]
    results = compare(debts, 100)
    assert set(results) == {"snowball", "avalanche"}
