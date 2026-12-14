"""Các bộ chia đã sinh ra trong data/ phải không rò rỉ theo đúng ngưỡng của chúng."""
from pathlib import Path

import pytest

from roaddamage.splits import leakage_report

DATA = Path(__file__).resolve().parents[2] / "data"
KEYS = ("train", "val", "test")


def read(d: Path) -> dict[str, list[str]]:
    return {k: (d / f"{k}.txt").read_text(encoding="utf-8").split() for k in KEYS}


@pytest.mark.parametrize("folder,gap", [("splits_seq30", 30), ("splits_seq120", 120)])
def test_generated_split_has_no_leakage_and_keeps_every_image(folder, gap):
    d = DATA / folder
    if not d.exists():
        pytest.skip(f"{folder} not generated")
    new, old = read(d), read(DATA / "splits")
    assert sorted(n for v in new.values() for n in v) == sorted(n for v in old.values() for n in v)
    r = leakage_report(new, gap_s=gap)
    assert r["val"]["leaked_images"] == 0 and r["test"]["leaked_images"] == 0
    assert r["groups_spanning_splits"] == 0
