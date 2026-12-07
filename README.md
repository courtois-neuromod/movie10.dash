# movie10.dash

Builds the data bundle behind a dashboard that plays CNeuroMod *movie10* viewing sessions (four
films cut in ~10 min segments): the video, parcellated BOLD and physiology on one clock. Built with
[`airoh`](https://pypi.org/project/airoh/) on the [`invoke`](https://www.pyinvoke.org/) task runner.
All inputs are registered-access CNeuroMod data.

The pipeline, the bundle format, the demo cutter and the player are the pinned
[`cndash`](../cneuromod.dash.code) package (repository `cneuromod.dash.code`), shared with the
other CNeuroMod dataset dashboards. This repository holds what is specific to *movie10*: the
adapter `analysis/dataset.py` (film and segment names, the stimulus path), `invoke.yaml` and the
player overrides in `player/config.json`. One annotation track, `speech`, from the word-level
transcripts of the public [`movie10.annotations`](https://github.com/courtois-neuromod/movie10.annotations)
repository (grouped into subtitle lines by the adapter); no scenes, shot cuts or model gaze.

## Setup

```bash
uv sync
```

## Bundle format

Specified in cndash's `FORMAT.md` (format `0.8.0`); what the movie10 pipeline puts in a bundle is
in [`output_data/CONTENT.md`](output_data/CONTENT.md). The synthetic fixture bundle ships with
cndash (`invoke serve --fixture`).

## Tasks

| Task                | Description                                                                         |
| ------------------- | ----------------------------------------------------------------------------------- |
| `fetch`             | Retrieves the sources for a selection (`--subject --group --segment`), writes `runs.tsv`, `availability.tsv` and `MANIFEST.json` |
| `fetch-cneuromod`   | Symlinks the local cneuromod.all superdataset (`--source PATH`), no content         |
| `fetch-runs`        | Installs `movie10/bids` (no content) and writes `source_data/runs.tsv`              |
| `fetch-timeseries`  | Installs `movie10/timeseries`, gets h5 / dseg / mask of the selected subjects, fills `h5_trs` in `runs.tsv` |
| `fetch-physprep`    | Installs `movie10/physprep`, gets the physio files of the selected runs only        |
| `fetch-stimuli`     | Installs the nested `movie10.stimuli`, gets the selected segments' `.mkv`; refuses with no `--group` / `--segment` unless `--all` |
| `fetch-template`    | Downloads the 1 mm MNI152NLin2009cAsym T1 (TemplateFlow) into `source_data/nilearn/` |
| `fetch-parcel-labels` | Writes `source_data/cneuromod2026_parcels.tsv` (names and networks of the 1134 parcels) |
| `run`               | Builds the bundle for a selection (`--subject --group --segment`, or `--smoke`): every `run-*` step below in order; `--force` cleans the selection first |
| `run-atlas`         | `atlas/<subject>/`: label sprite, background sprite, `parcels.json`                 |
| `run-brain`         | `<subject>/<run>/brain.bin`: z-scored parcel timeseries                             |
| `run-physio`        | `<subject>/<run>/physio.bin`: PPG, ECG, RSP, EDA at 50 Hz, QC and peak events       |
| `run-video`         | `stim/<segment>/video.mp4` (640x480 H.264) for segments whose `.mkv` is on disk     |
| `run-events`        | `stim/<segment>/events.json` (the `speech` track; none for `bourne09`, which has no transcript) and `audio_envelope.*`; no `gaze_model` |
| `run-alignment`     | Adds the selected runs to `output_data/alignment.tsv` (speech-BOLD lag scan from the transcripts) |
| `run-index`         | Rewrites `index.json` from the bundle on disk and validates the bundle              |
| `run-player`        | Builds the static player into `output_data/player/` (skipped if already built)      |
| `serve`             | Rebuilds the player and serves it with the bundle at `/bundle/` (`--fixture`, `--demo`, `--port`) |
| `run-demo`          | Builds the public demo bundle (`output_data/demo/`) from the full bundle: blurred, silent, time-compressed clips; `--strict` exits 1 if a clip was skipped. Not part of `run` |
| `clean-demo`        | Removes the demo bundle. Not part of `clean`                                        |
| `run-demo-player`   | Builds the standalone demo player (`output_data/demo_player/`) for cneuromod.dash. Not part of `run` |
| `clean-demo-player` | Removes the demo player.      Not part of `clean`                               |
| `run-fixture`       | Regenerates the synthetic fixture bundle (cndash's); `--video` re-encodes the mp4  |
| `validate-bundle`   | Validates a bundle (`--bundle PATH`); exits non-zero on problems                    |
| `run-smoke`         | Rebuilds and validates the fixture, cuts a tiny demo from it, builds the player; if the local h5 for the smoke run exists, also fetches it, checks `runs.tsv`, h5 and physio, then builds it into a temporary bundle and validates that |
| `verify`            | Checks that code, config, data and docs still agree                                 |
| `clean`             | Removes computed outputs (the selection's, or all without flags), never the fixture or the demo |
| `clean-player`      | Removes the built player                                                            |
| `clean-atlas`, `clean-brain`, `clean-physio`, `clean-video`, `clean-events`, `clean-alignment`, `clean-index` | Remove one step's outputs, with the same selection flags |
| `clean-cneuromod`   | Removes the `source_data/cneuromod.all` symlink (never its target)                  |
| `clean-source`      | Removes the cneuromod.all symlink, the nilearn assets and the derived `runs.tsv` / `availability.tsv` |

Use `invoke --list` for descriptions. `uv run pytest` runs the tests, `uv run ruff check .` lints.

| Folder / File  | Description |
| -------------- | ----------- |
| `analysis/`    | `dataset.py`: the movie10 adapter of cndash |
| `player/`      | `config.json`: the movie10 overrides of cndash's player (title, copyright notice, the `speech` track, default parcel 174) |
| `tests/`       | pytest suite of the adapter and of the task list |
| `source_data/` | Inputs — see [`source_data/CONTENT.md`](source_data/CONTENT.md) |
| `output_data/` | Outputs and the format spec — see [`output_data/CONTENT.md`](output_data/CONTENT.md) |
| `invoke.yaml`  | Config: paths, source datasets, the `dataset:` block (adapter, films, smoke run), bundle, demo, player, provenance records |
