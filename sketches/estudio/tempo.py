"""Medição do tempo de execução."""

from collections.abc import Generator
from contextlib import contextmanager
from datetime import datetime


@contextmanager
def report_time(title: str) -> Generator[None]:
    """Context manager que reporta o tempo de execução de um processo.

    :param title: Título do processo sendo medido.
    """
    start = datetime.now()
    msg = f"{title} started at {start}"
    print(msg, end=", ", flush=True)
    yield
    finish = datetime.now()
    took = (finish - start).total_seconds() * 1000
    msg = f"ended at {finish} (took {took:.0f} ms)"
    print(msg, flush=True)
