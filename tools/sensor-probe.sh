#!/bin/bash
mkdir -p /tmp/s && cd /tmp/s
N=$(date -u +%Y-%m-%dT%H:%M:%SZ); H=$(date -u -d '-3 hour' +%Y-%m-%dT%H:%M:%SZ); D=$(date -u -d '-2 hour' +%Y-%m-%dT%H:%M:%SZ)
p(){ u="$1"; echo "=== $u"; rm -f /tmp/b /tmp/h; curl -s -L -m 25 -A "Mozilla/5.0 ambient-s" -H "Origin: https://jacoponatoli.net" -D /tmp/h -o /tmp/b "$u"; echo "status: $(grep -i '^HTTP' /tmp/h 2>/dev/null | tail -1 | tr -d '\r') size: $(stat -c%s /tmp/b 2>/dev/null)"; grep -i "^access-control-allow-origin\|^content-type" /tmp/h 2>/dev/null | tr -d '\r'; head -c 260 /tmp/b 2>/dev/null | tr -d '\0' | tr '\n' ' '; echo; [ -n "$2" ] && cp /tmp/b "$2"; }
p "https://api.p2pquake.net/v2/history?codes=551&limit=3" p2p.json
p "https://www.jma.go.jp/bosai/quake/data/list.json"
p "https://www.jma.go.jp/bosai/amedas/data/latest_time.txt"
p "https://data.weather.gov.hk/weatherAPI/opendata/weather.php?dataType=rhrread&lang=en" hk.json
p "https://data.weather.gov.hk/weatherAPI/opendata/opendata.php?dataType=LHL&lang=en&rformat=json"
p "https://data.weather.gov.hk/weatherAPI/opendata/earthquake.php?dataType=qem&lang=en"
p "https://api.data.gov.sg/v1/environment/rainfall" sgrain.json
p "https://api.data.gov.sg/v1/environment/wind-speed"
p "https://api.data.gov.sg/v1/transport/taxi-availability" sgtaxi.json
p "https://api.waqi.info/feed/shanghai/?token=demo" waqi.json
p "https://api.sensors.africa/v2/data/?format=json"
p "https://api.sensors.africa/v1/now/"
p "https://api.sensors.africa/static/v2/data.json"
for a in "-1.29,36.82,40 Nairobi" "6.52,3.38,40 Lagos" "0.35,32.58,40 Kampala" "-6.8,39.28,40 DarEsSalaam" "28.6,77.2,40 Delhi" "12.97,77.59,40 Bangalore" "19.08,72.88,40 Mumbai" "39.9,116.4,60 Beijing" "35.68,139.69,40 Tokyo" "19.43,-99.13,40 MexicoCity" "-33.45,-70.66,40 Santiago" "4.71,-74.07,40 Bogota" "-23.55,-46.63,40 SaoPaulo" "14.6,121,40 Manila" "13.75,100.5,40 Bangkok" "-26.2,28.04,40 Johannesburg" "33.6,-7.6,40 Casablanca" "30.04,31.24,40 Cairo" "24.86,67.0,40 Karachi" "41.3,69.24,40 Tashkent"; do set -- $a; echo "SC $2 $(curl -s -m 20 "https://data.sensor.community/airrohr/v1/filter/area=$1" | python3 -c "import json,sys;d=json.load(sys.stdin);print(len(d),len(set(x['location']['id'] for x in d)))" 2>&1 | tail -1)"; done
for b in "-20,-35,52,37 Africa" "68,6,97,36 India" "129,30,146,46 Japan" "73,18,135,53 China" "-118,-56,-34,33 LatAm" "90,-11,141,28 SEAsia"; do set -- $b; echo "OSM $2 $(curl -s -m 30 "https://api.opensensemap.org/boxes?bbox=$1&date=$D&minimal=true" | python3 -c "import json,sys;d=json.load(sys.stdin);print(len(d))" 2>&1 | tail -1)"; done
p "https://api.opensensemap.org/boxes?bbox=68,6,97,36&date=$D&full=true" osm_in.json
p "https://api.smartcitizen.me/v0/devices?near=28.6,77.2&per_page=3"
p "https://api.ioc-sealevelmonitoring.org/service.php?query=data&code=zanz&format=json&timestart=$(date -u -d '-6 hour' +%Y-%m-%d%%20%H:%M)&timestop=$(date -u +%Y-%m-%d%%20%H:%M)"
p "https://www.ioc-sealevelmonitoring.org/service.php?query=data&code=zanz&format=json&period=0.5" ioc.json
p "https://www.ioc-sealevelmonitoring.org/service.php?query=stationlist&showall=a&format=json" iocst.json
p "https://imag-data.bgs.ac.uk/GIN_V1/hapi/catalog" hapi.json
p "https://imag-data.bgs.ac.uk/GIN_V1/hapi/data?id=kak/best-avail/PT1M/xyzf&time.min=$H&time.max=$N&format=json" hapikak.json
p "https://imag-data.bgs.ac.uk/GIN_V1/hapi/data?dataset=hyb/best-avail/PT1M/xyzf&start=$H&stop=$N&format=json"
p "https://visualisations.aemo.com.au/aemo/apps/api/report/ELEC_NEM_SUMMARY" aemo.json
p "https://www.tepco.co.jp/forecast/html/images/juyo-d1-j.csv"
p "https://integra.ons.org.br/api/energiaagora/GetBalancoEnergetico/null" ons.json
p "https://rt.data.gov.hk/v1/transport/mtr/getSchedule.php?line=TKL&sta=TKO" mtr.json
p "https://api.thingspeak.com/channels/public.json?tag=india"
p "https://locusonus.org/soundmap/list/" locus.json
python3 -c "import json;l=json.load(open('locus.json'));print('locus',len(l));print([ (x.get('city'),x.get('country')) for x in l])" 2>&1 | cut -c1-1500
E=$(date -u -d '-12 min' +%Y-%m-%dT%H:%M:%S); S=$(date -u -d '-22 min' +%Y-%m-%dT%H:%M:%S)
for s in IC.BJT IC.KMI IC.LSA IC.SSE IC.WMQ IC.XAN IC.ENH IC.HIA IC.MDJ IC.QIZ II.MBAR II.SUR IU.KMBO II.ABPO G.TAM II.ASCN IU.KOWA G.HYB II.NIL IU.CHTO II.KAPI II.ERM G.INU IU.OTAV IU.LCO IU.NNA IU.SAML IU.TEIG IU.PTGA G.SPB IU.SDV IU.PMG II.UOSS II.RAYN II.KIV G.ATD G.MBO G.KOG IU.ADK IU.HKT II.BORG; do n=${s%.*};t=${s#*.}; curl -s -m 25 -o /tmp/x "https://service.earthscope.org/fdsnws/dataselect/1/query?net=$n&sta=$t&cha=BHZ&starttime=$S&endtime=$E"; echo "SEIS $s $(stat -c%s /tmp/x)"; done
