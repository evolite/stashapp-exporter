"""What the exporter reports for a known, made-up Stash library."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest
from prometheus_client import CollectorRegistry

from src.collector import StashCollector

from .fake_stash import FakeStashClient
from .scrape import exposition, samples


def by_label(metrics: dict, name: str, label: str) -> dict[str, float]:
    return {dict(labels)[label]: value for labels, value in metrics[name].items()}


def value(metrics: dict, name: str) -> float:
    (v,) = metrics[name].values()
    return v


@pytest.fixture(scope="module")
def m() -> dict:
    return samples(exposition())


def test_library_counts(m):
    assert value(m, "stash_scenes") == 4
    assert value(m, "stash_images") == 3
    assert value(m, "stash_files") == 7
    assert value(m, "stash_files_size_bytes") == 4_003_000_000
    assert value(m, "stash_plays") == 6
    assert value(m, "stash_o_counter") == 5


def test_curation(m):
    assert value(m, "stash_scenes_organized") == 1
    assert value(m, "stash_scenes_tagged") == 2
    assert value(m, "stash_scenes_with_studio") == 2
    assert value(m, "stash_scene_markers") == 2
    assert value(m, "stash_scenes_unplayed") == 2
    assert value(m, "stash_scenes_without_phash") == 1
    assert value(m, "stash_tags_unused") == 1
    assert value(m, "stash_galleries_empty") == 1


def test_scene_breakdowns(m):
    assert by_label(m, "stash_scenes_by_resolution", "resolution") == {"1080p": 1, "4K": 1, "SD": 1}
    assert by_label(m, "stash_scenes_by_audio_codec", "codec") == {"aac": 1, "mp3": 1, "none": 1}
    assert by_label(m, "stash_scenes_by_duration", "bucket") == {"20-60m": 1, "1h+": 1, "<5m": 1}
    assert by_label(m, "stash_scenes_by_rating", "rating") == {"5": 1, "3": 1, "unrated": 2}
    assert by_label(m, "stash_scenes_by_added_month", "month") == {"2026-01": 1, "2026-02": 2}
    assert by_label(m, "stash_scenes_by_production_month", "month") == {"2020-05": 1, "2021-07": 1}
    assert by_label(m, "stash_scene_performers_by_age", "age") == {"25": 1, "26": 1}


def test_playtime(m):
    by_hour = by_label(m, "stash_play_duration_seconds_by_hour", "hour_of_day")
    assert len(by_hour) == 24
    assert sum(by_hour.values()) == 2_700
    assert by_hour["8"] == 900
    assert sum(by_label(m, "stash_play_duration_seconds_by_dow", "day_of_week").values()) == 2_700
    played = datetime(2026, 12, 1, 21, 30, tzinfo=timezone.utc).timestamp()
    assert value(m, "stash_scene_last_played_timestamp_seconds") == played


def test_tags_and_o_counter(m):
    assert by_label(m, "stash_tag_played_scenes", "tag_name") == {"Outdoor": 2, "Long": 1}
    assert by_label(m, "stash_scene_o_counter", "scene_id") == {"1": 3, "2": 2}
    # Titles come from stash_scene_info; an empty title falls back to the id
    assert {dict(k)["scene_id"]: dict(k)["scene_name"] for k in m["stash_scene_info"]} == {"1": "First", "2": "2"}


def test_performers(m):
    assert by_label(m, "stash_performers_by_gender", "gender") == {"FEMALE": 1, "MALE": 1, "unknown": 1}
    # "Other" is a value from Stash itself and stays as it is
    assert by_label(m, "stash_performers_by_ethnicity", "ethnicity") == {"Other": 1, "unknown": 2}
    assert by_label(m, "stash_performers_by_height", "height_range") == {"165-169cm": 1, "200cm+": 1, "unknown": 1}
    assert by_label(m, "stash_performers_by_cup_size", "cup_size") == {"B": 1, "DD": 1, "unknown": 1}
    assert by_label(m, "stash_performers_by_rating", "rating") == {"4": 1, "2": 1, "unrated": 1}
    assert value(m, "stash_performers_without_scenes") == 1


def test_top_n_sums_duplicate_names(m):
    # Two performers are called Alex; a repeated label set would fail the whole scrape
    assert by_label(m, "stash_performer_scenes", "performer") == {"Alex": 3}
    assert by_label(m, "stash_performer_o_counter", "performer") == {"Alex": 6, "Sam": 1}
    assert by_label(m, "stash_studio_o_counter", "studio") == {"Studio A": 3}


def test_images_from_background_listing(m):
    assert value(m, "stash_images_organized") == 1
    assert value(m, "stash_images_o_counter") == 1
    assert by_label(m, "stash_images_by_resolution", "resolution") == {"1080p": 2, "480p": 1}
    assert by_label(m, "stash_images_by_format", "format") == {"jpeg": 1, "png": 1, "unknown": 1}
    assert "stash_images_last_refresh_timestamp_seconds" in m


def test_server_state(m):
    assert by_label(m, "stash_info", "version") == {"v0.30.0": 1}
    assert value(m, "stash_update_available") == 1
    assert value(m, "stash_system_status_ok") == 1
    assert set(by_label(m, "stash_jobs", "status")) == {"ready", "running", "finished", "stopping", "cancelled", "failed"}
    assert "stash_job_running_progress" not in m  # absent, not -1, while idle


def test_running_job_progress():
    m = samples(exposition(FakeStashClient(jobs=[{"status": "RUNNING", "progress": 0.25}])))
    assert value(m, "stash_job_running_progress") == 0.25
    assert by_label(m, "stash_jobs", "status")["running"] == 1


def test_health(m):
    assert value(m, "stash_up") == 1
    assert value(m, "stash_extras_up") == 1
    assert m["stash_exporter_scrapes_total"]


def test_no_capitalised_placeholders(m):
    for name, series in m.items():
        for labels in series:
            assert ("Unknown" not in dict(labels).values()), name


def test_core_failure_reports_down():
    m = samples(exposition(FakeStashClient(fail={"scenes"}), settle=False))
    assert value(m, "stash_up") == 0
    assert "stash_scenes" not in m  # all or nothing: no half-finished scrape


def test_extras_failure_keeps_core_metrics():
    m = samples(exposition(FakeStashClient(fail={"extras"})))
    assert value(m, "stash_up") == 1
    assert value(m, "stash_extras_up") == 0
    assert value(m, "stash_scenes") == 4
    assert "stash_info" not in m


def test_background_failures_only_drop_their_metrics():
    m = samples(exposition(FakeStashClient(fail={"images", "latest"})))
    assert value(m, "stash_up") == 1
    assert "stash_images_organized" not in m
    assert "stash_update_available" not in m
    assert "stash_info" in m


def test_registering_does_not_query_stash():
    client = FakeStashClient()
    CollectorRegistry().register(StashCollector(client))
    assert client.calls == []


def test_snapshot_is_reused_within_ttl():
    client = FakeStashClient()
    collector = StashCollector(client)
    collector.collect()
    n = client.calls.count("scenes")
    collector.collect()
    assert client.calls.count("scenes") == n
