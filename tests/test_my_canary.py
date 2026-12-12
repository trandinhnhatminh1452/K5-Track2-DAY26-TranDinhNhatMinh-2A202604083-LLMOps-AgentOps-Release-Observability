import pytest

from lab.canary import StickyRouter
from lab.drift import drift_level, psi


def sessions(router, low, high, n=200):
    """session_id có bucket trong [low, high)."""
    return [s for s in (f"s{i}" for i in range(n)) if low <= router.bucket(s) < high]


def test_percent_change_does_not_move_open_session():
    # Một ticket đang mở không được đổi bundle khi tăng 5% -> 25% -> 100% hay giảm về 0.
    r = StickyRouter()
    stable_first = sessions(r, 5, 25)[0]     # stable ở 5%, sẽ nằm trong 25% nếu bốc thăm lại
    canary_first = sessions(r, 0, 5)[0]      # canary ở 5%, sẽ rơi khỏi canary nếu về 0%
    r.set_percent(5)
    assert r.assign(stable_first) == "stable" and r.assign(canary_first) == "canary"
    for pct in (25, 100, 0):
        r.set_percent(pct)
        assert r.assign(stable_first) == "stable"
        assert r.assign(canary_first) == "canary"


def test_new_session_follows_current_percent():
    r = StickyRouter()
    s = sessions(r, 5, 25)[0]
    r.set_percent(5)
    assert r.assign(s) == "stable"
    r.end_session(s)                          # ticket đóng, session cùng id mở lại là session mới
    r.set_percent(25)
    assert r.assign(s) == "canary"


def test_abort_returns_sorted_canary_sessions_and_routes_new_to_stable():
    r = StickyRouter()
    r.set_percent(50)
    ids = [f"s{i}" for i in range(40)]
    cohort = {s: r.assign(s) for s in ids}
    expected = sorted(s for s, c in cohort.items() if c == "canary")
    assert expected, "cần ít nhất một session canary để test có nghĩa"
    assert r.abort() == expected
    assert r.canary_percent == 0 and r.aborted
    assert {s: r.assign(s) for s in ids} == cohort          # session cũ vẫn giữ cohort (đang drain)
    new_canary_bucket = sessions(r, 0, 50)[-1]
    r.end_session(new_canary_bucket)
    assert r.assign(new_canary_bucket) == "stable"          # session mới sau abort luôn stable
    r.set_percent(100)
    assert r.assign("brand-new-session") == "stable"        # aborted không bị set_percent mở lại


def test_percent_bounds():
    with pytest.raises(ValueError):
        StickyRouter().set_percent(101)


def test_psi_identical_is_zero_and_symmetric_shift_positive():
    e = {"a": 0.5, "b": 0.5}
    assert psi(e, e) == 0
    assert psi(e, {"a": 0.8, "b": 0.2}) == pytest.approx(psi({"a": 0.8, "b": 0.2}, e))
    assert psi(e, {"a": 0.8, "b": 0.2}) > 0.2


def test_psi_missing_category_uses_eps_and_drift_levels():
    assert psi({"a": 1.0}, {"a": 0.5, "b": 0.5}) > 0.2     # category mới xuất hiện
    assert (drift_level(0.05), drift_level(0.15), drift_level(0.25)) == ("stable", "watch", "drift")
