# Migrating from v1 to v2

v2 renames most metrics so they follow Prometheus' naming rules, and changes the default port. Nothing about what is
measured changes: every v1 value is still there under its new name, apart from one duplicate that was removed.

## Before you upgrade

**Image tags.** `:latest` stays on v1 for now, so you only get v2 by asking for it: use `:2` (or `:v2.0.0`). To stay
on v1, use `:1`.

**Port: 9100 → 10066.** 9100 is node_exporter's port. 10066 is the exporter's own entry in Prometheus'
[list of default ports](https://github.com/prometheus/prometheus/wiki/Default-port-allocations). Either change your
Prometheus scrape target and any port mapping or firewall rule to 10066, or keep the old port with
`EXPORTER_LISTEN_PORT=9100`.

**Dashboard.** Import `dashboards/stashapp-overview-v1-v2.json` before upgrading. It reads the v2 names and falls back to
the v1 names, so your graphs carry on across the upgrade instead of starting from zero. It replaces the v1 dashboard in
place (same dashboard ID). Once Prometheus no longer holds v1 data (its retention time after the upgrade), import
`dashboards/stashapp-overview.json`, the v2-only version, over it.

## What changed

- **Gauges no longer end in `_total` or `_count`.** In Prometheus those endings mean a counter, a histogram or a summary,
  and `promtool check metrics` flagged 61 of them. Counts of things lose the ending (`stash_scenes_total` →
  `stash_scenes`). Breakdowns become `…_by_<label>` (`stash_performer_gender_count` → `stash_performers_by_gender`).
- **The exporter's own metrics** start with `stash_exporter_`. `stash_up` and `stash_extras_up` keep their names.
- **Removed:** `stash_scenes_watched_total`. It counted the same thing as `stash_scenes_played_total`, now
  `stash_scenes_played`.
- **`stash_scene_o_counter`** has only the `scene_id` label: renaming a scene started a new series. The title is in
  `stash_scene_info` (from v2.1.0). Where you showed `scene_name`, join it back:
  `stash_scene_o_counter * on(scene_id) group_left(scene_name) stash_scene_info`.
- **No placeholder values:** `stash_job_running_progress` is absent while no job runs (it was `-1`), and
  `stash_scene_last_played_timestamp_seconds` is absent until something has been played (it was `0`).
- **Lowercase placeholders:** labels with no value in Stash read `unknown` (was `Unknown`), and the countries outside the
  top 50 are summed as `other` (was `Other`). Values that come from Stash itself, such as an ethnicity of `Other`, are
  unchanged.

## Update your queries

This rewrites the v1 names in dashboards, alert rules and recording rules (GNU sed). It only changes metric names: fix
`"Unknown"` → `"unknown"` and the country `"Other"` → `"other"` in label filters yourself. Check the result before you
replace the original.

```sh
sed -E \
  -e 's/\bstash_performers_without_scenes_total\b/stash_performers_without_scenes/g' \
  -e 's/\bstash_scenes_with_performers_total\b/stash_scenes_with_performers/g' \
  -e 's/\bstash_scene_production_month_count\b/stash_scenes_by_production_month/g' \
  -e 's/\bstash_performer_height_range_count\b/stash_performers_by_height/g' \
  -e 's/\bstash_images_with_performers_total\b/stash_images_with_performers/g' \
  -e 's/\bstash_total_play_duration_seconds\b/stash_play_duration_seconds/g' \
  -e 's/\bstash_scene_duration_bucket_count\b/stash_scenes_by_duration/g' \
  -e 's/\bstash_scenes_with_captions_total\b/stash_scenes_with_captions/g' \
  -e 's/\bstash_scenes_without_phash_total\b/stash_scenes_without_phash/g' \
  -e 's/\bstash_performer_hair_color_count\b/stash_performers_by_hair_color/g' \
  -e 's/\bstash_scenes_with_stashid_total\b/stash_scenes_with_stashid/g' \
  -e 's/\bstash_scenes_with_markers_total\b/stash_scenes_with_markers/g' \
  -e 's/\bstash_performers_favorite_total\b/stash_performers_favorite/g' \
  -e 's/\bstash_galleries_organized_total\b/stash_galleries_organized/g' \
  -e 's/\bstash_scene_performer_age_count\b/stash_scene_performers_by_age/g' \
  -e 's/\bstash_performer_ethnicity_count\b/stash_performers_by_ethnicity/g' \
  -e 's/\bstash_performer_eye_color_count\b/stash_performers_by_eye_color/g' \
  -e 's/\bstash_performer_fake_tits_count\b/stash_performers_by_fake_tits/g' \
  -e 's/\bstash_scenes_with_studio_total\b/stash_scenes_with_studio/g' \
  -e 's/\bstash_scenes_interactive_total\b/stash_scenes_interactive/g' \
  -e 's/\bstash_performer_cup_size_count\b/stash_performers_by_cup_size/g' \
  -e 's/\bstash_scenes_in_gallery_total\b/stash_scenes_in_gallery/g' \
  -e 's/\bstash_studios_organized_total\b/stash_studios_organized/g' \
  -e 's/\bstash_scene_video_codec_count\b/stash_scenes_by_video_codec/g' \
  -e 's/\bstash_scene_audio_codec_count\b/stash_scenes_by_audio_codec/g' \
  -e 's/\bstash_scene_added_month_count\b/stash_scenes_by_added_month/g' \
  -e 's/\bstash_performer_country_count\b/stash_performers_by_country/g' \
  -e 's/\bstash_image_added_month_count\b/stash_images_by_added_month/g' \
  -e 's/\bstash_scrape_duration_seconds\b/stash_exporter_scrape_duration_seconds/g' \
  -e 's/\bstash_scenes_organized_total\b/stash_scenes_organized/g' \
  -e 's/\bstash_scene_resolution_count\b/stash_scenes_by_resolution/g' \
  -e 's/\bstash_performer_gender_count\b/stash_performers_by_gender/g' \
  -e 's/\bstash_performer_rating_count\b/stash_performers_by_rating/g' \
  -e 's/\bstash_images_organized_total\b/stash_images_organized/g' \
  -e 's/\bstash_image_resolution_count\b/stash_images_by_resolution/g' \
  -e 's/\bstash_scenes_unplayed_total\b/stash_scenes_unplayed/g' \
  -e 's/\bstash_scenes_in_group_total\b/stash_scenes_in_group/g' \
  -e 's/\bstash_galleries_empty_total\b/stash_galleries_empty/g' \
  -e 's/\bstash_performer_scene_count\b/stash_performer_scenes/g' \
  -e 's/\bstash_scenes_played_total\b/stash_scenes_played/g' \
  -e 's/\bstash_scenes_tagged_total\b/stash_scenes_tagged/g' \
  -e 's/\bstash_scene_markers_total\b/stash_scene_markers/g' \
  -e 's/\bstash_images_tagged_total\b/stash_images_tagged/g' \
  -e 's/\bstash_scene_rating_count\b/stash_scenes_by_rating/g' \
  -e 's/\bstash_studio_scene_count\b/stash_studio_scenes/g' \
  -e 's/\bstash_images_rated_total\b/stash_images_rated/g' \
  -e 's/\bstash_image_format_count\b/stash_images_by_format/g' \
  -e 's/\bstash_tags_unused_total\b/stash_tags_unused/g' \
  -e 's/\bstash_performer_o_count\b/stash_performer_o_counter/g' \
  -e 's/\bstash_performers_total\b/stash_performers/g' \
  -e 's/\bstash_total_play_count\b/stash_plays/g' \
  -e 's/\bstash_job_queue_length\b/stash_jobs/g' \
  -e 's/\bstash_galleries_total\b/stash_galleries/g' \
  -e 's/\bstash_tag_usage_count\b/stash_tag_played_scenes/g' \
  -e 's/\bstash_studio_o_count\b/stash_studio_o_counter/g' \
  -e 's/\bstash_images_o_count\b/stash_images_o_counter/g' \
  -e 's/\bstash_studios_total\b/stash_studios/g' \
  -e 's/\bstash_total_o_count\b/stash_o_counter/g' \
  -e 's/\bstash_tag_top_rated\b/stash_tag_top_rated_scenes/g' \
  -e 's/\bstash_scrapes_total\b/stash_exporter_scrapes_total/g' \
  -e 's/\bstash_scenes_total\b/stash_scenes/g' \
  -e 's/\bstash_images_total\b/stash_images/g' \
  -e 's/\bstash_groups_total\b/stash_groups/g' \
  -e 's/\bstash_files_total\b/stash_files/g' \
  -e 's/\bstash_tags_total\b/stash_tags/g' \
  my-dashboard.json > my-dashboard-v2.json
```

## Every renamed metric

**Library**

| v1 | v2 |
|---|---|
| `stash_scenes_total` | `stash_scenes` |
| `stash_images_total` | `stash_images` |
| `stash_galleries_total` | `stash_galleries` |
| `stash_performers_total` | `stash_performers` |
| `stash_studios_total` | `stash_studios` |
| `stash_tags_total` | `stash_tags` |
| `stash_groups_total` | `stash_groups` |
| `stash_files_total` | `stash_files` |

**Plays**

| v1 | v2 |
|---|---|
| `stash_total_play_count` | `stash_plays` |
| `stash_total_play_duration_seconds` | `stash_play_duration_seconds` |
| `stash_scenes_played_total` | `stash_scenes_played` |
| `stash_scenes_unplayed_total` | `stash_scenes_unplayed` |
| `stash_total_o_count` | `stash_o_counter` |

**Curation**

| v1 | v2 |
|---|---|
| `stash_scenes_organized_total` | `stash_scenes_organized` |
| `stash_scenes_tagged_total` | `stash_scenes_tagged` |
| `stash_scenes_with_stashid_total` | `stash_scenes_with_stashid` |
| `stash_scenes_with_performers_total` | `stash_scenes_with_performers` |
| `stash_scenes_with_studio_total` | `stash_scenes_with_studio` |
| `stash_scenes_with_markers_total` | `stash_scenes_with_markers` |
| `stash_scenes_with_captions_total` | `stash_scenes_with_captions` |
| `stash_scenes_in_gallery_total` | `stash_scenes_in_gallery` |
| `stash_scenes_in_group_total` | `stash_scenes_in_group` |
| `stash_scenes_interactive_total` | `stash_scenes_interactive` |
| `stash_scenes_without_phash_total` | `stash_scenes_without_phash` |
| `stash_scene_markers_total` | `stash_scene_markers` |
| `stash_performers_favorite_total` | `stash_performers_favorite` |
| `stash_performers_without_scenes_total` | `stash_performers_without_scenes` |
| `stash_studios_organized_total` | `stash_studios_organized` |
| `stash_galleries_organized_total` | `stash_galleries_organized` |
| `stash_galleries_empty_total` | `stash_galleries_empty` |
| `stash_tags_unused_total` | `stash_tags_unused` |

**Scenes by …**

| v1 | v2 |
|---|---|
| `stash_scene_resolution_count` | `stash_scenes_by_resolution` |
| `stash_scene_video_codec_count` | `stash_scenes_by_video_codec` |
| `stash_scene_audio_codec_count` | `stash_scenes_by_audio_codec` |
| `stash_scene_duration_bucket_count` | `stash_scenes_by_duration` |
| `stash_scene_rating_count` | `stash_scenes_by_rating` |
| `stash_scene_added_month_count` | `stash_scenes_by_added_month` |
| `stash_scene_production_month_count` | `stash_scenes_by_production_month` |
| `stash_scene_performer_age_count` | `stash_scene_performers_by_age` |

**Tags**

| v1 | v2 |
|---|---|
| `stash_tag_usage_count` | `stash_tag_played_scenes` |
| `stash_tag_top_rated` | `stash_tag_top_rated_scenes` |

**Performers by …**

| v1 | v2 |
|---|---|
| `stash_performer_gender_count` | `stash_performers_by_gender` |
| `stash_performer_ethnicity_count` | `stash_performers_by_ethnicity` |
| `stash_performer_hair_color_count` | `stash_performers_by_hair_color` |
| `stash_performer_eye_color_count` | `stash_performers_by_eye_color` |
| `stash_performer_fake_tits_count` | `stash_performers_by_fake_tits` |
| `stash_performer_country_count` | `stash_performers_by_country` |
| `stash_performer_height_range_count` | `stash_performers_by_height` |
| `stash_performer_cup_size_count` | `stash_performers_by_cup_size` |
| `stash_performer_rating_count` | `stash_performers_by_rating` |

**Top 20**

| v1 | v2 |
|---|---|
| `stash_performer_scene_count` | `stash_performer_scenes` |
| `stash_performer_o_count` | `stash_performer_o_counter` |
| `stash_studio_scene_count` | `stash_studio_scenes` |
| `stash_studio_o_count` | `stash_studio_o_counter` |

**Images**

| v1 | v2 |
|---|---|
| `stash_images_organized_total` | `stash_images_organized` |
| `stash_images_rated_total` | `stash_images_rated` |
| `stash_images_tagged_total` | `stash_images_tagged` |
| `stash_images_with_performers_total` | `stash_images_with_performers` |
| `stash_images_o_count` | `stash_images_o_counter` |
| `stash_image_resolution_count` | `stash_images_by_resolution` |
| `stash_image_format_count` | `stash_images_by_format` |
| `stash_image_added_month_count` | `stash_images_by_added_month` |

**Stash server**

| v1 | v2 |
|---|---|
| `stash_job_queue_length` | `stash_jobs` |

**Exporter**

| v1 | v2 |
|---|---|
| `stash_scrapes_total` | `stash_exporter_scrapes_total` |
| `stash_scrape_duration_seconds` | `stash_exporter_scrape_duration_seconds` |

Unchanged: `stash_up`, `stash_extras_up`, `stash_info`, `stash_update_available`, `stash_system_status_ok`,
`stash_database_schema_version`, `stash_job_running_progress`, `stash_files_size_bytes`,
`stash_scenes_duration_seconds`, `stash_scene_o_counter` (apart from its label), `stash_scene_last_played_timestamp_seconds`,
`stash_play_duration_seconds_by_dow`, `stash_play_duration_seconds_by_hour`, `stash_images_last_refresh_timestamp_seconds`.
