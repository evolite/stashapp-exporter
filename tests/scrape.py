"""Run the collector against the fake Stash and return what Prometheus would get."""

from __future__ import annotations

import time

from prometheus_client import CollectorRegistry, generate_latest
from prometheus_client.parser import text_string_to_metric_families

from src.collector import StashCollector, stash_exporter_scrapes_total

from .fake_stash import FakeStashClient


def wait_for_background(collector: StashCollector, timeout: float = 5.0) -> None:
    """Wait until the image and latest-version threads have finished."""
    deadline = time.monotonic() + timeout
    for lock in (collector._images_lock, collector._latest_lock):
        while lock.locked():
            assert time.monotonic() < deadline, "background refresh did not finish"
            time.sleep(0.01)


def exposition(client: FakeStashClient | None = None, settle: bool = True) -> str:
    """The /metrics text. With settle, scrape once, let the background threads finish, and scrape again."""
    collector = StashCollector(client or FakeStashClient())
    registry = CollectorRegistry()
    registry.register(collector)
    registry.register(stash_exporter_scrapes_total)
    if settle:
        generate_latest(registry)
        wait_for_background(collector)
        collector._snapshot_at = float("-inf")  # skip the 30 s snapshot cache
    return generate_latest(registry).decode()


def samples(text: str) -> dict[str, dict[tuple[tuple[str, str], ...], float]]:
    """{metric name: {sorted label pairs: value}}."""
    out: dict[str, dict[tuple[tuple[str, str], ...], float]] = {}
    for family in text_string_to_metric_families(text):
        for s in family.samples:
            out.setdefault(s.name, {})[tuple(sorted(s.labels.items()))] = s.value
    return out
