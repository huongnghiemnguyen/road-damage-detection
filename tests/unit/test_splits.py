"""Case 5: phát hiện rò rỉ giữa train/val/test khi các ảnh liền kề (cùng chuỗi) bị chia lẫn."""
from datetime import datetime
from pathlib import Path

import pytest

from roaddamage.splits import group_by_sequence, leakage_report, parse_capture_time, parse_counter

SPLITS_DIR = Path(__file__).resolve().parents[2] / "data" / "splits"


def test_parse_capture_time_for_each_filename_style():
    assert parse_capture_time("vlcsnap-2025-02-19-16h47m46s123") == datetime(2025, 2, 19, 16, 47, 46)
    assert parse_capture_time("vlcsnap_2025-02-19-16h47m46s123") == datetime(2025, 2, 19, 16, 47, 46)
    assert parse_capture_time("20250216_164325") == datetime(2025, 2, 16, 16, 43, 25)


@pytest.mark.parametrize("name", ["vlcsnap-00128", "random_name", ""])
def test_names_without_a_capture_time_return_none(name):
    assert parse_capture_time(name) is None


def test_parse_counter():
    assert parse_counter("vlcsnap-00128") == 128
    assert parse_counter("vlcsnap-2025-02-19-16h47m46s123") is None
    assert parse_counter("20250216_164325") is None


def test_frames_close_in_time_share_a_group_and_far_ones_do_not():
    names = ["20250216_164300", "20250216_164310", "20250216_164500"]
    g = group_by_sequence(names, gap_s=30)
    assert g[names[0]] == g[names[1]]
    assert g[names[1]] != g[names[2]]


def test_grouping_chains_through_intermediate_frames():
    names = ["20250216_164300", "20250216_164325", "20250216_164350"]  # 25 s apart each, 50 s end to end
    g = group_by_sequence(names, gap_s=30)
    assert len({g[n] for n in names}) == 1


def test_consecutive_counters_share_a_group_and_a_jump_splits_it():
    names = ["vlcsnap-00001", "vlcsnap-00002", "vlcsnap-00004", "vlcsnap-00100"]
    g = group_by_sequence(names, counter_gap=3)
    assert g["vlcsnap-00001"] == g["vlcsnap-00002"] == g["vlcsnap-00004"]
    assert g["vlcsnap-00100"] != g["vlcsnap-00001"]


def test_unparseable_names_each_get_their_own_group():
    g = group_by_sequence(["foo", "bar"])
    assert g["foo"] != g["bar"]


def test_clean_split_reports_no_leakage():
    splits = {
        "train": ["20250216_164300", "20250216_164310"],
        "val": ["20250216_170000"],
        "test": ["20250216_180000"],
    }
    r = leakage_report(splits, gap_s=30)
    assert r["val"]["leaked_images"] == 0 and r["test"]["leaked_images"] == 0
    assert r["groups_spanning_splits"] == 0


def test_neighbouring_frames_across_splits_are_counted_as_leakage():
    splits = {
        "train": ["20250216_164300", "20250216_164320"],
        "val": ["20250216_164310"],          # sits between two train frames
        "test": ["20250216_180000"],         # isolated
    }
    r = leakage_report(splits, gap_s=30)
    assert r["val"]["leaked_images"] == 1 and r["val"]["total"] == 1 and r["val"]["fraction"] == 1.0
    assert r["test"]["leaked_images"] == 0
    assert r["groups_spanning_splits"] == 1


def test_a_name_in_two_splits_is_an_error():
    with pytest.raises(ValueError):
        leakage_report({"train": ["a"], "val": ["a"], "test": []})


@pytest.mark.xfail(
    strict=True,
    reason="Known issue: the current splits are random per image. Re-split by sequence, then remove this marker.",
)
def test_current_project_splits_have_no_sequence_leakage():
    if not SPLITS_DIR.exists():
        pytest.skip("data/splits not present")
    splits = {k: (SPLITS_DIR / f"{k}.txt").read_text(encoding="utf-8").split() for k in ("train", "val", "test")}
    r = leakage_report(splits, gap_s=30)
    assert r["val"]["leaked_images"] == 0 and r["test"]["leaked_images"] == 0
