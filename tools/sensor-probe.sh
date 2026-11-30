#!/bin/bash
mkdir -p /tmp/s && cd /tmp/s
D=$(date -u +%d-%b-%Y); N=$(date -u +%Y-%m-%dT%H:%M:%SZ); H=$(date -u -d '-2 hour' +%Y-%m-%dT%H:%M:%SZ)
p(){ u="$1"; echo "=== $u"; rm -f /tmp/b /tmp/h; curl -s -L -m 25 -A "Mozilla/5.0 ambient-s" -H "Origin: https://jacoponatoli.net" -D /tmp/h -o /tmp/b "$u"; echo "status: $(grep -i '^HTTP' /tmp/h 2>/dev/null | tail -1 | tr -d '\r') size: $(stat -c%s /tmp/b 2>/dev/null)"; grep -i "^access-control-allow-origin\|^content-type" /tmp/h 2>/dev/null | tr -d '\r'; head -c 350 /tmp/b 2>/dev/null | tr -d '\0' | tr '\n' ' '; echo; [ -n "$2" ] && cp /tmp/b "$2"; }
p "https://api.energy-charts.info/frequency?region=DE-Freiburg" freq.json
p "https://api.energy-charts.info/public_power?country=de" power_de.json
p "https://api.energy-charts.info/public_power?country=it" power_it.json
p "https://api.energy-charts.info/public_power?country=ie" power_ie.json
p "https://api.carbonintensity.org.uk/generation" uk_gen.json
p "https://data.elexon.co.uk/bmrs/api/v1/system/frequency?format=json&from=$H&to=$N" uk_freq.json
p "https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/eco2mix-national-tr/records?limit=5&order_by=date_heure%20desc" fr.json
p "https://www.smartgriddashboard.com/DashboardService.svc/data?area=demandactual&region=ALL&datefrom=$D+00:00&dateto=$D+23:59" ie.json
p "https://www.smartgriddashboard.com/api/chart/?region=ALL&chartType=demand&dateRange=day&dateFrom=$D&dateTo=$D&areas=demandactual"
p "https://api.eia.gov/v2/electricity/rto/region-data/data/?api_key=DEMO_KEY&frequency=hourly&data[0]=value&facets[respondent][]=PJM&sort[0][column]=period&sort[0][direction]=desc&length=5"
p "https://atlas.ripe.net/api/v2/measurements/1001/latest/?format=json" atlas.json
p "https://stat.ripe.net/data/bgp-update-activity/data.json?resource=AS3333&min_sampling_period=300" ripestat.json
p "https://mempool.space/api/v1/fees/recommended" mempool.json
p "https://mempool.space/api/mempool"
p "https://network.satnogs.org/api/observations/?format=json&status=good" satnogs.json
a=$(python3 -c "import json;d=json.load(open('satnogs.json'));print(next((x['payload'] for x in d if x.get('payload')),''))" 2>/dev/null); echo "audio: $a"; [ -n "$a" ] && p "$a" sat.ogg
p "https://api.adsb.lol/v2/lat/41.9/lon/12.5/dist/50" adsb.json
p "https://api.airplanes.live/v2/point/41.9/12.5/50" airlive.json
p "https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/comptages-routiers-permanents/records?limit=5&order_by=t_1h%20desc" paris.json
p "https://api.tfl.gov.uk/Line/Mode/tube/Status" tfl.json
p "https://api.tfl.gov.uk/BikePoint" 
p "https://www.netzfrequenzmessung.de:9081/frequenz02.xml"
p "https://api.data.gov.sg/v1/transport/carpark-availability"
p "https://data.sensor.community/airrohr/v1/filter/type=DNMS%20(Laerm)"
