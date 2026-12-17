import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from simulate import make_route, energy_kwh, required_pack_kwh


def test_reference_is_deterministic():
    r1 = make_route(1101, "baseline")
    r2 = make_route(1101, "baseline")
    p1 = required_pack_kwh(r1, 1500)
    p2 = required_pack_kwh(r2, 1500)
    assert abs(p1 - p2) < 1e-9


def test_controller_is_bounded():
    r = make_route(1101, "baseline")
    e0 = energy_kwh(2800, r, 1500, False)
    e1 = energy_kwh(2800, r, 1500, True)
    assert e1 <= e0
