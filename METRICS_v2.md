# Metrics (v2)

The metrics exported by v2. Coming from v1? See [MIGRATING.md](MIGRATING.md) for every renamed metric. The v1 list is in
[METRICS.md](METRICS.md).

All Stash metrics are gauges: they show the library as it is now, and they can go down when you delete things.

Labels whose value is missing in Stash use `unknown`.

## Library

- `stash_scenes`, `stash_images`, `stash_galleries`, `stash_performers`, `stash_studios`, `stash_tags`, `stash_groups`: how many there are
- `stash_files`: files tracked by Stash (scenes + images)
- `stash_files_size_bytes`: total size of those files
- `stash_scenes_duration_seconds`: total length of all scenes

## Plays

- `stash_plays`: scene plays recorded in Stash
- `stash_play_duration_seconds`: total time played, across all scenes
- `stash_scenes_played`: scenes played at least once
- `stash_scenes_unplayed`: scenes never played
- `stash_scene_last_played_timestamp_seconds`: Unix time of the latest play. Absent until something has been played
- `stash_o_counter`: Stash's o-counter, summed over all scenes
- `stash_scene_o_counter{scene_id}`: o-counter per scene, only for scenes above 0. It can go down, so use `delta()`, not `increase()`
- `stash_scene_info{scene_id, scene_name}`: always 1, the title of each scene in `stash_scene_o_counter` (its id if it has
  no title). To show titles: `stash_scene_o_counter * on(scene_id) group_left(scene_name) stash_scene_info`

If your total watch time looks absurd, check Stash itself: `stash_play_duration_seconds` is Stash's own number, and one
scene with a runaway play time can swamp everything.

## When you watch

- `stash_play_duration_seconds_by_dow{day_of_week}`: time played per day of the week (`Mon` … `Sun`)
- `stash_play_duration_seconds_by_hour{hour_of_day}`: time played per hour of the day (`0` … `23`)

Stash stores one total play time per scene, not one per play, so each play counts as an equal share of that total.

## Curation

- `stash_scenes_organized`, `stash_scenes_tagged`, `stash_scenes_with_stashid`, `stash_scenes_with_performers`,
  `stash_scenes_with_studio`, `stash_scenes_with_markers`, `stash_scenes_with_captions`, `stash_scenes_in_gallery`,
  `stash_scenes_in_group`, `stash_scenes_interactive`: scenes that have that property
- `stash_scenes_without_phash`: scenes whose file has no phash
- `stash_scene_markers`: scene markers in total
- `stash_performers_favorite`, `stash_performers_without_scenes`
- `stash_studios_organized`
- `stash_galleries_organized`, `stash_galleries_empty`
- `stash_tags_unused`: tags not used on any scene, image or performer

## Scenes by …

Each counts scenes per label value. Files are judged by a scene's first file.

- `stash_scenes_by_resolution{resolution}`: `4K`, `1080p`, `720p`, `480p`, `SD`, `unknown`, by the short edge
- `stash_scenes_by_video_codec{codec}`, `stash_scenes_by_audio_codec{codec}`: audio `none` means no audio track
- `stash_scenes_by_duration{bucket}`: `<5m`, `5-20m`, `20-60m`, `1h+`
- `stash_scenes_by_rating{rating}`: `1` … `5` stars, or `unrated`
- `stash_scenes_by_added_month{month}`: when the scene was added to Stash (`YYYY-MM`)
- `stash_scenes_by_production_month{month}`: the scene's own date (`YYYY-MM`), for scenes that have one
- `stash_scene_performers_by_age{age}`: scene–performer pairs by the performer's age on the scene's date, ages 18–80.
  Needs both dates

## Tags

Top 100 tags only.

- `stash_tag_played_scenes{tag_name}`: played scenes with this tag
- `stash_tag_top_rated_scenes{tag_name}`: how many of the 100 highest-rated scenes have this tag

## Performers by …

Each counts performers per label value.

- `stash_performers_by_gender{gender}`: Stash's values, e.g. `FEMALE`, `MALE`, `NON_BINARY`, or `unknown`
- `stash_performers_by_ethnicity{ethnicity}`, `stash_performers_by_hair_color{hair_color}`,
  `stash_performers_by_eye_color{eye_color}`, `stash_performers_by_fake_tits{fake_tits}`: as entered in Stash
- `stash_performers_by_country{country}`: the 50 most common countries; the rest are summed as `other`
- `stash_performers_by_height{height_range}`: 5 cm steps, `Under 140cm` … `200cm+`
- `stash_performers_by_cup_size{cup_size}`: the cup letter(s) from measurements such as `32B-24-35`
- `stash_performers_by_rating{rating}`: `1` … `5` stars, or `unrated`

## Top 20

The 20 highest, skipping zeros. Two with the same name are added together.

- `stash_performer_scenes{performer}`, `stash_performer_o_counter{performer}`
- `stash_studio_scenes{studio}`, `stash_studio_o_counter{studio}`

## Images

Stash doesn't index images, so listing them all is slow. The exporter does it in the background once an hour. These
metrics are absent until the first listing finishes.

- `stash_images_organized`, `stash_images_rated`, `stash_images_tagged`, `stash_images_with_performers`
- `stash_images_o_counter`: o-counter summed over all images
- `stash_images_by_resolution{resolution}`, `stash_images_by_format{format}`, `stash_images_by_added_month{month}`
- `stash_images_last_refresh_timestamp_seconds`: Unix time of the last successful listing

## Stash server

These come from a separate query. If it fails, only these and the galleries, studios and tags metrics above go missing,
and `stash_extras_up` is 0.

- `stash_jobs{status}`: jobs in Stash's queue, per status (`ready`, `running`, `finished`, `stopping`, `cancelled`,
  `failed`)
- `stash_job_running_progress`: 0–1 progress of the running job. Absent when no job runs
- `stash_system_status_ok`: 1 if Stash reports its status as OK
- `stash_database_schema_version`
- `stash_info{version}`: always 1; the version is in the label
- `stash_update_available`: 1 if a newer Stash release exists. Checked every 6 hours, in the background. Absent while
  that check fails (Stash asks GitHub, which sometimes refuses)

## Exporter

- `stash_up`: 1 if the last scrape of Stash worked
- `stash_extras_up`: 1 if the Stash server query worked
- `stash_exporter_scrape_duration_seconds`: how long the last scrape took. If it nears Prometheus' `scrape_timeout`,
  raise that (see the README)
- `stash_exporter_scrapes_total{status}`: scrapes so far, `success` or `failure`

A successful scrape is reused for 30 seconds, so several Prometheus servers scraping at once don't multiply the load on
Stash.
