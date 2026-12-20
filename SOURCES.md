# Sources and calculations

The [original CS project](https://github.com/pborin/USA_Temperature) supplied Max_Min.csv, my 2024 class dataset. I could not verify the original download URL or reuse terms for that file. The selector and the four comparison maps use [Natural Earth boundaries](https://www.naturalearthdata.com/downloads/110m-cultural-vectors/110m-admin-1-states-provinces/). [Natural Earth publishes these boundaries in the public domain](https://www.naturalearthdata.com/about/terms-of-use/). The state comparison stops at the last complete year in this file, 2023.

## Global datasets

- [NASA GISS GISTEMP v4](https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.csv) provides annual January–December land and ocean temperature anomalies relative to 1951–1980. A positive number means warmer than that average. The ten-year line uses the current and nine preceding years.
- [Met Office Hadley Centre HadSST.4.2.0.0](https://www.metoffice.gov.uk/hadobs/hadsst4/data/data/HadSST.4.2.0.0_annual_GLOBE.csv) supplies annual global ocean surface temperature anomalies relative to 1961–1990. © Crown copyright. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Compare changes within each series because the baselines differ.
- [EPA sea level, Figure 1, June 2024](https://www.epa.gov/system/files/other-files/2024-06/sea-level_fig-1.csv) gives adjusted global mean sea level relative to 1880. We use CSIRO through 1992 and NOAA satellite data from 1993 onward, converting inches to cm by multiplying by 2.54. Early estimates have greater uncertainty.
- NOAA Global Monitoring Laboratory and its cooperative sampling partners supply [CO₂](https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_annmean_gl.csv) in parts per million and [methane](https://gml.noaa.gov/webdata/ccgg/trends/ch4/ch4_annmean_gl.csv) in parts per billion. Both are global annual marine surface means.
- NSIDC Sea Ice Index v4 supplies monthly average sea ice extent in millions of square kilometers for [September in the Arctic](https://noaadata.apps.nsidc.org/NOAA/G02135/north/monthly/data/N_09_extent_v4.0.csv) and [February in the Antarctic](https://noaadata.apps.nsidc.org/NOAA/G02135/south/monthly/data/S_02_extent_v4.0.csv). The selected month stays the same each year for each pole. Extent differs from ice area or volume.
- [NOAA Climate Prediction Center historical ONI](https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt) supplies the tropical Pacific context since 1950. The code rounds anomalies to tenths and looks for at least five consecutive overlapping three-month seasons at or above +0.5°C or at or below −0.5°C. Listed months are centers of seasons. An extra year helps classify late 2023. This is a historical approximation using the supplied series.

## What counts as a record

For the selected years the program checks the global temperature against earlier annual values from 1880 onward. It also checks annual sea surface warmth and seasonal sea ice lows. The intervening records section excludes both endpoints. For each of these four series, it finds the year that exceeded its previous historical high (temperature) or fell below its previous historical low (ice) by the greatest amount. It requires five prior years, keeps the earliest tie and omits changes under 0.005 in the displayed units. No qualifying records means that section is omitted. A series that starts later has no observations for earlier dates.

These are comparisons of point estimates in this snapshot. Records can change as data are revised. The report does not test statistical significance. The two-year state differences do not establish trends or explain specific weather events.

## Reproducing the data

Run `python climate_data/rebuild.py` in the extracted folder to recreate the two global JSON files for Final_Project.py from the included source tables, saved references and phase calculations. This step is optional. The notebook and HTML carry separate embedded copies so they can be shared individually. Rebuilding the JSON changes only the script inputs.

Article titles and DOI links come from [Crossref](https://api.crossref.org/works). The search retrieves up to 24 candidates per year and displays up to three screened matches. Saved titles are a fallback. They are independent of the measurements and record calculations.
