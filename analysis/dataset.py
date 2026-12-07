"""The movie10 adapter of cndash (contract: `cndash/dataset.py` in cneuromod.dash.code).

A segment is a BIDS task `<movie><NN>`, a ~10 min part of one of four films; its group is the
film. `life` and `figures` were shown twice: their runs carry a BIDS run entity
(`task-life01_run-02`), which cndash keeps, so the second viewing is bundle run
`life01_run-2`. No annotation, model gaze or transcript: the bundle has no `events.json`, and
the events, gaze model and alignment steps skip every segment.
"""

import re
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
