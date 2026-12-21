from sut.transfer import Account, settle_both_ways


def test_settle_both_ways_keeps_total():
    a, b = Account("a", 100), Account("b", 100)
    settle_both_ways(a, b, 10)
    assert a.balance + b.balance == 200
