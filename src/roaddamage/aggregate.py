"""Merge repeated sightings of the same road defect into one canonical pothole."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from .geo import haversine_m

DEFAULT_RADIUS_M = 15.0


@dataclass(frozen=True)
class Sighting:
    report_id: str
    lat: float
    lng: float
    class_name: str
    timestamp: datetime


@dataclass
class Pothole:
    id: str
    class_name: str
    lat: float
    lng: float
    count: int
    first_seen: datetime
    last_seen: datetime
    report_ids: list[str] = field(default_factory=list)


def aggregate(sightings: list[Sighting], radius_m: float = DEFAULT_RADIUS_M) -> list[Pothole]:
    """Group sightings of the same class that fall within ``radius_m`` of a cluster centroid.

    Sightings are processed in (timestamp, report_id) order, so the result does not
    depend on the order of the input. Each sighting joins the nearest existing cluster of
    its class within the radius, otherwise it starts a new one.
    """
    if radius_m <= 0:
        raise ValueError("radius_m must be positive")

    clusters: list[Pothole] = []
    for item in sorted(sightings, key=lambda x: (x.timestamp, x.report_id)):
        best, best_d = None, None
        for c in clusters:
            if c.class_name != item.class_name:
                continue
            d = haversine_m(c.lat, c.lng, item.lat, item.lng)
            if d <= radius_m and (best_d is None or d < best_d):
                best, best_d = c, d
        if best is None:
            clusters.append(Pothole("", item.class_name, item.lat, item.lng, 1,
                                    item.timestamp, item.timestamp, [item.report_id]))
        else:
            n = best.count
            best.lat = (best.lat * n + item.lat) / (n + 1)
            best.lng = (best.lng * n + item.lng) / (n + 1)
            best.count = n + 1
            best.last_seen = max(best.last_seen, item.timestamp)
            best.report_ids.append(item.report_id)

    clusters.sort(key=lambda c: (c.first_seen, c.report_ids[0]))
    for i, c in enumerate(clusters, start=1):
        c.id = f"P-{i:04d}"
    return clusters
