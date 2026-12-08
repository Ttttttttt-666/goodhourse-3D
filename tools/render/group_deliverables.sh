#!/usr/bin/env bash
# Group final renders into the delivery sub-folders required by the brief.
set -euo pipefail
cd "$(dirname "$0")/.."
R=renders
mkdir -p "$R/daylight" "$R/cloudy" "$R/sunset"

cp "$R/exterior/0"{1,2,3,4,5,6,7}_*daylight.png "$R/daylight"/
cp "$R/interior/"{09,10,11,12,13,14,15,16}_*daylight.png "$R/daylight"/
cp "$R/landscape/01_courtyard_daylight.png" "$R/daylight"/

cp "$R/exterior/08_front_cloudy.png" "$R/cloudy"/
cp "$R/exterior/09_left45_cloudy.png" "$R/cloudy"/

cp "$R/exterior/10_front_sunset.png" "$R/sunset"/
cp "$R/exterior/11_left45_sunset.png" "$R/sunset"/
cp "$R/interior/17_living_sunset.png" "$R/sunset"/
cp "$R/landscape/02_courtyard_sunset.png" "$R/sunset"/

ls -1 "$R/daylight" "$R/cloudy" "$R/sunset"
