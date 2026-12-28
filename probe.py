import urllib.request, json, sys
UA={"User-Agent":"AMBIENT-S/1.0 (jacoponatoli.net/ambient-s; art project, sensors only)","Origin":"https://jacoponatoli.net"}
def p(u,n=700):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40); b=r.read()
        print("=== OK",r.status,u,"| ACAO:",r.headers.get("Access-Control-Allow-Origin"),"| len",len(b)); print(b[:n].decode("utf-8","replace")); return b
    except Exception as e: print("=== FAIL",u,e); return None
lt=p("https://www.jma.go.jp/bosai/amedas/data/latest_time.txt")
if lt:
    s=lt.decode()[:19].replace("-","").replace("T","").replace(":","")
    b=p(f"https://www.jma.go.jp/bosai/amedas/data/map/{s}.json",300)
    if b:
        j=json.loads(b); sn=[(k,v["snow"]) for k,v in j.items() if "snow" in v]; print("stations",len(j),"with snow",len(sn),sn[:8])
    p("https://www.jma.go.jp/bosai/amedas/const/amedastable.json",400)
p("https://data.weather.gov.hk/weatherAPI/opendata/opendata.php?dataType=LHL&lang=en&rformat=json")
p("https://data.weather.gov.hk/weatherAPI/opendata/weather.php?dataType=rhrread&lang=en",1500)
p("https://api.sensors.africa/v2/data/?format=json",900)
p("https://api.sensors.africa/static/v2/data.json",600)
p("https://api.sensors.africa/v1/now/",600)
p("https://data.sensor.community/static/v2/data.json",300)
p("https://tilde.geonet.org.nz/v4/dataSummary/coastal",1200)
p("https://tilde.geonet.org.nz/v4/data/coastal/AUCT/water-height/40/1min/nil/latest/1d",600)
p("https://tilde.geonet.org.nz/v4/data/coastal/AUCT/water-height/41/1min/nil/latest/1d",600)
p("https://sta.ci.taiwan.gov.tw/STA_WaterResource_v2/v1.0/Things?$top=2",900)
p("https://sta.colife.org.tw/STA_AirQuality_EPAIoT/v1.0/Things?$top=1",600)
p("https://erddap.ifremer.fr/erddap/tabledap/ArgoFloats.json?platform_number,time,pres,psal&time%3E=now-3days&pres%3C=8",400)
p("https://erddap.ifremer.fr/erddap/tabledap/ArgoFloats.json?platform_number,time&time%3E=now-2days",400)
