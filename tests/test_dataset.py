"""The movie10 adapter: task names, films, stimulus paths, repeated viewings."""

from pathlib import Path

import pytest
from cndash.bundle.paths import run_ids
from cndash.sources.cneuromod import h5_run_key, physio_paths
from cndash.sources.selection import discover_runs, parse_selection, segments_of, select_runs

from analysis import dataset

REAL_ROOT = Path(__file__).parents[1] / "source_data" / "cneuromod.all" / "movie10"
MOVIES = ["bourne", "wolf", "life", "figures"]


def test_parse_task():
    assert dataset.parse_task("bourne01") == ("bourne", "Part 1")
    assert dataset.parse_task("figures12") == ("figures", "Part 12")
    for other in ("bourne1", "s01e02a", "life", "wolf01a"):
        assert dataset.parse_task(other) is None
    assert dataset.group_label("figures") == "Hidden Figures"


def test_stimulus_path_follows_the_events_stim_file():
    assert dataset.stimulus_path(Path("m"), "life03") == Path("m/bids/stimuli/life/life03.mkv")


def _sidecar(root, subject, session, task):
    func = root / "bids" / subject / session / "func"
    func.mkdir(parents=True, exist_ok=True)
    (func / f"{subject}_{session}_{task}_bold.json").touch()


def test_repeated_viewings(tmp_path):
    _sidecar(tmp_path, "sub-01", "ses-006", "task-life01_run-01")
    _sidecar(tmp_path, "sub-01", "ses-009", "task-life01_run-02")
    _sidecar(tmp_path, "sub-01", "ses-001", "task-bourne01")
    runs = discover_runs(tmp_path, dataset, MOVIES)
    ids = {(r.session, r.bids_run): ids for r, ids in run_ids(runs).items()}
    assert ids == {("ses-001", None): "bourne01", ("ses-006", "01"): "life01",
                   ("ses-009", "02"): "life01_run-2"}
    second = next(r for r in runs if r.bids_run == "02")
    assert h5_run_key(second) == "ses-009/ses-009_task-life01_run-2_timeseries"
    assert physio_paths(tmp_path, second)["physio"].name == (
        "sub-01_ses-009_task-life01_run-02_desc-preproc_physio.tsv.gz")
    picked = select_runs(runs, parse_selection(dataset, group="life"))
    assert segments_of(picked) == ["life01"] and len(picked) == 2


def test_discover_real_movie10_bids():
    if not (REAL_ROOT / "bids").exists():
        pytest.skip("cneuromod.all checkout not available")
    runs = discover_runs(REAL_ROOT, dataset, MOVIES)
    assert len(runs) == 6 * (10 + 17 + 2 * 5 + 2 * 12)
    assert {r.group for r in runs} == set(MOVIES)
    assert sum(r.bids_run == "02" for r in runs) == 6 * (5 + 12)
