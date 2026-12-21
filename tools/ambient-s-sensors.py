#!/usr/bin/env python3
"""AMBIENT S — the sensors that a browser cannot read by itself.

Some instruments of the world publish their data without the permission (CORS) a web page needs to read them:
the ocean buoys of NOAA, the citizens' Geiger counters of Safecast, the aircraft seen by OpenSky, the sea ice of
NSIDC, the Argo floats, the meteor cameras of the Global Meteor Network, the CO2 of Mauna Loa, the Smart Citizen
kits, the tsunami centres, the power system of Denmark, the neutron monitors, the gravitational waves, the
rockets; and since 21 December 2026 the DART stations on the ocean floor, the weather stations on the ice
of Antarctica (AMRDC), the ionosondes of the world (GIRO, through KC2G) and the river gauges of Brazil (ANA). This script reads them every twenty minutes (GitHub Actions) and writes two small files, sensors.json
and cosmo.json, in the branch "cosmo-data", from where AMBIENT S reads them. Nothing is invented: if a source does
not answer, its part is simply missing. Standard library only.
"""
import csv, io, json, os, re, sys, time, urllib.request, urllib.parse, urllib.error, xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

UA = {"User-Agent": "AMBIENT-S/1.0 (jacoponatoli.net/ambient-s; art project, sensors only)"}
NOW = datetime.now(timezone.utc)
OUT = sys.argv[1] if len(sys.argv) > 1 else "out"


def get(url, timeout=30, binary=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        b = r.read()
    return b if binary else b.decode("utf-8", "replace")


def getj(url, timeout=30):
    return json.loads(get(url, timeout))


def num(x):
    try:
        v = float(x)
        return v if v == v else None
    except Exception:
        return None


def step(name, fn, res):
    t0 = time.time()
    try:
        v = fn()
        if v:
            res[name] = v
        print(f"{name}: ok ({time.time() - t0:.1f} s)")
    except Exception as e:
        print(f"{name}: failed ({e.__class__.__name__}: {str(e)[:120]})")


# ---------------- the sea ----------------
def ndbc():
    """the latest observation of every NOAA buoy: wind, waves, water and air temperature, pressure"""
    names = {}
    try:
        root = ET.fromstring(get("https://www.ndbc.noaa.gov/activestations.xml", 40))
        for s in root.iter("station"):
            names[s.get("id", "").upper()] = s.get("name", "")
    except Exception as e:
        print("  (no station names)", e)
    rows = []
    for line in get("https://www.ndbc.noaa.gov/data/latest_obs/latest_obs.txt", 40).splitlines():
        if line.startswith("#") or not line.strip():
            continue
        p = line.split()
        if len(p) < 19:
            continue
        mm = lambda i: None if p[i] == "MM" else num(p[i])
        d = {"id": p[0], "lat": num(p[1]), "lon": num(p[2]), "wdir": mm(8), "wspd": mm(9), "gst": mm(10), "wvht": mm(11),
             "dpd": mm(12), "pres": mm(15), "atmp": mm(17), "wtmp": mm(18)}
        try:
            d["t"] = datetime(int(p[3]), int(p[4]), int(p[5]), int(p[6]), int(p[7]), tzinfo=timezone.utc).isoformat()[:16]
        except Exception:
            pass
        if d["wvht"] is None and d["wspd"] is None:
            continue
        nm = names.get(p[0].upper(), "")
        d["name"] = re.sub(r"\s+", " ", nm).strip()[:60]
        rows.append(d)
    rows.sort(key=lambda d: (d["wvht"] is None, -(d["wvht"] or 0)))
    return rows[:160]


def argo():
    """the Argo floats: salinity and temperature of the sea surface, the last profile of each float in three days"""
    q = ("platform_number,time,latitude,longitude,pres,psal,temp&time%3E=now-3days&pres%3C=8&psal%3E=1"
         "&orderByMax(%22platform_number,time%22)")
    try:
        j = getj("https://erddap.ifremer.fr/erddap/tabledap/ArgoFloats.json?" + q, 90)
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        # ERDDAP answers 404 when nothing matches: the floats report late, look a week back
        j = getj("https://erddap.ifremer.fr/erddap/tabledap/ArgoFloats.json?" + q.replace("now-3days", "now-8days"), 90)
    cols = j["table"]["columnNames"]
    out = []
    for r in j["table"]["rows"]:
        d = dict(zip(cols, r))
        if d.get("psal") is None or d.get("latitude") is None:
            continue
        out.append({"id": str(d["platform_number"]).strip(), "t": str(d["time"])[:16], "lat": round(d["latitude"], 2),
                    "lon": round(d["longitude"], 2), "psal": round(d["psal"], 3), "temp": None if d.get("temp") is None else round(d["temp"], 2)})
    return out[:150]


def ice():
    """the sea ice of the two poles, day by day (NSIDC Sea Ice Index)"""
    res = {}
    for pole, letter in (("north", "N"), ("south", "S")):
        txt = None
        for v in ("v4.0", "v3.0"):
            try:
                txt = get(f"https://noaadata.apps.nsidc.org/NOAA/G02135/{pole}/daily/data/{letter}_seaice_extent_daily_{v}.csv", 60)
                break
            except Exception:
                continue
        if not txt:
            continue
        rows = []
        for r in csv.reader(io.StringIO(txt)):
            if len(r) < 4:
                continue
            try:
                y, m, d, e = int(r[0]), int(r[1]), int(r[2]), float(r[3])
                rows.append((f"{y:04d}-{m:02d}-{d:02d}", e))
            except Exception:
                continue
        if not rows:
            continue
        last = rows[-1]
        ago = None
        target = (datetime.fromisoformat(last[0]) - timedelta(days=365)).date().isoformat()
        for dte, e in rows:
            if dte <= target:
                ago = e
        res[pole] = {"date": last[0], "extent": last[1], "year_ago": ago, "last60": [round(e, 3) for _, e in rows[-60:]]}
    return res


def tsunami():
    """the bulletins of the two American tsunami centres"""
    out = []
    for feed in ("PAAQAtom.xml", "PHEBAtom.xml"):
        try:
            x = get("https://www.tsunami.gov/events/xml/" + feed, 30)
            root = ET.fromstring(x)
            ns = {"a": "http://www.w3.org/2005/Atom", "geo": "http://www.w3.org/2003/01/geo/wgs84_pos#"}
            for e in root.findall("a:entry", ns)[:3]:
                t = (e.findtext("a:title", "", ns) or "").strip()
                u = (e.findtext("a:updated", "", ns) or "").strip()
                la, lo = e.findtext("geo:lat", None, ns), e.findtext("geo:long", None, ns)
                out.append({"title": t[:120], "t": u[:16], "lat": num(la), "lon": num(lo), "centre": "Alaska" if feed.startswith("PAAQ") else "Hawaii"})
        except Exception as ex:
            print("  tsunami", feed, ex)
    return out


# ---------------- the air and the cosmos ----------------
def meteors():
    """yesterday's meteors, seen by the cameras of the Global Meteor Network"""
    txt = get("https://globalmeteornetwork.org/data/traj_summary_data/daily/traj_summary_yesterday.txt", 90)
    head = [l for l in txt.splitlines()[:6] if l.startswith("#") and ";" in l]
    lines = [l for l in txt.splitlines() if l and not l.startswith("#")]
    cols = [";".join(c).lower() for c in zip(*[h.lstrip("#").split(";") for h in head[:2]])] if len(head) >= 2 else []

    def idx(*keys):
        for i, c in enumerate(cols):
            if all(k in c for k in keys):
                return i
        return None
    iT, iCode, iV, iLat, iLon, iH, iMag = idx("utc"), idx("iau", "code"), idx("vgeo"), idx("latbeg"), idx("lonbeg"), idx("htbeg"), idx("peak", "mag")
    out = []
    for l in lines:
        p = [x.strip() for x in l.split(";")]
        g = lambda i: p[i] if i is not None and i < len(p) else None
        out.append({"t": (g(iT) or "")[:19], "shower": g(iCode), "v": num(g(iV)), "lat": num(g(iLat)), "lon": num(g(iLon)), "h": num(g(iH)), "mag": num(g(iMag))})
    showers = {}
    for m in out:
        s = m["shower"] or "..."
        showers[s] = showers.get(s, 0) + 1
    step_ = max(1, len(out) // 160)
    return {"n": len(out), "showers": dict(sorted(showers.items(), key=lambda kv: -kv[1])[:8]), "sample": out[::step_][:160]}


def co2():
    """the carbon dioxide of the air of the whole planet, measured on Mauna Loa"""
    rows = []
    for l in get("https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_daily_mlo.txt", 60).splitlines():
        if l.startswith("#") or not l.strip():
            continue
        p = l.split()
        try:
            rows.append((f"{int(p[0]):04d}-{int(p[1]):02d}-{int(p[2]):02d}", float(p[4])))
        except Exception:
            continue
    if not rows:
        return None
    last = rows[-1]
    target = (datetime.fromisoformat(last[0]) - timedelta(days=365)).date().isoformat()
    ago = next((v for d, v in reversed(rows) if d <= target), None)
    return {"date": last[0], "ppm": last[1], "year_ago": ago, "last60": [v for _, v in rows[-60:]]}


def sunspots():
    j = getj("https://services.swpc.noaa.gov/json/solar-cycle/observed-solar-cycle-indices.json", 60)
    l = j[-1]
    return {"month": l.get("time-tag"), "ssn": l.get("ssn"), "f107": l.get("f10.7")}


def opensky():
    """every aircraft in the air now, as the receivers of the OpenSky Network see them"""
    j = getj("https://opensky-network.org/api/states/all", 60)
    st = j.get("states") or []
    air = [s for s in st if s and not s[8] and s[5] is not None and s[6] is not None]
    countries = {}
    for s in air:
        countries[s[2]] = countries.get(s[2], 0) + 1
    step_ = max(1, len(air) // 300)
    sample = [{"cs": (s[1] or "").strip(), "c": s[2], "lon": round(s[5], 2), "lat": round(s[6], 2), "alt": s[7], "v": s[9], "hd": s[10], "vr": s[11]} for s in air[::step_][:300]]
    return {"time": j.get("time"), "n": len(air), "countries": dict(sorted(countries.items(), key=lambda kv: -kv[1])[:10]), "sample": sample}


# ---------------- the cities and the machines ----------------
def safecast():
    """the Geiger counters of the citizens of Safecast: the last measurements"""
    since = (NOW - timedelta(hours=36)).strftime("%Y-%m-%d %H:%M")
    j = getj("https://api.safecast.org/measurements.json?" + urllib.parse.urlencode({"captured_after": since, "per_page": 200}), 60)
    out = []
    for m in j:
        if m.get("latitude") is None or m.get("value") is None:
            continue
        out.append({"lat": round(m["latitude"], 3), "lon": round(m["longitude"], 3), "value": m["value"], "unit": m.get("unit"),
                    "place": (m.get("location_name") or "")[:60], "t": (m.get("captured_at") or "")[:16]})
    return out[:150]


def smartcitizen():
    """the Smart Citizen kits that are publishing now: light, noise, air"""
    world = getj("https://api.smartcitizen.me/v0/devices/world_map", 90)
    recent = []
    for d in world:
        t = d.get("last_reading_at")
        loc = d.get("location") or {}
        if not t or loc.get("latitude") is None:
            continue
        try:
            age = (NOW - datetime.fromisoformat(t.replace("Z", "+00:00"))).total_seconds()
        except Exception:
            continue
        if age < 3 * 3600:
            recent.append(d)
    out = []
    import random
    random.shuffle(recent)
    for d in recent[:24]:
        try:
            full = getj(f"https://api.smartcitizen.me/v0/devices/{d['id']}", 20)
            sens = {}
            for s in (full.get("data") or {}).get("sensors") or []:
                n = (s.get("name") or "").lower()
                v = s.get("value")
                if v is None:
                    continue
                if "noise" in n or "dba" in n:
                    sens["noise"] = round(v, 1)
                elif "light" in n or "lux" in n:
                    sens["light"] = round(v, 1)
                elif "temperature" in n and "temp" not in sens:
                    sens["temp"] = round(v, 1)
                elif ("pm 2.5" in n or "pm2.5" in n) and "pm25" not in sens:
                    sens["pm25"] = round(v, 1)
            if not sens:
                continue
            loc = full.get("location") or d.get("location") or {}
            if loc.get("latitude") is None:
                continue
            out.append({"name": (full.get("name") or "")[:50], "city": loc.get("city") or "", "country": loc.get("country") or "",
                        "lat": round(loc["latitude"], 3), "lon": round(loc["longitude"], 3), **sens})
        except Exception:
            continue
    return out


def denmark():
    """the power system of Denmark, minute by minute (Energinet): wind at sea and on land, sun, the cables to the neighbours"""
    j = getj("https://api.energidataservice.dk/dataset/PowerSystemRightNow?limit=1", 30)
    r = j["records"][0]
    keys = ["Minutes1UTC", "CO2Emission", "ProductionGe100MW", "ProductionLt100MW", "SolarPower", "OffshoreWindPower", "OnshoreWindPower", "Exchange_Sum"]
    return {k: r.get(k) for k in keys}


# ---------------- cosmo.json: the neutron monitors, the gravitational waves, the rockets ----------------
NMDB = [("OULU", "Oulu, Finland"), ("SOPO", "the South Pole"), ("JUNG", "Jungfraujoch, Switzerland"), ("THUL", "Thule, Greenland"),
        ("MXCO", "Mexico City"), ("ROME", "Rome"), ("KERG", "Kerguelen"), ("NAIN", "Nain, Labrador"), ("TERA", "Terre Adélie, Antarctica"), ("APTY", "Apatity, Russia")]


def cosmic():
    out = {}
    for code, name in NMDB:
        try:
            u = ("https://www.nmdb.eu/nest/draw_graph.php?formchk=1&stations[]=" + code +
                 "&tabchoice=revori&dtype=corr_for_efficiency&tresolution=60&force=1&yunits=0&date_choice=last&last_days=1&output=ascii")
            txt = get(u, 30)
            v = [float(m.group(1)) for m in re.finditer(r"^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d;\s*([0-9.]+)\s*$", txt, re.M)]
            if len(v) >= 6:
                out[code] = {"name": name, "v": v}
        except Exception:
            continue
    return out


def gw():
    j = getj("https://gracedb.ligo.org/api/superevents/?format=json&count=8&query=Production", 40)
    out = []
    for s in j.get("superevents", []):
        if s.get("category") != "Production":
            continue
        out.append({"id": s.get("superevent_id"), "gw_id": s.get("gw_id"), "created": s.get("created"), "far": s.get("far")})
    return out[:5]


def launches():
    j = getj("https://ll.thespacedevs.com/2.2.0/launch/upcoming/?limit=6&mode=list&format=json", 40)
    out = []
    for l in j.get("results", []):
        where = l.get("location") or ((l.get("pad") or {}).get("location") or {}).get("name") or ""
        out.append({"name": l.get("name"), "net": l.get("net"), "where": where})
    return out


# ---------------- more sensors (21 December 2026) ----------------
def dart():
    """the DART stations of the tsunami network: the pressure of the whole ocean on the sea floor, 4-6 km down,
    as the height of the water column above the sensor, every 15 minutes (NOAA NDBC)"""
    root = ET.fromstring(get("https://www.ndbc.noaa.gov/activestations.xml", 40))
    st = [(s.get("id"), s.get("name", ""), num(s.get("lat")), num(s.get("lon"))) for s in root.iter("station") if (s.get("type") or "").lower() == "dart"]
    out = []
    for sid, name, la, lo in st[:40]:
        try:
            txt = get(f"https://www.ndbc.noaa.gov/data/realtime2/{sid}.dart", 20)
        except Exception:
            continue
        rows = []
        for line in txt.splitlines():
            if line.startswith("#"):
                continue
            q = line.split()
            if len(q) < 8:
                continue
            h = num(q[7])
            if h is None or h > 9000:
                continue
            try:
                t = datetime(int(q[0]), int(q[1]), int(q[2]), int(q[3]), int(q[4]), int(q[5]), tzinfo=timezone.utc)
            except Exception:
                continue
            rows.append((t, h, q[6]))
        rows = [r for r in rows if r[2] == "1"] or rows
        rows.sort()
        rows = [r for r in rows if r[0] > NOW - timedelta(days=2)]
        if len(rows) < 12:
            continue
        out.append({"id": sid, "name": re.sub(r"\s+", " ", name).strip()[:70], "lat": la, "lon": lo, "t": rows[-1][0].isoformat()[:16],
                    "h": [round(r[1], 3) for r in rows[-192:]]})
    return out


def antarctica():
    """the automatic weather stations on the ice of Antarctica (University of Wisconsin, AMRDC): their last observation"""
    page = get("https://amrdc.ssec.wisc.edu/real-time-data/surface/aws-text-listings", 40)
    ids = []
    for m in re.finditer(r"web_products/([0-9A-Za-z]+)\.txt[^>]*>([^<]*)<", page):
        if m.group(1) not in [i for i, _ in ids]:
            ids.append((m.group(1), m.group(2).strip()))
    out = []
    err = stale = empty = 0
    for sid, name in ids[:160]:
        time.sleep(0.2)
        try:
            txt = get(f"https://amrdc.ssec.wisc.edu/web_products/{sid}.txt", 15)
        except Exception:
            err += 1
            continue
        last = None
        for line in txt.splitlines():
            q = line.split()
            if len(q) >= 8 and re.match(r"^\d{7}$", q[1] or ""):
                tv, wv = num(q[3]), num(q[5])
                if (tv is not None and abs(tv) < 444) or (wv is not None and abs(wv) < 444):
                    last = q
        if not last:
            empty += 1
            continue
        try:
            yr, jd = int(last[1][:4]), int(last[1][4:])
            hh = last[2].zfill(6) if len(last[2]) > 4 else last[2].zfill(4) + "00"
            t = datetime(yr, 1, 1, int(hh[:2]), int(hh[2:4]), tzinfo=timezone.utc) + timedelta(days=jd - 1)
        except Exception:
            empty += 1
            continue
        if t < NOW - timedelta(days=3):
            stale += 1
            continue
        bad = lambda v: v is None or abs(v) >= 444
        vals = [num(x) for x in last[3:10]] + [None] * 7
        T, P, W, D, H, la, lo = vals[:7]
        if bad(T) and bad(W):
            empty += 1
            continue
        out.append({"id": sid, "name": name.strip(" !*")[:50] or sid, "t": t.isoformat()[:16], "temp": None if bad(T) else T, "pres": None if P is None or P <= 0 or P == 444 else P,
                    "wspd": None if bad(W) else W, "wdir": None if bad(D) else D, "rh": None if bad(H) else H,
                    "lat": la if la is not None and -91 < la < -40 else None, "lon": lo if lo is not None and -361 < lo < 361 else None})
    print(f"  antarctica: {len(ids)} stations listed, {err} not answering, {stale} silent for days, {empty} empty, {len(out)} live")
    return out


def iono():
    """the ionosondes of the world (GIRO, through prop.kc2g.com): the radio mirror of the upper air, its critical
    frequency foF2 and the highest frequency it reflects over 3000 km"""
    j = getj("https://prop.kc2g.com/api/stations.json", 40)
    if isinstance(j, dict):
        j = j.get("stations") or j.get("data") or list(j.values())
    out = []
    for r in j:
        st = r.get("station") or {}
        t = r.get("time") or ""
        try:
            tt = datetime.fromisoformat(t.replace("Z", "+00:00"))
            if tt.tzinfo is None:
                tt = tt.replace(tzinfo=timezone.utc)
            if tt < NOW - timedelta(hours=3):
                continue
        except Exception:
            continue
        fo = num(r.get("fof2"))
        if fo is None:
            continue
        lo = num(st.get("longitude"))
        if lo is not None and lo > 180:
            lo -= 360
        out.append({"name": st.get("name"), "code": st.get("code"), "lat": num(st.get("latitude")), "lon": lo,
                    "t": t[:16], "fof2": fo, "mufd": num(r.get("mufd")), "hmf2": num(r.get("hmf2")), "cs": r.get("cs")})
    if not out:
        print("  iono sample:", type(j).__name__, len(j), json.dumps(j[:2] if isinstance(j, list) else j)[:500])
    return out


def amazon():
    """the great rivers of Brazil measured now by the telemetric stations of ANA: level, rain, discharge"""
    stations = [("14990000", "Rio Negro at Manaus", -3.14, -60.03), ("17050001", "the Amazon at Óbidos", -1.92, -55.51),
                ("15400000", "the Madeira at Porto Velho", -8.74, -63.92), ("66825000", "the Paraguay at Ladário, Pantanal", -19.0, -57.6),
                ("12351000", "the Solimões at Itapéua", -4.06, -63.03), ("46902000", "the São Francisco at Morpará", -11.56, -43.28)]
    d0 = (NOW - timedelta(days=2)).strftime("%d/%m/%Y")
    d1 = NOW.strftime("%d/%m/%Y")
    out = []
    for code, name, la, lo in stations:
        try:
            x = get(f"https://telemetriaws1.ana.gov.br/ServiceANA.asmx/DadosHidrometeorologicos?codEstacao={code}&dataInicio={d0}&dataFim={d1}", 40)
        except Exception as ex:
            print("  amazon", code, ex)
            continue
        rows = []
        for m in re.finditer(r"<DadosHidrometereologicos[^>]*>(.*?)</DadosHidrometereologicos>", x, re.S):
            b = m.group(1)
            g = lambda tag: (re.search(f"<{tag}>([^<]*)</{tag}>", b) or [None, None])[1]
            rows.append({"t": (g("DataHora") or "").strip()[:16], "nivel": num(g("Nivel")), "chuva": num(g("Chuva")), "vazao": num(g("Vazao"))})
        rows = [r for r in rows if r["nivel"] is not None]
        if not rows:
            print("  amazon", code, "no rows:", x[:200].replace("\n", " "))
            continue
        rows.sort(key=lambda r: r["t"])
        out.append({"code": code, "name": name, "lat": la, "lon": lo, "t": rows[-1]["t"], "level": rows[-1]["nivel"], "rain": sum(r["chuva"] or 0 for r in rows[-96:]),
                    "flow": rows[-1]["vazao"], "series": [r["nivel"] for r in rows[-96:]]})
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    prev = {}
    try:
        prev = json.load(open(os.path.join(OUT, "sensors.json")))
    except Exception:
        pass
    s = {}
    for name, fn in [("ndbc", ndbc), ("argo", argo), ("ice", ice), ("tsunami", tsunami), ("meteors", meteors), ("co2", co2),
                     ("sunspots", sunspots), ("opensky", opensky), ("safecast", safecast), ("smart", smartcitizen), ("denmark", denmark),
                     ("dart", dart), ("antarctica", antarctica), ("iono", iono), ("amazon", amazon)]:
        step(name, fn, s)
    # what failed this time keeps its last value, if it is not too old (the slow daily sources)
    for k in ("argo", "ice", "meteors", "co2", "sunspots", "smart", "safecast"):
        if k not in s and k in prev:
            s[k] = prev[k]
    # the stations on the ice answer slowly: those read in the last day stay, if this time they did not answer
    if prev.get("antarctica"):
        have = {a["id"] for a in s.get("antarctica", [])}
        keep = [a for a in prev["antarctica"] if a["id"] not in have and a.get("t", "") > (NOW - timedelta(days=1)).isoformat()[:16]]
        if keep:
            s["antarctica"] = s.get("antarctica", []) + keep
    for k in ("dart", "antarctica", "iono", "amazon"):
        if k in s:
            print(f"  {k}: {len(s[k])} items, first {json.dumps(s[k][0], ensure_ascii=False)[:160]}")
    s["at"] = NOW.isoformat()[:19] + "Z"
    json.dump(s, open(os.path.join(OUT, "sensors.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    c = {}
    try:
        pc = json.load(open(os.path.join(OUT, "cosmo.json")))
    except Exception:
        pc = {}
    for name, fn in [("cosmic", cosmic), ("gw", gw), ("launches", launches)]:
        step(name, fn, c)
        if name not in c and name in pc:
            c[name] = pc[name]
    c["at"] = s["at"]
    json.dump(c, open(os.path.join(OUT, "cosmo.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    print("sensors.json", os.path.getsize(os.path.join(OUT, "sensors.json")), "bytes; cosmo.json", os.path.getsize(os.path.join(OUT, "cosmo.json")), "bytes")


if __name__ == "__main__":
    main()
