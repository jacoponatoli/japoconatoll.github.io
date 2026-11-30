#!/bin/bash
p(){ u="$1"; echo "=== $u"; curl -s -L -m 25 -A "Mozilla/5.0 ambient-s" -H "Origin: https://jacoponatoli.net" -D /tmp/h -o /tmp/b "$u"; echo "status: $(grep -i '^HTTP' /tmp/h | tail -1 | tr -d '\r') size: $(stat -c%s /tmp/b)"; grep -i "^access-control-allow-origin\|^content-type\|^location" /tmp/h | tr -d '\r'; head -c ${2:-400} /tmp/b | tr -d '\0' | tr '\n' ' ' | cut -c1-${2:-400}; echo; }
p "https://services.swpc.noaa.gov/json/rtsw/rtsw_wind_1m.json" 300
p "https://services.swpc.noaa.gov/json/rtsw/rtsw_mag_1m.json" 300
p "https://services.swpc.noaa.gov/products/solar-wind/plasma-2-hour.json" 300
p "https://geomag.usgs.gov/ws/data/?id=BOU&elements=H,Z&sampling_period=1&format=json&starttime=$(date -u -d '-10 min' +%Y-%m-%dT%H:%M:%SZ)" 500
p "https://data.sensor.community/airrohr/v1/filter/area=41.9,12.5,15" 600
p "https://api.opensensemap.org/boxes?bbox=12.3,41.8,12.6,42.0&full=true&date=$(date -u -d '-30 min' +%Y-%m-%dT%H:%M:%SZ)" 600
p "https://api.smartcitizen.me/v0/devices?q[last_reading_at_gt]=$(date -u -d '-1 hour' +%Y-%m-%dT%H:%M:%SZ)&per_page=3" 800
curl -s https://live.orcasound.net/api/json/feeds | python3 -c "import json,sys;d=json.load(sys.stdin)['data'];[print(x['attributes'].get('node_name'),x['attributes'].get('bucket'),x['attributes'].get('name'),x['attributes'].get('location_point')) for x in d]"
for n in rpi_orcasound_lab rpi_port_townsend rpi_bush_point rpi_sunset_bay rpi_north_sjc rpi_mast_center; do
  ts=$(curl -s https://s3-us-west-2.amazonaws.com/audio-orcasound-net/$n/latest.txt | tr -d '\n\r '); echo "$n latest=$ts now=$(date +%s)"
  p "https://s3-us-west-2.amazonaws.com/audio-orcasound-net/$n/hls/$ts/live.m3u8" 400
done
n=rpi_orcasound_lab; ts=$(curl -s https://s3-us-west-2.amazonaws.com/audio-orcasound-net/$n/latest.txt | tr -d '\n\r ')
seg=$(curl -s https://s3-us-west-2.amazonaws.com/audio-orcasound-net/$n/hls/$ts/live.m3u8 | grep -v '^#' | tail -1)
p "https://s3-us-west-2.amazonaws.com/audio-orcasound-net/$n/hls/$ts/$seg" 0
xxd /tmp/b | head -5; ffprobe -hide_banner /tmp/b 2>&1 | tail -4
p "https://service.earthscope.org/fdsnws/dataselect/1/query?net=IU&sta=ANMO&loc=00&cha=BHZ&starttime=$(date -u -d '-30 min' +%Y-%m-%dT%H:%M:%S)&endtime=$(date -u -d '-29 min' +%Y-%m-%dT%H:%M:%S)" 0
p "https://www.seismicportal.eu/fdsnws/event/1/query?limit=2&format=json" 100
p "https://locusonus.org/soundmap/server_status.json" 500
p "https://locusonus.org/soundmap/list/" 300
p "http://locusonus.org:8000/status-json.xsl" 500
p "https://api.radio-browser.info/json/stations/bytag/soundscape?limit=5" 300
p "https://api.thingspeak.com/channels/public.json?tag=noise" 600
p "https://api.thingspeak.com/channels/public.json?tag=seismometer" 600
p "https://api.waqi.info/feed/here/?token=demo" 200
p "https://www.ncei.noaa.gov/access/services/data/v1" 100
p "https://hydrophone.nps.gov/" 100
