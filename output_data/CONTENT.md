# Output Data

Computed outputs of the pipeline. They follow the **bundle format** of the pinned `cndash`
package (version `0.7.0`, see the last section).

## Contents of this folder

- `bundle/` — the full bundle built by `invoke run` for the fetched selection. Ignored by git.
  What the movie10 pipeline puts in it (all within the format below):
  - `atlas/sub-XX/`: one atlas per subject, from that subject's cneuromod2026 `dseg` (1134
    parcels), with the volume sprites and the fsaverage surface montage (`bundle.surface`: full-resolution mesh, dpi 200).
  - `stim/<segment>/`: `video.mp4` re-encoded from the `.mkv` (480 px high, 1136x480 for
    `bourne`, 1152x480 for the other films, CRF 26, one keyframe per second, AAC 96k) and `audio_envelope.*` (50 Hz RMS of
    the soundtrack) and `events.json` (one `speech` track: subtitle lines with word timings, from
    the transcripts; absent for `bourne09`). No `gaze_model.*`.
  - `sub-XX/<run>/`: `brain.bin` (parcel timeseries z-scored per parcel within the run, `dt_s` =
    `RepetitionTime`), `physio.bin` (PPG, ECG, RSP, EDA from physprep at 50 Hz, absent for runs
    without physprep), `meta.json`. `<run>` is the segment, or `<segment>_run-2` for the second
    viewing of a `life` or `figures` segment.
- `alignment.tsv` — the speech-to-BOLD lag scan of `run-alignment`, from the transcripts.
- `demo/` — the public demo bundle written by `invoke run-demo`, cut from the full `bundle/`
  (never from the sources). Parameters come from the `demo:` block of `invoke.yaml`: the clips
  (one per film: `bourne01`, `figures01`, `life01`, `wolf01`, first viewing only), `clip_s` real seconds each, `time_scale`, the video size and blur, and the
  event tracks kept. Each clip is a silent, blurred, time-compressed `video.mp4`; the brain,
  physio and audio-envelope lanes are cut to the same window and relabelled to the same clock
  (see "Time-compressed bundles" below). The `source` of each `meta.json` holds dataset commits and the clip window only, no file path. It
  is public and tracked by git (cneuromod.dash serves it); `run-demo` checks it against the limits of the
  `demo:` block before finishing. `run` and `clean` never touch it.
- `player/` — the built front end: cndash's player plus `brainsprite.js` and a generated
  `config.json` (cndash's defaults, then `player/config.json` of this repository, bundle URL,
  brainsprite version). Ignored by git. `invoke serve` rebuilds it every time; `run-player`
  skips when it exists, so after editing `player/config.json` use `clean-player` (or `serve`).
- `demo_player/` — the standalone demo player, written by `invoke run-demo-player`: the same
  build with the `demo.player` overrides of `invoke.yaml` on top, `bundle: "bundle/"`. Tracked, and rebuilt byte for byte from the pinned cndash and `player/config.json` (a
  test checks it). It expects the bundle at `bundle/` next to its
  `index.html`, so it works only once `demo/` is placed there: cneuromod.dash copies
  `demo_player/` to `site/<id>/` and `demo/` to `site/<id>/bundle/`, then links to
  `site/<id>/index.html` from the dataset card. `run` and `clean` never touch it.
- `PROVENANCE.json` — what produced the outputs: project commit, environment, input manifest
  and output checksums. Written by `invoke run`; changes on every run, by design.

The synthetic fixture bundle ships with cndash (`invoke serve --fixture`); it is a test asset,
not an output.

## Bundle format

The bundle format (`0.7.0`) is specified in `FORMAT.md` of the pinned `cndash` package
(`src/cndash/FORMAT.md` in cneuromod.dash.code); `cndash/bundle/format.py` is the only code that
writes or reads bundle binaries. For movie10, `group_label` is `Movie`, groups are `bourne`, `figures`, `life`, `wolf` (labelled
with the film titles) and segment labels read `Part N` (`analysis/dataset.py`).
