from datetime import datetime

from pytest import approx

from dayflow.ui.clock import hand_angles


def test_clock_hands_interpolate_local_time():
    assert hand_angles(datetime(2026, 11, 28, 12)) == (0, 0, 0)
    assert hand_angles(datetime(2026, 11, 28, 18, 30, 15, 500_000)) == approx(
        (195.1291667, 181.55, 93)
    )
