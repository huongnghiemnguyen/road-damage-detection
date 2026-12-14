"""Case 4: chính sách accept/review/reject và điều kiện để một ổ gà được phát cảnh báo."""
from pathlib import Path

import pytest

from roaddamage.decision import DecisionConfig, decide, is_alertable, load_decision_config

CFG_PATH = Path(__file__).resolve().parents[2] / "configs" / "decision.yaml"


@pytest.fixture(scope="module")
def cfg():
    return load_decision_config(CFG_PATH)


def test_yaml_loads_with_expected_values(cfg):
    assert cfg.accept == 0.50 and cfg.review == 0.25
    assert cfg.min_sightings == 2
    assert "fixed" in cfg.blocked_statuses


@pytest.mark.parametrize(
    "confidence,expected",
    [(1.0, "accept"), (0.9, "accept"), (0.5, "accept"), (0.4999, "review"),
     (0.25, "review"), (0.2499, "reject"), (0.0, "reject")],
)
def test_decision_boundaries(cfg, confidence, expected):
    assert decide(cfg, "pothole", confidence) == expected


def test_poor_image_quality_never_auto_accepts(cfg):
    assert decide(cfg, "pothole", 0.99, quality_ok=False) == "review"


def test_poor_image_quality_does_not_rescue_a_low_confidence(cfg):
    assert decide(cfg, "pothole", 0.10, quality_ok=False) == "reject"


@pytest.mark.parametrize("confidence", [-0.1, 1.1, float("nan")])
def test_confidence_outside_zero_one_raises(cfg, confidence):
    with pytest.raises(ValueError):
        decide(cfg, "pothole", confidence)


def test_per_class_override_is_used_for_that_class_only():
    cfg = DecisionConfig(accept=0.5, review=0.25, per_class={"crack": (0.6, 0.3)})
    assert decide(cfg, "crack", 0.55) == "review"
    assert decide(cfg, "pothole", 0.55) == "accept"


@pytest.mark.parametrize("accept,review", [(0.3, 0.3), (0.2, 0.4), (1.2, 0.5), (0.5, -0.1)])
def test_thresholds_must_be_ordered_and_in_range(accept, review):
    with pytest.raises(ValueError):
        DecisionConfig(accept=accept, review=review)


def test_unverified_pothole_seen_once_is_not_alertable(cfg):
    assert not is_alertable(cfg, weight=1.0, count=1, status="new")


def test_pothole_seen_twice_is_alertable(cfg):
    assert is_alertable(cfg, weight=1.0, count=2, status="new")


def test_manager_verification_is_enough_on_its_own(cfg):
    assert is_alertable(cfg, weight=1.0, count=1, status="verified")


def test_fixed_pothole_is_never_alertable(cfg):
    assert not is_alertable(cfg, weight=1.0, count=50, status="fixed")


def test_non_defect_class_is_never_alertable(cfg):
    assert not is_alertable(cfg, weight=0.0, count=50, status="verified")
