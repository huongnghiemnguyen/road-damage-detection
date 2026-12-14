"""Case 6: chia lại train/val/test theo nhóm chuỗi, mỗi nhóm nằm trọn trong một tập."""
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from roaddamage.splits import (
    group_by_sequence,
    leakage_report,
    split_by_group,
    write_splits,
)

BASE = datetime(2025, 2, 16, 8, 0, 0)
ROOT = Path(__file__).resolve().parents[2]


def make_groups(n_groups: int, size: int) -> list[str]:
    """n_groups sequences, frames 10 s apart inside a group, groups one hour apart."""
    names = []
    for g in range(n_groups):
        for k in range(size):
            names.append((BASE + timedelta(hours=g, seconds=10 * k)).strftime("%Y%m%d_%H%M%S"))
    return names


def test_every_name_lands_in_exactly_one_split():
    names = make_groups(30, 4)
    s = split_by_group(names)
    flat = s["train"] + s["val"] + s["test"]
    assert sorted(flat) == sorted(names)
    assert len(flat) == len(set(flat))


def test_a_sequence_is_never_split_across_sets():
    names = make_groups(30, 4)
    s = split_by_group(names)
    where = {n: k for k, v in s.items() for n in v}
    seq = group_by_sequence(names)
    for gid in set(seq.values()):
        members = [n for n, g in seq.items() if g == gid]
        assert len({where[n] for n in members}) == 1


def test_the_new_split_has_no_leakage():
    s = split_by_group(make_groups(30, 4))
    r = leakage_report(s)
    assert r["val"]["leaked_images"] == 0 and r["test"]["leaked_images"] == 0
    assert r["groups_spanning_splits"] == 0


def test_sizes_follow_the_ratios_when_groups_are_equal():
    s = split_by_group(make_groups(100, 5), ratios=(0.7, 0.2, 0.1))
    assert (len(s["train"]), len(s["val"]), len(s["test"])) == (350, 100, 50)


def test_same_seed_gives_the_same_split_and_another_seed_differs():
    names = make_groups(40, 3)
    assert split_by_group(names, seed=1) == split_by_group(names, seed=1)
    assert split_by_group(names, seed=1) != split_by_group(names, seed=2)


def test_output_lists_are_sorted():
    s = split_by_group(make_groups(20, 3))
    for v in s.values():
        assert v == sorted(v)


def test_a_group_larger_than_a_target_stays_whole():
    names = make_groups(1, 60) + make_groups(41, 1)[1:]  # one group of 60, 40 singletons
    names = sorted(set(names))
    seq = group_by_sequence(names)
    big = [n for n in names if seq[n] == seq[names[0]]]
    s = split_by_group(names)
    holders = {k for k, v in s.items() if set(big) & set(v)}
    assert len(holders) == 1


@pytest.mark.parametrize("ratios", [(0.5, 0.3, 0.3), (1.0, 0.0, 0.0), (0.7, 0.2), (0.8, 0.3, -0.1)])
def test_invalid_ratios_raise(ratios):
    with pytest.raises(ValueError):
        split_by_group(make_groups(10, 2), ratios=ratios)


def test_fewer_than_three_groups_cannot_fill_three_splits():
    with pytest.raises(ValueError):
        split_by_group(make_groups(2, 5))


def test_write_splits_round_trips(tmp_path):
    s = split_by_group(make_groups(20, 3))
    write_splits(s, tmp_path)
    back = {k: (tmp_path / f"{k}.txt").read_text(encoding="utf-8").split() for k in ("train", "val", "test")}
    assert back == s


def test_real_project_names_split_without_leakage_and_near_the_targets():
    d = ROOT / "data" / "splits"
    if not d.exists():
        pytest.skip("data/splits not present")
    names = [n for k in ("train", "val", "test") for n in (d / f"{k}.txt").read_text(encoding="utf-8").split()]
    s = split_by_group(names, ratios=(0.7, 0.2, 0.1), gap_s=30, seed=42)
    r = leakage_report(s, gap_s=30)
    assert r["val"]["leaked_images"] == 0 and r["test"]["leaked_images"] == 0
    total = len(names)
    assert len(s["train"]) + len(s["val"]) + len(s["test"]) == total
    for key, target in (("train", 0.7), ("val", 0.2), ("test", 0.1)):
        assert abs(len(s[key]) / total - target) <= 0.05, key
