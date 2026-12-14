"""Severity level of a detection from its box area, using thresholds kept in configs/."""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class SeverityConfig:
    thresholds: dict[str, tuple[float, float]]  # class -> (P33, P66) of area_ratio
    weights: dict[str, float]                   # class -> weight for repair priority

    def __post_init__(self) -> None:
        for cls, (p33, p66) in self.thresholds.items():
            if not 0 <= p33 < p66 <= 1:
                raise ValueError(f"thresholds for {cls!r} must satisfy 0 <= P33 < P66 <= 1")
            if cls not in self.weights:
                raise ValueError(f"class {cls!r} has thresholds but no weight")
        for cls, w in self.weights.items():
            if w < 0:
                raise ValueError(f"weight for {cls!r} must not be negative")


def load_severity_config(path: str | Path) -> SeverityConfig:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    thresholds = {k: tuple(v) for k, v in data["thresholds_area_ratio"].items()}
    weights = {k: float(v) for k, v in data["class_weights"].items()}
    return SeverityConfig(thresholds=thresholds, weights=weights)


def severity_level(cfg: SeverityConfig, class_name: str, area_ratio: float) -> int:
    """Return 1 (light), 2 (medium) or 3 (severe) for a box covering ``area_ratio`` of the frame."""
    if class_name not in cfg.thresholds:
        raise ValueError(f"unknown class: {class_name!r}")
    if not (math.isfinite(area_ratio) and 0.0 <= area_ratio <= 1.0):
        raise ValueError(f"area_ratio must be within [0, 1], got {area_ratio}")
    p33, p66 = cfg.thresholds[class_name]
    if area_ratio < p33:
        return 1
    if area_ratio < p66:
        return 2
    return 3
