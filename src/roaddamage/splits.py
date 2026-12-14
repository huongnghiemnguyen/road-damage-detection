"""Detect train/val/test leakage between frames that belong to the same capture sequence.

Frames cut from one video are nearly identical. If neighbouring frames land in different
splits the validation and test scores are optimistic. The capture time (or the snapshot
counter) in the file name is used to rebuild the sequences.
"""
from __future__ import annotations

import re
from datetime import datetime

_VLC_TIME = re.compile(r"^vlcsnap[-_](\d{4})-(\d\d)-(\d\d)-(\d\d)h(\d\d)m(\d\d)s")
_PHONE_TIME = re.compile(r"^(\d{8})_(\d{6})$")
_VLC_COUNTER = re.compile(r"^vlcsnap-(\d+)$")


def parse_capture_time(name: str) -> datetime | None:
    m = _VLC_TIME.match(name)
    if m:
        return datetime(*(int(x) for x in m.groups()))
    m = _PHONE_TIME.match(name)
    if m:
        return datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M%S")
    return None


def parse_counter(name: str) -> int | None:
    m = _VLC_COUNTER.match(name)
    return int(m.group(1)) if m else None


def group_by_sequence(names: list[str], gap_s: float = 30, counter_gap: int = 3) -> dict[str, str]:
    """Map every name to a sequence id.

    Names with a capture time are chained into one group while consecutive frames are at most
    ``gap_s`` seconds apart. Snapshot counters are chained while they differ by at most
    ``counter_gap``. A name that cannot be parsed gets its own group.
    """
    groups: dict[str, str] = {}

    timed = sorted((t, n) for n in names if (t := parse_capture_time(n)) is not None)
    gid, prev = 0, None
    for t, n in timed:
        if prev is None or (t - prev).total_seconds() > gap_s:
            gid += 1
        groups[n] = f"t{gid:04d}"
        prev = t

    counted = sorted((c, n) for n in names if n not in groups and (c := parse_counter(n)) is not None)
    gid, prev_c = 0, None
    for c, n in counted:
        if prev_c is None or c - prev_c > counter_gap:
            gid += 1
        groups[n] = f"c{gid:04d}"
        prev_c = c

    for n in names:
        groups.setdefault(n, f"u:{n}")
    return groups


def leakage_report(splits: dict[str, list[str]], gap_s: float = 30, counter_gap: int = 3) -> dict:
    """For val/test: how many images share a sequence with a train image."""
    seen: dict[str, str] = {}
    for split, names in splits.items():
        for n in names:
            if n in seen:
                raise ValueError(f"{n!r} appears in both {seen[n]!r} and {split!r}")
            seen[n] = split

    group_of = group_by_sequence(list(seen), gap_s=gap_s, counter_gap=counter_gap)
    members: dict[str, set[str]] = {}
    for n, g in group_of.items():
        members.setdefault(g, set()).add(seen[n])

    report: dict = {"groups_total": len(members),
                    "groups_spanning_splits": sum(1 for s in members.values() if len(s) > 1)}
    for split in ("val", "test"):
        names = splits.get(split, [])
        leaked = sum(1 for n in names if "train" in members[group_of[n]])
        report[split] = {"total": len(names), "leaked_images": leaked,
                         "fraction": leaked / len(names) if names else 0.0}
    return report


def split_by_group(
    names: list[str],
    ratios: tuple[float, float, float] = (0.7, 0.2, 0.1),
    gap_s: float = 30,
    counter_gap: int = 3,
    seed: int = 42,
) -> dict[str, list[str]]:
    """Split names into train/val/test keeping every capture sequence inside a single split.

    Groups are placed largest first into the split that is furthest below its target share,
    so a group bigger than a target stays whole and the sizes land as near the ratios as the
    group sizes allow. The seed only changes the order among groups of equal size.
    """
    import random

    if len(ratios) != 3 or any(r <= 0 for r in ratios) or abs(sum(ratios) - 1.0) > 1e-9:
        raise ValueError("ratios must be three positive numbers that sum to 1")

    seq = group_by_sequence(names, gap_s=gap_s, counter_gap=counter_gap)
    groups: dict[str, list[str]] = {}
    for n in sorted(set(names)):
        groups.setdefault(seq[n], []).append(n)
    if len(groups) < 3:
        raise ValueError("need at least three sequences to fill train, val and test")

    items = sorted(groups.items())
    random.Random(seed).shuffle(items)
    items.sort(key=lambda kv: -len(kv[1]))  # stable, so ties keep the shuffled order

    total = sum(len(m) for _, m in items)
    targets = [r * total for r in ratios]
    filled = [0, 0, 0]
    out: list[list[str]] = [[], [], []]
    for _, members in items:
        i = max(range(3), key=lambda k: (targets[k] - filled[k]) / targets[k])
        out[i].extend(members)
        filled[i] += len(members)
    return {k: sorted(v) for k, v in zip(("train", "val", "test"), out)}


def write_splits(splits: dict[str, list[str]], out_dir) -> None:
    """Write one ``<split>.txt`` per split, one name per line."""
    from pathlib import Path

    d = Path(out_dir)
    d.mkdir(parents=True, exist_ok=True)
    for key, names in splits.items():
        (d / f"{key}.txt").write_text("\n".join(names) + "\n", encoding="utf-8")
