"""A made-up Stash library and a client that answers the exporter's queries from it."""

from __future__ import annotations

from typing import Any

from src import queries
from src.stash_client import StashClientError

STATS = {
    "scene_count": 4,
    "scenes_size": 4_000_000_000,
    "scenes_duration": 7_200.5,
    "image_count": 3,
    "images_size": 3_000_000,
    "gallery_count": 2,
    "performer_count": 3,
    "studio_count": 2,
    "group_count": 1,
    "tag_count": 3,
    "total_o_count": 5,
    "total_play_duration": 5_400,
    "total_play_count": 6,
    "scenes_played": 2,
}


def _file(width: int, height: int, duration: float, vcodec: str | None, acodec: str | None, phash: bool) -> dict[str, Any]:
    return {
        "width": width,
        "height": height,
        "duration": duration,
        "video_codec": vcodec,
        "audio_codec": acodec,
        "fingerprints": [{"type": "oshash"}] + ([{"type": "phash"}] if phash else []),
    }


SCENES = [
    {
        "id": "1",
        "title": "First",
        "date": "2020-05-01",
        "organized": True,
        "stash_ids": [{"endpoint": "https://stashdb.example/graphql", "stash_id": "a"}],
        "tags": [{"name": "Outdoor"}, {"name": "Long"}],
        "performers": [{"id": "1", "birthdate": "1995-04-30"}],
        "studio": {"id": "1"},
        "scene_markers": [{"id": "1"}, {"id": "2"}],
        "rating100": 90,
        "interactive": False,
        "created_at": "2026-01-10T10:00:00Z",
        "last_played_at": "2026-12-01T21:30:00Z",
        "captions": [],
        "galleries": [{"id": "1"}],
        "groups": [],
        "files": [_file(1920, 1080, 1_800, "h264", "aac", True)],
        "play_count": 4,
        "play_duration": 3_600,
        "play_history": ["2026-11-30T20:00:00Z", "2026-12-01T21:00:00Z"],
        "o_counter": 3,
    },
    {
        "id": "2",
        "title": "",
        "date": "2021-07-15",
        "organized": False,
        "stash_ids": [],
        "tags": [{"name": "Outdoor"}],
        "performers": [{"id": "2", "birthdate": None}, {"id": "1", "birthdate": "1995-04-30"}],
        "studio": None,
        "scene_markers": [],
        "rating100": 50,
        "interactive": True,
        "created_at": "2026-02-02T08:00:00Z",
        "last_played_at": "2026-11-01T08:00:00Z",
        "captions": [{"language_code": "en"}],
        "galleries": [],
        "groups": [{"group": {"id": "1"}}],
        "files": [_file(3840, 2160, 4_000, "hevc", None, False)],
        "play_count": 2,
        "play_duration": 1_800,
        "play_history": ["2026-11-01T08:00:00Z"],
        "o_counter": 2,
    },
    {
        "id": "3",
        "title": "Never played",
        "date": None,
        "organized": False,
        "stash_ids": [],
        "tags": [],
        "performers": [],
        "studio": {"id": "2"},
        "scene_markers": [],
        "rating100": None,
        "interactive": False,
        "created_at": "2026-02-20T08:00:00Z",
        "last_played_at": None,
        "captions": [],
        "galleries": [],
        "groups": [],
        "files": [_file(640, 360, 120, "mpeg4", "mp3", True)],
        "play_count": 0,
        "play_duration": 0,
        "play_history": [],
        "o_counter": 0,
    },
    {
        "id": "4",
        "title": "No files",
        "date": "not a date",
        "organized": False,
        "stash_ids": [],
        "tags": [],
        "performers": [],
        "studio": None,
        "scene_markers": [],
        "rating100": None,
        "interactive": False,
        "created_at": None,
        "last_played_at": None,
        "captions": [],
        "galleries": [],
        "groups": [],
        "files": [],
        "play_count": 0,
        "play_duration": 0,
        "play_history": [],
        "o_counter": 0,
    },
]

PERFORMERS = [
    {
        "id": "1",
        "name": "Alex",
        "favorite": True,
        "rating100": 80,
        "scene_count": 2,
        "o_counter": 4,
        "ethnicity": "Other",
        "hair_color": "Brunette",
        "eye_color": None,
        "height_cm": 168,
        "measurements": "32B-24-35",
        "fake_tits": "No",
        "country": "NL",
        "gender": "FEMALE",
    },
    {
        "id": "2",
        "name": "Sam",
        "favorite": False,
        "rating100": None,
        "scene_count": 0,
        "o_counter": 1,
        "ethnicity": "",
        "hair_color": None,
        "eye_color": "Blue",
        "height_cm": None,
        "measurements": None,
        "fake_tits": None,
        "country": None,
        "gender": None,
    },
    # Same name as the first: top-N series must sum them, not repeat the label
    {
        "id": "3",
        "name": "Alex",
        "favorite": False,
        "rating100": 30,
        "scene_count": 1,
        "o_counter": 2,
        "ethnicity": None,
        "hair_color": None,
        "eye_color": None,
        "height_cm": 205,
        "measurements": "34DD-26-36",
        "fake_tits": "Yes",
        "country": "NL",
        "gender": "MALE",
    },
]

EXTRAS = {
    "findGalleries": {"galleries": [{"organized": True, "image_count": 3}, {"organized": False, "image_count": 0}]},
    "findStudios": {
        "studios": [
            {"name": "Studio A", "organized": True, "scene_count": 1, "o_counter": 3},
            {"name": "Studio B", "organized": False, "scene_count": 1, "o_counter": 0},
        ]
    },
    "findTags": {
        "tags": [
            {"scene_count": 2, "image_count": 0, "performer_count": 0},
            {"scene_count": 1, "image_count": 1, "performer_count": 0},
            {"scene_count": 0, "image_count": 0, "performer_count": 0},
        ]
    },
    "jobQueue": [],
    "systemStatus": {"status": "OK", "databaseSchema": 75},
    "version": {"version": "v0.30.0"},
}

IMAGES = {
    "findImages": {
        "images": [
            {
                "created_at": "2026-03-01T00:00:00Z",
                "organized": True,
                "rating100": 60,
                "o_counter": 1,
                "tags": [{"id": "1"}],
                "performers": [{"id": "1"}],
                "visual_files": [{"width": 1080, "height": 1920, "format": "JPEG", "size": 1_000_000}],
            },
            {
                "created_at": "2026-03-15T00:00:00Z",
                "organized": False,
                "rating100": None,
                "o_counter": 0,
                "tags": [],
                "performers": [],
                "visual_files": [{"width": 800, "height": 600, "format": "png", "size": 1_000_000}],
            },
            {
                "created_at": "2026-04-01T00:00:00Z",
                "organized": False,
                "rating100": None,
                "o_counter": 0,
                "tags": [],
                "performers": [],
                "visual_files": [{"width": 1920, "height": 1080, "size": 1_000_000}],
            },
        ]
    }
}

LATEST_VERSION = {"latestversion": {"version": "v0.31.0"}}


class FakeStashClient:
    """Answers the exporter's queries from the data above. Set `fail` to the queries that should fail."""

    def __init__(self, fail: set[str] | None = None, jobs: list[dict[str, Any]] | None = None):
        self.fail = fail or set()
        self.extras = {**EXTRAS, "jobQueue": jobs or []}
        self.calls: list[str] = []

    def run_query(self, query: str, variables: dict[str, Any] | None = None, timeout: int | None = None) -> dict[str, Any]:
        answers = {
            queries.LIBRARY_STATS_QUERY: ("stats", {"stats": STATS}),
            queries.SCENE_PLAY_HISTORY_QUERY: ("scenes", {"findScenes": {"scenes": SCENES}}),
            queries.PERFORMER_ATTRIBUTES_QUERY: ("performers", {"findPerformers": {"performers": PERFORMERS}}),
            queries.LIBRARY_EXTRAS_QUERY: ("extras", self.extras),
            queries.LIBRARY_IMAGES_QUERY: ("images", IMAGES),
            queries.LATEST_VERSION_QUERY: ("latest", LATEST_VERSION),
        }
        name, data = answers[query]
        self.calls.append(name)
        if name in self.fail:
            raise StashClientError(f"{name} failed")
        return data
