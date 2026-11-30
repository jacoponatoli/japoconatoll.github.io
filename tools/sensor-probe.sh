#!/bin/bash
mkdir -p /tmp/s && cd /tmp/s
S=$(date -u -d '-24 hours' +%Y-%m-%dT%H:%M:%S); E=$(date -u +%Y-%m-%dT%H:%M:%S)
for u in "https://geomag.usgs.gov/ws/data/?id=BOU&elements=H&sampling_period=60&format=json&starttime=${S}Z" \
 "https://geomag.usgs.gov/ws/data/?id=BOU&elements=H&sampling_period=60&format=json&starttime=${S}Z&endtime=${E}Z" \
 "https://geomag.usgs.gov/ws/data/?id=BOU&elements=H&sampling_period=60.0&format=json&starttime=${S}Z&endtime=${E}Z" \
 "https://geomag.usgs.gov/ws/data/?id=BOU&elements=H,Z&sampling_period=60&format=json&starttime=${S}Z&endtime=${E}Z" \
 "https://geomag.usgs.gov/ws/data/?id=BOU&elements=H&sampling_period=1&format=json&starttime=$(date -u -d '-1 hour' +%Y-%m-%dT%H:%M:%S)Z&endtime=${E}Z" \
 "https://geomag.usgs.gov/ws/algorithms/?" \
 "https://geomag.usgs.gov/ws/data/?id=HON&elements=H&sampling_period=60&format=json&starttime=${S}Z&endtime=${E}Z" \
 "https://geomag.usgs.gov/ws/data/?id=BOU&elements=H&sampling_period=60&type=variation&format=json&starttime=${S}Z&endtime=${E}Z"; do
 echo "=== $u"; curl -s -m 30 -D /tmp/h -o /tmp/b "$u"; head -1 /tmp/h; echo "size $(stat -c%s /tmp/b)"; head -c 250 /tmp/b; echo; done
