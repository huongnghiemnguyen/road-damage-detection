"""Case 3: mức độ nghiêm trọng tính từ ngưỡng trong configs/severity.yaml."""
import json
from pathlib import Path

import pytest

from roaddamage.severity import SeverityConfig, load_severity_config, severity_level

ROOT = Path(__file__).resolve().parents[2]
CFG_PATH = ROOT / "configs" / "severity.yaml"


@pytest.fixture(scope="module")
def cfg():
    return load_severity_config(CFG_PATH)


def test_config_has_the_three_classes(cfg):
    assert set(cfg.thresholds) == {"pothole", "crack", "manhole"}
    assert set(cfg.weights) == {"pothole", "crack", "manhole"}


def test_manhole_is_not_a_defect(cfg):
    assert cfg.weights["manhole"] == 0.0
    assert cfg.weights["pothole"] > cfg.weights["crack"] > 0


@pytest.mark.parametrize(
    "ratio,level",
    [(0.0, 1), (0.0025, 1), (0.00251, 2), (0.0050, 2), (0.00579, 3), (0.5, 3), (1.0, 3)],
)
def test_pothole_levels_at_the_boundaries(cfg, ratio, level):
    assert severity_level(cfg, "pothole", ratio) == level


def test_each_class_uses_its_own_thresholds(cfg):
    ratio = 0.006  # severe for a pothole, still light for a crack
    assert severity_level(cfg, "pothole", ratio) == 3
    assert severity_level(cfg, "crack", ratio) == 1


def test_unknown_class_raises(cfg):
    with pytest.raises(ValueError):
        severity_level(cfg, "graffiti", 0.01)


@pytest.mark.parametrize("ratio", [-0.01, 1.01, float("nan")])
def test_ratio_outside_zero_one_raises(cfg, ratio):
    with pytest.raises(ValueError):
        severity_level(cfg, "pothole", ratio)


def test_thresholds_must_be_increasing():
    with pytest.raises(ValueError):
        SeverityConfig(thresholds={"pothole": (0.01, 0.005)}, weights={"pothole": 1.0})


def test_every_class_needs_a_weight():
    with pytest.raises(ValueError):
        SeverityConfig(thresholds={"pothole": (0.001, 0.005)}, weights={})


def test_yaml_matches_the_thresholds_baked_into_the_mock_data():
    mock = json.loads((ROOT / "demo" / "mock_reports.json").read_text(encoding="utf-8"))
    cfg = load_severity_config(CFG_PATH)
    for cls, (p33, p66) in mock["thresholds_area_ratio_P33_P66_tam_tinh"].items():
        assert cfg.thresholds[cls] == pytest.approx((p33, p66))
    assert cfg.weights == mock["class_weights"]
