"""Download NASA FIRMS VIIRS active fires (last 24h, two satellites) into a compact fires.json."""
import csv, io, json, urllib.request, datetime

FEEDS = {
    "N20": "https://firms.modaps.eosdis.nasa.gov/data/active_fire/noaa-20-viirs-c2/csv/J1_VIIRS_C2_Global_24h.csv",
    "SNPP": "https://firms.modaps.eosdis.nasa.gov/data/active_fire/suomi-npp-viirs-c2/csv/SUOMI_VIIRS_C2_Global_24h.csv",
}
fires = []
for sat, url in FEEDS.items():
    raw = urllib.request.urlopen(url, timeout=120).read().decode()
    for r in csv.DictReader(io.StringIO(raw)):
        if r["confidence"] == "l":  # skip low confidence
            continue
        t = r["acq_date"].replace("-", "")[2:] + r["acq_time"].zfill(4)  # YYMMDDHHMM UTC
        fires.append([round(float(r["latitude"]), 3), round(float(r["longitude"]), 3),
                      round(float(r["frp"] or 0), 1), int(t), 1 if r["daynight"] == "N" else 0])
fires.sort(key=lambda f: f[2])  # draw biggest last
out = {"updated": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"),
       "fields": ["lat", "lon", "frp_mw", "yymmddhhmm_utc", "night"], "fires": fires}
json.dump(out, open("fires.json", "w"), separators=(",", ":"))
print(len(fires), "fires")
