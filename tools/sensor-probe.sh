#!/bin/bash
mkdir -p /tmp/s && cd /tmp/s
p(){ u="$1"; echo "=== $u"; rm -f /tmp/b /tmp/h; curl -s -L -m 30 -A "Mozilla/5.0 ambient-s" -H "Origin: https://jacoponatoli.net" -D /tmp/h -o /tmp/b "$u"; echo "status: $(grep -i '^HTTP' /tmp/h 2>/dev/null | tail -1 | tr -d '\r') size: $(stat -c%s /tmp/b 2>/dev/null) type: $(grep -i '^content-type' /tmp/h | tail -1 | tr -d '\r')"; grep -i "^access-control-allow-origin" /tmp/h 2>/dev/null | tr -d '\r'; head -c 400 /tmp/b 2>/dev/null | tr -d '\0' | tr '\n' ' '; echo; [ -n "$2" ] && cp /tmp/b "$2"; }
p "https://eyes.nasa.gov/dsn/data/dsn.xml" dsn.xml
p "https://eyes.nasa.gov/dsn/config.xml" dsnconfig.xml
p "https://api.nasa.gov/DONKI/FLR?api_key=DEMO_KEY" donkiflr.json
p "https://api.nasa.gov/DONKI/notifications?api_key=DEMO_KEY&type=all" donkinot.json
p "https://api.nasa.gov/neo/rest/v1/feed/today?api_key=DEMO_KEY" neo.json
p "https://ssd-api.jpl.nasa.gov/fireball.api?limit=20" fireball.json
p "https://ssd-api.jpl.nasa.gov/cad.api?dist-max=0.05&date-min=now&date-max=%2B30" cad.json
p "https://services.swpc.noaa.gov/json/ovation_aurora_latest.json" aurora.json
p "https://services.swpc.noaa.gov/json/f107_cm_flux.json" f107.json
p "https://services.swpc.noaa.gov/json/goes/primary/magnetometers-6-hour.json" goesmag.json
p "https://services.swpc.noaa.gov/json/goes/primary/integral-electrons-1-day.json" goese.json
p "https://services.swpc.noaa.gov/products/solar-wind/plasma-1-day.json" plasma.json
p "https://services.swpc.noaa.gov/json/solar-radio-flux.json" radio.json
p "https://services.swpc.noaa.gov/json/sunspot_report.json" sunspots.json
p "https://celestrak.org/NORAD/elements/gp.php?GROUP=stations&FORMAT=json" stations.json
p "https://celestrak.org/NORAD/elements/gp.php?GROUP=gps-ops&FORMAT=json" gps.json
p "https://celestrak.org/NORAD/elements/gp.php?GROUP=weather&FORMAT=json" weather.json
p "https://celestrak.org/NORAD/elements/gp.php?GROUP=amateur&FORMAT=json" amateur.json
p "https://network.satnogs.org/api/observations/?format=json&status=good" satobs.json
p "https://db.satnogs.org/api/satellites/?format=json&status=alive" satdb.json
U=$(python3 -c "import json;d=json.load(open('satobs.json'));d=d if isinstance(d,list) else d.get('results',[]);o=[x for x in d if x.get('archive_url') or x.get('payload')];print((o[0].get('payload') or o[0].get('archive_url')) if o else '')" 2>/dev/null); echo "payload url: $U"
[ -n "$U" ] && p "$U" sataudio.ogg
python3 -c "import json;d=json.load(open('satobs.json'));d=d if isinstance(d,list) else d.get('results',[]);print(json.dumps(d[0],indent=0)[:1500])" 2>/dev/null
p "https://gracedb.ligo.org/api/superevents/?format=json&count=10" grace.json
p "https://www.nmdb.eu/nest/draw_graph.php?formchk=1&stations[]=OULU&tabchoice=revori&dtype=corr_for_efficiency&tresolution=60&force=1&yunits=0&date_choice=last&last_days=1&output=ascii" nmdb.txt
p "https://api.helioviewer.org/v2/getClosestImage/?date=2026-12-01T00:00:00Z&sourceId=14" helio.json
p "https://api.wheretheiss.at/v1/satellites/25544"
p "https://gcn.nasa.gov/circulars?format=json"
p "https://api.spacexdata.com/v5/launches/latest"
p "https://ll.thespacedevs.com/2.2.0/launch/upcoming/?limit=5&mode=list" launches.json
p "https://www.heavens-above.com/"
ls -la
