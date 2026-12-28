import urllib.request, json
UA={"User-Agent":"AMBIENT-S/1.0 (jacoponatoli.net/ambient-s; art project, sensors only)","Origin":"https://jacoponatoli.net"}
def p(u,n=700):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60); b=r.read()
        print("=== OK",r.status,u,"| ACAO:",r.headers.get("Access-Control-Allow-Origin"),"| len",len(b)); print(b[:n].decode("utf-8","replace")); return b
    except Exception as e: print("=== FAIL",u,e); return None
for u in ["https://tilde.geonet.org.nz/v4/data/coastal/AUCT/water-height/40/15s/nil/latest/1d",
          "https://tilde.geonet.org.nz/v4/data/coastal/AUCT/water-height/40/15s/nil/latest/12h",
          "https://tilde.geonet.org.nz/v4/data/coastal/AUCT/water-height-detided/40/15s/nil/latest/1d"]:
    b=p(u,500)
    if b:
        try:
            j=json.loads(b); print(type(j).__name__, (list(j[0].keys()) if isinstance(j,list) else list(j.keys())))
            d=(j[0] if isinstance(j,list) else j).get("data",[]); print("n",len(d),d[:2],d[-2:])
        except Exception as e: print(e)
b=p("https://tilde.geonet.org.nz/v4/dataSummary/coastal",10)
if b:
    j=json.loads(b); print([(k,v["stationLocality"],v["latitude"],v["longitude"],list(v["sensorCodes"])) for k,v in j["domain"]["coastal"]["stations"].items()])
p("https://sta.colife.org.tw/STA_AirQuality_EPAIoT/v1.0/Datastreams?$top=3&$expand=Thing($select=name,properties),Observations($top=1;$orderby=phenomenonTime%20desc)&$select=name,description,unitOfMeasurement",2500)
p("https://sta.colife.org.tw/STA_AirQuality_EPAIoT/v1.0/Things?$top=2&$expand=Locations($select=location),Datastreams($select=name;$expand=Observations($top=1;$orderby=phenomenonTime%20desc;$select=result,phenomenonTime))&$select=name,properties",2500)
b=p("https://data.sensor.community/static/v2/data.json",10)
if b:
    j=json.loads(b); c={}
    for x in j: c[x["location"]["country"]]=c.get(x["location"]["country"],0)+1
    AF="DZ AO BJ BW BF BI CM CV CF TD KM CD CG CI DJ EG GQ ER ET GA GM GH GN GW KE LS LR LY MG MW ML MR MU MA MZ NA NE NG RW ST SN SC SL SO ZA SS SD SZ TZ TG TN UG ZM ZW".split()
    print("africa",{k:v for k,v in c.items() if k in AF}); print("latam",{k:v for k,v in c.items() if k in "MX GT HN SV NI CR PA CO VE EC PE BO CL AR UY PY BR CU DO".split()})
p("https://www.jma.go.jp/bosai/amedas/data/point/44132/20261228_15.json",400)
