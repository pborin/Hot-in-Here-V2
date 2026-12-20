import csv, json,re
from pathlib import Path
HERE = Path(__file__).resolve().parent
def data(name):
    return [r for r in csv.reader((HERE/name).read_text(encoding="utf-8").splitlines()) if r and r[0].isdigit() and int(r[0])<=2023]
def series(name,i=1):
    return {int(r[0]):float(r[i]) for r in data(name) if int(r[0])>=1880 and r[i]}
signals = {
 'air': ['Global surface temperature','°C','Relative to 1951–1980','NASA GISTEMP v4','https://data.giss.nasa.gov/gistemp/',series('global_surface.csv',13)],
 'water':['Ocean surface temperature','°C','Relative to 1961–1990','Met Office HadSST4','https://www.metoffice.gov.uk/hadobs/hadsst4/data/download.html',series('ocean.csv')],
 'level':['Global mean sea level','cm','Relative to 1880','EPA · CSIRO / NOAA','https://www.epa.gov/system/files/other-files/2024-06/sea-level_fig-1.csv',{int(r[0]):float(r[4] or r[1])*2.54 for r in data('sea_level.csv')}],
 'co2':['Atmospheric CO₂','ppm','Global marine surface mean','NOAA GML','https://gml.noaa.gov/ccgg/trends/gl_data.html',series('co2.csv')],
 'ch4':['Atmospheric methane','ppb','Global marine surface mean','NOAA GML','https://gml.noaa.gov/ccgg/trends_ch4/',series('methane.csv')],
 'north':['Arctic sea ice','million km²','September mean extent','NSIDC Sea Ice Index','https://noaadata.apps.nsidc.org/NOAA/G02135/north/monthly/data/N_09_extent_v4.0.csv',series('arctic.csv',4)],
 'south':['Antarctic sea ice','million km²','February mean extent','NSIDC Sea Ice Index','https://noaadata.apps.nsidc.org/NOAA/G02135/south/monthly/data/S_02_extent_v4.0.csv',series('antarctic.csv',4)]
}
for k,(name,unit,base,src,url,d) in signals.items():
    print(k,len(d),min(d),d[2001],d[2023],d[2023]-d[2001])
    assert set(d)==set(range(min(d),2024)) and min(d.values())>-5
cache=json.loads((HERE/"references.json").read_text(encoding="utf-8"))
db=dict(signals=signals,cache={y:r for y,r in cache.items() if r})
from phases import year_notes
obs=[(int(row[1]),i%12+1,float(row[3])) for i,row in enumerate([l.split() for l in (HERE/"oni.txt").read_text().splitlines()[1:] if l.strip()]) if int(row[1])<=2024]
db["notes"]=year_notes(signals,obs)
out = HERE.parent / "data"
out.mkdir(exist_ok=True)
(out/"oni.json").write_text(json.dumps(obs), encoding="utf-8")
(out/"world.json").write_text(json.dumps(db,ensure_ascii=False,indent=1), encoding="utf-8")
print("Wrote", out / "world.json")
