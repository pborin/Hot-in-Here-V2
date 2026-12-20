# Hot in Here

Pedro da Rocha Borin · U.S. temperature comparisons

**Quick start** — Open **index.html** in a browser, click a state, enter two years and choose **Compare temperatures**. The map, graphs and report work without installing anything. Use **Global report** to jump to worldwide changes. Print or save PDF from there.

## Reading your comparison

The red and blue panels use different temperature scales and the same years. Thin lines show annual values. Bold lines use five years centered on each point, including years outside the zoomed view. The first and last two years of the full series have no centered average. Compare the numeric changes in °F across panels. These are extremes of monthly averages, not individual daily records.

**Selected years only** zooms in. **Combined** restores the original fitted curves. In Python, change `zoom_to_years` or `separate_charts` at the top of the program. Re-run the notebook after changing settings.

## Worldwide report

The two years drive the global report. Changing the state alone keeps the worldwide figures the same. It compares single years and ten-year averages ending in each selected year. The report flags overlapping periods, shows temperature and sea-level changes and checks the intervening years for global records. It does not attribute a local change to a particular cause. See **SOURCES.md** for definitions.

The optional online search sends only climate search terms and years as query content to Crossref, with no login or API key. It screens publication titles for each year and links to matching papers. Publication years can be later than the dates discussed. Matches are not guaranteed, especially for early years. Some publishers restrict access. A manual Google link is available for each year. Clear the search checkbox or use `search_online = False` to stay offline. The app can use saved citations for some years.

## Run in Jupyter

Open **Hot_in_Here_Climate.ipynb** in a local Jupyter Notebook or JupyterLab through Anaconda. Use **Restart Kernel and Run All Cells**, then scroll to the last cell. It calls `main()`. The notebook can be shared on its own.

1. Click a state or its abbreviation. If the selector is blank, use the link above it to open the same selector in a browser. Return to the last notebook cell after choosing a state.
2. Check the state name printed by Python. Type the earlier year and press Enter. Type the later year and press Enter. Try South Dakota with 2001 and 2023.
3. An invalid year produces a warning. Correct that answer. Type **BACK** in the second prompt to change the first year.
4. Read the table, full temperature history and four comparison maps. Press **S** for the same state, **Y** to pick another, or **N** to finish. Type **Q** at a year prompt to quit.

The map uses a temporary page on 127.0.0.1, available only on the computer running Python. It sends the state code to Python, then closes after one choice. The printed state confirms the selection. If the map times out after three minutes, type the state instead. For a remote kernel, set `use_map = False` in the first cell and run all cells to use keyboard input. When a prompt is open, the running indicator is normal.

## Open in a browser

Download **index.html** and open the file in a browser. It works offline and has its own copy of the map and data. Enter both years and click **Compare temperatures**. This version runs independently from Jupyter. The HTML file includes the JavaScript source.

## Run as a Python script

Extract this entire ZIP and keep **Final_Project.py** beside the **data** folder. In a terminal in the extracted folder, use Python 3.10 or later.

```bash
python -m pip install -r requirements.txt
python Final_Project.py
```

Select the state in the browser. Enter the years in the terminal. Close both result windows to generate the global report and continue. Open the HTML report at the printed path. With a noninteractive plotting backend, open the saved PNGs. Both Python versions save the figures in **Hot_in_Here/plots** under the current user's home folder. With saving enabled, both Python versions save the global report in **Hot_in_Here/reports**. The notebook can also save copies of the inputs under **Hot_in_Here/data**. No personal Downloads path or additional shapefile is needed.

## How it works

- The selector sends each state’s postal code to Python. The state table converts the code into a name.
- `ask_for_years()` uses `input()` and loops. The second answer must be later than the first. Available years are 1895–2023 for the contiguous states, 1925–2023 for Alaska and 1991–2023 for Hawaii. The partial 2024 records are excluded.
- `create_comparison()` calls `plt_state()` and `temp_plot()`. The history includes the full available record and highlights the chosen interval. Each annual high is the largest monthly average high, and each annual low is the smallest monthly average low. In the optional combined view, the dashed line is the midpoint of two fitted curves.
- Maps use the same scale in °F. The columns compare years, and the rows compare lows and highs. Alaska and Hawaii are resized insets. Gray means the record is unavailable.
- After a completed comparison the notebook keeps `chosen_state`, `old_year`, `new_year`, `result`, `state_plot`, `maps` and `world_report` for further work.

The temperature data come from [the class project](https://github.com/pborin/USA_Temperature). The map boundaries come from [Natural Earth](https://www.naturalearthdata.com/downloads/110m-cultural-vectors/110m-admin-1-states-provinces/).
