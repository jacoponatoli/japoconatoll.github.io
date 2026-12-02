#!/bin/bash
mkdir -p /tmp/s && cd /tmp/s
p(){ u="$1"; echo "=== $u"; rm -f /tmp/b /tmp/h; curl -s -L -m 30 -A "Mozilla/5.0 ambient-s" -H "Origin: https://jacoponatoli.net" -D /tmp/h -o /tmp/b "$u"; echo "status: $(grep -i '^HTTP' /tmp/h 2>/dev/null | tail -1 | tr -d '\r') size: $(stat -c%s /tmp/b 2>/dev/null)"; grep -i "^access-control-allow-origin" /tmp/h 2>/dev/null | tr -d '\r'; head -c 300 /tmp/b 2>/dev/null | tr -d '\0' | tr '\n' ' '; echo; [ -n "$2" ] && cp /tmp/b "$2"; }
TS=$(date -u -d '-24 hour' +%Y-%m-%d%%20%H:%M); TE=$(date -u +%Y-%m-%d%%20%H:%M)
p "https://www.ioc-sealevelmonitoring.org/service.php?query=data&code=chenn&timestart=$TS&timestop=$TE&format=json" ioc1.json
p "https://www.ioc-sealevelmonitoring.org/service.php?query=data&code=lamu&period=1&format=json" ioc2.json
p "https://www.ioc-sealevelmonitoring.org/service.php?query=data&code=hako&timestart=$TS&timestop=$TE&format=json"
p "https://imag-data.bgs.ac.uk/GIN_V1/hapi/info?id=kak/best-avail/PT1M/hdzf" kakinfo.json
p "https://imag-data.bgs.ac.uk/GIN_V1/hapi/info?id=hyb/best-avail/PT1M/hdzf"
p "https://imag-data.bgs.ac.uk/GIN_V1/hapi/info?id=mbo/best-avail/PT1M/hdzf"
ST=$(python3 -c "import json;print(json.load(open('kakinfo.json'))['stopDate'])" 2>/dev/null); echo "kak stop $ST"
A=$(python3 -c "import datetime as d;s='$ST'.replace('Z','');t=d.datetime.fromisoformat(s);print((t-d.timedelta(hours=24)).strftime('%Y-%m-%dT%H:%M:%SZ'))" 2>/dev/null)
p "https://imag-data.bgs.ac.uk/GIN_V1/hapi/data?id=kak/best-avail/PT1M/hdzf&time.min=$A&time.max=$ST&parameters=Field_Vector&format=json" kakdata.json
p "https://imag-data.bgs.ac.uk/GIN_V1/GINServices?Request=GetData&observatoryIagaCode=KAK&samplesPerDay=minute&dataStartDate=$(date -u +%Y-%m-%d)&dataDuration=1&publicationState=best-avail&format=json" kakgin.json
p "https://www.jma.go.jp/bosai/amedas/const/amedastable.json" amedtab.json
L=$(curl -s https://www.jma.go.jp/bosai/amedas/data/latest_time.txt); K=$(python3 -c "import datetime as d;print(d.datetime.fromisoformat('$L').strftime('%Y%m%d%H%M%S'))")
p "https://www.jma.go.jp/bosai/amedas/data/map/$K.json" amedmap.json
p "https://api.opensensemap.org/boxes?bbox=68,6,97,36&date=$(date -u -d '-1 hour' +%Y-%m-%dT%H:%M:%SZ)&full=true" osmin.json
p "https://api.opensensemap.org/boxes?bbox=-20,-35,52,37&date=$(date -u -d '-1 hour' +%Y-%m-%dT%H:%M:%SZ)&full=true" osmaf.json
p "https://api.opensensemap.org/boxes?bbox=-118,-56,-34,33&date=$(date -u -d '-1 hour' +%Y-%m-%dT%H:%M:%SZ)&full=true" osmla.json
p "https://api.opensensemap.org/boxes?bbox=73,18,135,53&date=$(date -u -d '-1 hour' +%Y-%m-%dT%H:%M:%SZ)&full=true" osmcn.json
p "https://api.thingspeak.com/channels/public.json?tag=india&page=1" tsin.json
