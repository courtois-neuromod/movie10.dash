"""movie10.dash tasks: the shared dashboard tasks of cndash, and `verify`.

Everything (fetch-*, run-*, clean-*, run-demo, serve, run-smoke, ...) lives in the pinned
`cndash` package (cneuromod.dash.code); the movie10 adapter is analysis/dataset.py.
"""

from cndash.tasks import *  # noqa: F403
from cndash.tasks import __all__ as _shared
from invoke import task


@task(help={
    "skip": "Comma-separated check names to skip.",
    "strict": "Treat warnings as failures.",
})
def verify(c, skip=None, strict=False):
    """
    Check that the code, config, data and docs still agree (not part of `run`).
    """
    from airoh.verify import verify as airoh_verify

    airoh_verify(c, skip=skip, strict=strict)


__all__ = [*_shared, "verify"]
