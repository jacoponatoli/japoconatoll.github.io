#!/bin/bash
mkdir -p /tmp/s && cd /tmp/s
g(){ curl -s -L -m 40 -o "$1" "$2"; echo "$1 $(stat -c%s "$1")"; }
E=$(date -u -d '-12 min' +%Y-%m-%dT%H:%M:%S); S=$(date -u -d '-72 min' +%Y-%m-%dT%H:%M:%S)
g anmo.mseed "https://service.earthscope.org/fdsnws/dataselect/1/query?net=IU&sta=ANMO&cha=BHZ&starttime=$S&endtime=$E"
g kono.mseed "https://service.earthscope.org/fdsnws/dataselect/1/query?net=IU&sta=KONO&cha=BHZ&starttime=$S&endtime=$E"
n=rpi_orcasound_lab; ts=$(curl -s https://s3-us-west-2.amazonaws.com/audio-orcasound-net/$n/latest.txt | tr -d '\n\r '); echo "$ts" > latest.txt
curl -s https://s3-us-west-2.amazonaws.com/audio-orcasound-net/$n/hls/$ts/live.m3u8 > live.m3u8
for s in $(grep -v '^#' live.m3u8 | tail -3); do g "$s" "https://s3-us-west-2.amazonaws.com/audio-orcasound-net/$n/hls/$ts/$s"; done
g kp.json https://services.swpc.noaa.gov/json/planetary_k_index_1m.json
g xray.json https://services.swpc.noaa.gov/json/goes/primary/xrays-6-hour.json
g protons.json https://services.swpc.noaa.gov/json/goes/primary/integral-protons-6-hour.json
g rtswwind.json https://services.swpc.noaa.gov/json/rtsw/rtsw_wind_1m.json
g rtswmag.json https://services.swpc.noaa.gov/json/rtsw/rtsw_mag_1m.json
g usgs.json https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_hour.geojson
g tide.json "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?date=recent&station=9414290&product=water_level&datum=MLLW&units=metric&time_zone=gmt&format=json&application=ambient_s"
g river.json "https://waterservices.usgs.gov/nwis/iv/?format=json&sites=07010000&parameterCd=00060&siteStatus=active"
g geomag.json "https://geomag.usgs.gov/ws/data/?id=BOU&elements=H&sampling_period=60&format=json&starttime=$(date -u -d '-24 hours' +%Y-%m-%dT%H:%M:%S)Z"
g citizen.json "https://data.sensor.community/airrohr/v1/filter/area=52.52,13.4,12"
g tsnoise.json "https://api.thingspeak.com/channels/public.json?tag=noise"
id=$(python3 -c "import json;print(json.load(open('tsnoise.json'))['channels'][0]['id'])"); g tsfeed.json "https://api.thingspeak.com/channels/$id/feeds.json?results=90"
g iss.json https://api.wheretheiss.at/v1/satellites/25544
g locus.json https://locusonus.org/soundmap/list/
P="64.15,78.22,69.65,60.39,55.95,41.9,38.12,38.72,43.3,37.98,41.01,30.04,22.79,14.72,6.52,-1.29,-33.92,19.08,27.72,29.65,47.89,62.03,35.68,26.21,-6.2,-33.87,-42.88,-41.29,21.31,61.22,49.28,19.43,41.88,40.71,23.11,4.71,-12.05,-16.5,-22.91,-54.8,-53.16,64.18,-77.85,-0.15,-54.0,-3.12,62.01,53.02"
Q="-21.94,15.65,18.96,5.32,-3.19,12.5,13.36,-9.14,5.37,23.73,28.98,31.24,5.52,-17.47,3.38,36.82,18.42,72.88,85.32,91.12,106.91,129.73,139.69,127.68,106.85,151.21,147.33,174.78,-157.86,-149.9,-123.12,-99.13,-87.63,-74.01,-82.37,-74.07,-77.04,-68.15,-43.17,-68.3,-70.91,-51.72,166.67,37.31,-67.5,-60.02,-6.77,158.65"
g weather.json "https://api.open-meteo.com/v1/forecast?latitude=$P&longitude=$Q&current=temperature_2m,relative_humidity_2m,precipitation,cloud_cover,pressure_msl,wind_speed_10m,wind_direction_10m,wind_gusts_10m,is_day"
g marine.json "https://marine-api.open-meteo.com/v1/marine?latitude=39.6,50.1,43.48,36.6,-34.4,-33.9,-17.9,21.7,36.25,63.35,68.1,42.85,-57.5,0.0,-50.0,15.0,-20.0,-56.1&longitude=-9.15,-5.75,-1.6,15.2,18.45,151.3,-149.3,-158.1,-121.85,-19.0,13.4,144.5,-65.0,-140.0,90.0,88.0,12.9,-67.3&current=wave_height,wave_period,wave_direction,swell_wave_height,swell_wave_period"
head -c 300 weather.json; echo; head -c 300 marine.json; echo
