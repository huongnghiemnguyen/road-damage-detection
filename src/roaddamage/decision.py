"""Decision policy: accept / review / reject a detection, and when a pothole may trigger an alert."""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

import yaml


def _check_pair(accept: float, review: float, label: str) -> None:
    if not 0 <= review < accept <= 1:
        raise ValueError(f"{label}: need 0 <= review < accept <= 1, got review={review}, accept={accept}")


@dataclass(frozen=True)
class DecisionConfig:
    accept: float
    review: float
    per_class: dict[str, tuple[float, float]] = field(default_factory=dict)  # class -> (accept, review)
    min_sightings: int = 2
    blocked_statuses: tuple[str, ...] = ("fixed",)

    def __post_init__(self) -> None:
        _check_pair(self.accept, self.review, "default thresholds")
        for cls, (a, r) in self.per_class.items():
            _check_pair(a, r, f"thresholds for {cls!r}")

    def thresholds_for(self, class_name: str) -> tuple[float, float]:
        return self.per_class.get(class_name, (self.accept, self.review))


def load_decision_config(path: str | Path) -> DecisionConfig:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    conf, alert = data["confidence"], data["alert"]
    per_class = {k: (float(v["accept"]), float(v["review"])) for k, v in (conf.get("per_class") or {}).items()}
    return DecisionConfig(
        accept=float(conf["accept"]),
        review=float(conf["review"]),
        per_class=per_class,
        min_sightings=int(alert["min_sightings"]),
        blocked_statuses=tuple(alert.get("blocked_statuses") or ()),
    )


def decide(cfg: DecisionConfig, class_name: str, confidence: float, quality_ok: bool = True) -> str:
    """Return ``accept``, ``review`` or ``reject``. Poor image quality can only downgrade accept to review."""
    if not (math.isfinite(confidence) and 0.0 <= confidence <= 1.0):
        raise ValueError(f"confidence must be within [0, 1], got {confidence}")
    accept, review = cfg.thresholds_for(class_name)
    if confidence >= accept:
        return "accept" if quality_ok else "review"
    if confidence >= review:
        return "review"
    return "reject"


def is_alertable(cfg: DecisionConfig, *, weight: float, count: int, status: str) -> bool:
    """A pothole may trigger a driver alert only when it is a real defect, not fixed, and confirmed."""
    if weight <= 0 or status in cfg.blocked_statuses:
        return False
    return status == "verified" or count >= cfg.min_sightings
