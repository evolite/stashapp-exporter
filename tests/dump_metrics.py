"""Print the exporter's /metrics output for the fake Stash, for `promtool check metrics` in CI."""

import sys

from .scrape import exposition

sys.stdout.write(exposition())
