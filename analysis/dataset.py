"""The movie10 adapter of cndash (contract: `cndash/dataset.py` in cneuromod.dash.code).

A segment is a BIDS task `<movie><NN>`, a ~10 min part of one of four films; its group is the
film. `life` and `figures` were shown twice: their runs carry a BIDS run entity
(`task-life01_run-02`), which cndash keeps, so the second viewing is bundle run
`life01_run-2`.

One annotation track, `speech`, from the public `movie10.annotations` repository (the
`movie10_annotations` entry of invoke.yaml): word-level transcripts
(`annotations/transcripts/<movie>/movie10_<segment>_model-AA_transcript.json`, `words: [{word,
start, end, confidence}]`, seconds from the segment start). They have no sentences, so the words
are grouped into short subtitle lines (`sentence_groups`). `bourne09` has no transcript: its
segment has no `events.json`. No scene, shot or model gaze track.
"""

import json
import re
import subprocess
from pathlib import Path

TASK = re.compile(r"^(?P<movie>bourne|wolf|life|figures)(?P<part>\d{2})$")
MOVIES = {
    "bourne": "The Bourne Supremacy",
    "wolf": "The Wolf of Wall Street",
    "life": "Life (BBC series, disc 1)",
    "figures": "Hidden Figures",
}
GROUP_LABEL = "Movie"
STIMULUS_MB = 400  # one ~10 min segment; refined when the stimuli are fetched


def parse_task(task):
    """`bourne01` -> (`bourne`, "Part 1"); None for any other task."""
    match = TASK.match(task)
    if match is None:
        return None
    return match["movie"], f"Part {int(match['part'])}"


def group_label(group: str) -> str:
    return MOVIES[group]


def stimulus_path(root, segment) -> Path:
    """`bids/stimuli/<movie>/<segment>.mkv`, the `stim_file` of `bids/task-<segment>_events.tsv`."""
    return Path(root) / "bids" / "stimuli" / parse_task(segment)[0] / f"{segment}.mkv"


ANNOTATIONS = "movie10_annotations"  # the `datasets:` entry of invoke.yaml
TRACKS = {"speech": ("Speech", "interval")}  # bundle track id -> (label, kind)
SENTENCE_END = (".", "?", "!")
MAX_GAP_S = 1.5    # a longer silence between two words closes the line
MAX_WORDS = 12     # a longer sentence is cut into even lines, so a subtitle stays short


def transcript_path(roots, segment) -> Path | None:
    """The word-level transcript of the segment, or None when there is none (`bourne09`)."""
    parsed = parse_task(segment)
    if parsed is None:
        return None
    path = (Path(roots[ANNOTATIONS]) / "annotations" / "transcripts" / parsed[0]
            / f"movie10_{segment}_model-AA_transcript.json")
    return path if path.is_file() else None


def sentence_groups(words, max_gap_s=MAX_GAP_S, max_words=MAX_WORDS) -> list:
    """Split a word list into subtitle lines.

    A sentence ends after terminal punctuation or before a silence over `max_gap_s`; a sentence
    longer than `max_words` is cut into the fewest lines of at most `max_words`, of even length
    (13 words: 7 + 6, not 12 + 1).
    """
    sentences, current = [], []
    for word in words:
        if current and float(word["start"]) - float(current[-1]["end"]) > max_gap_s:
            sentences.append(current)
            current = []
        current.append(word)
        if word["word"].strip().endswith(SENTENCE_END):
            sentences.append(current)
            current = []
    if current:
        sentences.append(current)
    lines = []
    for sentence in sentences:
        n_lines = -(-len(sentence) // max_words)
        bounds = [round(k * len(sentence) / n_lines) for k in range(n_lines + 1)]
        lines += [sentence[lo:hi] for lo, hi in zip(bounds, bounds[1:])]
    return lines


def speech_events(words) -> list:
    """One interval per line, with its words' timings (`words`, format `0.6.0`)."""
    events = []
    for group in sentence_groups([w for w in words if w["word"].strip()]):
        start, end = float(group[0]["start"]), float(group[-1]["end"])
        events.append({
            "onset_s": start, "duration_s": end - start,
            "label": " ".join(w["word"].strip() for w in group),
            "words": [{"onset_s": float(w["start"]),
                       "duration_s": float(w["end"]) - float(w["start"]),
                       "text": w["word"].strip()} for w in group]})
    return events


def event_tracks(roots, segment, tracks) -> dict:
    """`{track: {label, kind, events}}` for the requested tracks whose file exists."""
    found = {}
    if "speech" in tracks:
        path = transcript_path(roots, segment)
        if path is not None:
            label, kind = TRACKS["speech"]
            words = json.loads(path.read_text())["words"]
            found["speech"] = {"label": label, "kind": kind, "events": speech_events(words)}
    return found


def annotations_status(roots, segment) -> str:
    """`yes` when the segment has a transcript, else `no`."""
    return "yes" if transcript_path(roots, segment) else "no"


def extra_fetch(c, source=None):
    """Clone the public movie10.annotations repository and check out its pinned `ref`."""
    from airoh.datalad import install_dataset

    install_dataset(c, ANNOTATIONS, source=source)
    entry = c.config.get("datasets", {})[ANNOTATIONS]
    root = Path(entry["output_dir"])
    ref = entry.get("ref")
    if ref and not root.is_symlink():
        subprocess.run(["git", "-C", str(root), "fetch", "-q", "origin"], check=True)
        subprocess.run(["git", "-C", str(root), "checkout", "-q", ref], check=True)
    found = (root / "annotations" / "transcripts").is_dir()
    print(f"   transcripts: {'found' if found else 'MISSING'} (at {ref or 'HEAD'})")


def extra_clean_source(c):
    """Remove the movie10.annotations clone (or symlink) under source_data/."""
    from cndash.sources.presence import remove_link_or_tree

    path = Path(c.config.get("datasets", {})[ANNOTATIONS]["output_dir"])
    print(f"{path}: {remove_link_or_tree(path, is_clone=True)}")
