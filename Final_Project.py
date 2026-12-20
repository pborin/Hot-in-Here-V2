"""Hot in Here • Pedro da Rocha Borin
Click the state map, enter two years and compare temperatures.
Run this file in a terminal with python Final_Project.py.
"""
from pathlib import Path
import base64
import io
import json

# All inputs travel with the script. The working directory can be anywhere.
DATA_DIR = Path(__file__).resolve().parent / "data"
PLOT_DIR = Path.home() / "Hot_in_Here" / "plots"
separate_charts = True
zoom_to_years = False   # True restricts separate charts to the selected interval.
search_online = True    # Use Crossref for worldwide climate research.
use_map = True
show_numbers = True
save_plots = True

world = json.loads((DATA_DIR / "world.json").read_text(encoding="utf-8"))
csv_bytes = (DATA_DIR / "Max_Min.csv").read_bytes()
map_bytes = (DATA_DIR / "states_50.geojson").read_bytes()
photo_bytes = (DATA_DIR / "selector.svg").read_bytes()


import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
import numpy as np
import pandas as pd

from matplotlib import patheffects
from matplotlib.colors import to_rgb
from shapely.geometry import Point

# The original table uses climate codes, not standard postal/FIPS numbers.
NAMES = [
    "Alabama",
    "Arizona",
    "Arkansas",
    "California",
    "Colorado",
    "Connecticut",
    "Delaware",
    "Florida",
    "Georgia",
    "Idaho",
    "Illinois",
    "Indiana",
    "Iowa",
    "Kansas",
    "Kentucky",
    "Louisiana",
    "Maine",
    "Maryland",
    "Massachusetts",
    "Michigan",
    "Minnesota",
    "Mississippi",
    "Missouri",
    "Montana",
    "Nebraska",
    "Nevada",
    "New Hampshire",
    "New Jersey",
    "New Mexico",
    "New York",
    "North Carolina",
    "North Dakota",
    "Ohio",
    "Oklahoma",
    "Oregon",
    "Pennsylvania",
    "Rhode Island",
    "South Carolina",
    "South Dakota",
    "Tennessee",
    "Texas",
    "Utah",
    "Vermont",
    "Virginia",
    "Washington",
    "West Virginia",
    "Wisconsin",
    "Wyoming",
    "Hawaii",   # 049
    "Alaska",   # 050
]
STATE_CODE = {f"{i:03d}": name for i, name in enumerate(NAMES, 1)}
VALUE = "temperature_average"  # Keep this name for compatibility with Final_Project.py.
INK, GRAY = "#172b3c", "#506475"
BLUE, RED, PURPLE = "#1761a3", "#ba3927", "#805498"
# One fixed Fahrenheit scale across all four panels and every choice of years.
STOPS = [
    (-25, "#102d64"),
    (-10, "#174684"),
    (5, "#226aad"),
    (20, "#57a0ca"),
    (35, "#acd9e4"),
    (50, "#f5efd9"),
    (65, "#fed398"),
    (75, "#f9a25c"),
    (85, "#ed6138"),
    (95, "#bc2828"),
    (105, "#720d2b"),
]
SCALE = Normalize(STOPS[0][0], STOPS[-1][0])
COLORS = LinearSegmentedColormap.from_list(
    "temperature", [(SCALE(t), color) for t, color in STOPS], N=1024
)


def load_temperatures(path=None):
    """Reproduce the class calculation for the 50 states."""
    # Each call gets a fresh in-memory stream. You can still pass another CSV path.
    source = io.BytesIO(csv_bytes) if path is None else path
    raw = pd.read_csv(source, sep=r"\s+", header=None, dtype={0: str}, na_values=[-99.90])
    if raw.shape[1] != 13 or not raw[0].str.fullmatch(r"\d{10}").all():
        raise ValueError("Expected a ten-digit ID followed by 12 monthly values.")
    # A partial year could miss its warmest or coldest month.
    raw = raw.dropna()
    code = raw[0]
    months = raw.iloc[:, 1:]
    kind = code.str[3:6].map({"027": "Max", "028": "Min"})
    data = pd.DataFrame(
        {
            "State": code.str[:3].map(STATE_CODE),
            "Year": code.str[6:].astype(int),
            "Element Code": kind,
            VALUE: np.where(kind == "Max", months.max(axis=1), months.min(axis=1)),
        }
    )
    return data.dropna().reset_index(drop=True)

df = load_temperatures()
print(f"{df.State.nunique()} states, {df.Year.nunique()} distinct years, {len(df):,} values")


from shapely import affinity


def boundaries():
    """Use Albers for the main map, with separate Alaska and Hawaii insets."""
    features = json.loads(map_bytes)["features"]
    source = gpd.GeoDataFrame.from_features(features, crs="EPSG:4326").set_index("name")
    main = source.drop(index=["Alaska", "Hawaii"]).to_crs(5070)
    x0, _, x1, y1 = main.total_bounds
    unit = (x1 - x0) / 800
    # Treat these as display coordinates. Inset locations and scales are schematic.
    main = gpd.GeoDataFrame({"postal": main["postal"]}, geometry=main.geometry.to_list())
    for name, projection, x, y, width in [
        ("Alaska", 3338, 6, 360, 130),
        ("Hawaii", "+proj=laea +lat_0=21 +lon_0=-157 +datum=WGS84", 157, 392, 94),
    ]:
        shape = source.loc[[name]].to_crs(projection).geometry.iloc[0]
        left, _, right, top = shape.bounds
        scale = width * unit / (right - left)
        small = affinity.scale(shape, xfact=scale, yfact=scale, origin=(left, top))
        main.loc[name, "postal"] = source.loc[name, "postal"]
        main.loc[name, "geometry"] = affinity.translate(
            small, xoff=x0 + x * unit - left, yoff=y1 - y * unit - top
        )
    return main


states = boundaries()
assert set(states.index) == set(df["State"])

# A year is eligible when both the high and the low exist for the state.
years_by_state = {}
for state_name, rows in df.groupby("State"):
    paired = rows.pivot(index="Year", columns="Element Code", values=VALUE)
    years_by_state[state_name] = sorted(paired[["Min", "Max"]].dropna().index)


def compare(df, old, new):
    """Align the four columns by state name. Mark unavailable years explicitly."""
    if old >= new:
        raise ValueError("Choose an earlier year followed by a later year.")
    mapped = states.copy()
    subset = df[df["Year"].isin([old, new])]
    table = subset.pivot(index="State", columns=["Element Code", "Year"], values=VALUE)
    for kind in ("Min", "Max"):
        for year in (old, new):
            key = kind, year
            if key not in table:
                raise ValueError(f"Missing {kind} data for {year}.")
            mapped[f"{kind}_{year}"] = table[key]
            missing = mapped.index[mapped[f"{kind}_{year}"].isna()]
            for name in missing:
                if year >= years_by_state[name][0]:
                    raise ValueError(f"Missing {kind} data for {name} in {year}.")
    return mapped


# Values below refer to the bundled Albers projection with the contiguous 48.
ANCHORS = {
    "AL": (559, 354),
    "AZ": (161, 314),
    "AR": (463, 320),
    "CA": (54, 243),
    "CO": (266, 235),
    "CT": (737, 150),
    "DE": (714, 214),
    "FL": (653, 437),
    "GA": (613, 357),
    "ID": (148, 127),
    "IL": (505, 214),
    "IN": (552, 222),
    "IA": (446, 181),
    "KS": (371, 250),
    "KY": (578, 261),
    "LA": (464, 378),
    "ME": (770, 70),
    "MD": (690, 207),
    "MA": (749, 132),
    "MI": (566, 140),
    "MN": (432, 96),
    "MS": (509, 348),
    "MO": (461, 251),
    "MT": (225, 70),
    "NE": (354, 192),
    "NV": (103, 193),
    "NH": (746, 115),
    "NJ": (717, 176),
    "NM": (250, 320),
    "NY": (696, 129),
    "NC": (676, 287),
    "ND": (350, 76),
    "OH": (601, 201),
    "OK": (395, 309),
    "OR": (76, 105),
    "PA": (671, 179),
    "RI": (756, 145),
    "SC": (649, 324),
    "SD": (350, 134),
    "TN": (557, 295),
    "TX": (366, 395),
    "UT": (178, 219),
    "VT": (726, 96),
    "VA": (675, 245),
    "WA": (95, 38),
    "WV": (634, 231),
    "WI": (497, 136),
    "WY": (246, 151),
}
# Letter codes and leaders put the small Northeastern states outside the coast.
OUTSIDE = {
    code: (809, 97 + 27 * i) for i, code in enumerate(["NH", "MA", "RI", "CT", "NJ", "DE", "MD"])
}
OUTSIDE["VT"] = (625, 48)
WIDTH = 904


def text_color(fill):
    rgb = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in to_rgb(fill)]
    lightness = sum(v * w for v, w in zip(rgb, (0.2126, 0.7152, 0.0722)))
    return "#ffffff" if lightness < 0.18 else "#08141e"


def draw_values(ax, states, column, colors, scale):
    xmin, ymin, xmax, ymax = states.total_bounds
    unit = (xmax - xmin) / 800
    ax.set_xlim(xmin - 4 * unit, xmin + WIDTH * unit)
    ax.set_ylim(ymin - 4 * unit, ymax + 4 * unit)
    for _, state in states.iterrows():
        code = state["postal"]
        value = state[column]
        if code in ("AK", "HI"):
            x = 71 if code == "AK" else 204
            number = "No data" if pd.isna(value) else f"{value:.1f}".replace("-", "−")
            ax.text(xmin + x * unit, ymax - 480 * unit, f"{code}  {number}",
                    ha="center", va="center", weight="bold", fontsize=7.0, color=INK)
            continue
        x, y = ANCHORS[code]
        label = f"{value:.1f}".replace("-", "−")
        color = text_color(colors(scale(value)))
        if code in OUTSIDE:
            tx, ty = OUTSIDE[code]
            end = tx - 6 if tx > x else tx + 73
            (line,) = ax.plot(
                [xmin + x * unit, xmin + end * unit],
                [ymax - y * unit, ymax - ty * unit],
                color="#475767",
                lw=0.5,
            )
            line.set_path_effects([patheffects.withStroke(linewidth=1.4, foreground="white")])
            ax.text(
                xmin + tx * unit,
                ymax - ty * unit,
                f"{code}  {label}",
                va="center",
                ha="left",
                fontsize=7.3,
                color="#172b3c",
            )
        else:
            ax.text(
                xmin + x * unit,
                ymax - y * unit,
                label,
                va="center",
                ha="center",
                fontsize=7.0,
                color=color,
                weight="bold",
                path_effects=[
                    patheffects.withStroke(linewidth=1.25, foreground=colors(scale(value)))
                ],
            )


def temp_plot(old, new, df=None, *, show=True, labels=True):
    """Draw the four maps. Pass df to reuse the original cleaned data."""
    if df is None:
        df = load_temperatures()
    states = compare(df, old, new)
    fig, axes = plt.subplots(2, 2, figsize=(13.6, 9.6))
    fig.subplots_adjust(
        left=0.035, right=0.965, top=0.865, bottom=0.112, wspace=0.06, hspace=0.18
    )
    fig.text(
        0.5,
        0.955,
        f"U.S. temperature extremes in {old} and {new}",
        fontsize=21,
        color=INK,
        ha="center",
        weight="bold",
    )
    fig.text(
        0.5,
        0.918,
        "Each state shows the lowest or highest of its 12 monthly averages.  Gray indicates no data.",
        ha="center",
        fontsize=12,
        color=GRAY,
    )
    for row, (kind, label) in enumerate(
        [("Min", "Lowest monthly low"), ("Max", "Highest monthly high")]
    ):
        for col, year in enumerate((old, new)):
            ax = axes[row, col]
            states.plot(
                column=f"{kind}_{year}",
                ax=ax,
                cmap=COLORS,
                norm=SCALE,
                missing_kwds={"color": "#d8dee3", "edgecolor": "white"},
                edgecolor="white",
                linewidth=0.75,
            )
            ax.set_title(f"{year}   ·   {label}", color=INK, weight="bold", fontsize=14)
            if labels:
                draw_values(ax, states, f"{kind}_{year}", COLORS, SCALE)
            else:
                ax.margins(0.01)
            ax.set_axis_off()
    bar = fig.colorbar(
        plt.cm.ScalarMappable(norm=SCALE, cmap=COLORS),
        cax=fig.add_axes([0.19, 0.067, 0.62, 0.017]),
        orientation="horizontal",
        ticks=[-25, 0, 25, 50, 75, 105],
    )
    bar.outline.set_visible(False)
    bar.ax.tick_params(length=0, pad=6, colors=INK, labelsize=10)
    bar.set_label("Temperature (°F)", color=INK, size=11, labelpad=5)
    if show:
        plt.show()
    return fig


def history(df, state, degree=5):
    """Compute the two series and fit on a scaled year axis for numerical stability."""
    rows = df[df["State"] == state]
    points = rows.pivot(index="Year", columns="Element Code", values=VALUE).sort_index()
    if len(points) <= degree or not {"Min", "Max"} <= set(points) or points.isna().any().any():
        raise ValueError(
            f"Need paired highs and lows for at least {degree + 1} years in {state}."
        )
    for kind in ("Min", "Max"):
        model = np.polynomial.Polynomial.fit(points.index, points[kind], degree)
        points[kind + " fit"] = model(points.index.to_numpy())
    points["Midpoint"] = (points["Min fit"] + points["Max fit"]) / 2
    return points


def plt_state(choose_data, state, degree=5, *, years=(), show=True, figure=None):
    """Plot annual highs and lows with independent scales and aligned years."""
    if not separate_charts:
        return combined_history(choose_data, state, degree, years=years, show=show, figure=figure)
    p = history(choose_data, state, degree)
    fig = figure if figure is not None else plt.figure(figsize=(12, 8.6))
    fig.clear()
    axs = fig.subplots(2, 1, sharex=True)
    fig.subplots_adjust(left=.09, right=.96, top=.83, bottom=.09, hspace=.35)
    fig.text(.09,.943, f"{state}   ·   {p.index.min()}–{p.index.max()}", fontsize=20,
             weight="bold", color=INK)
    fig.text(.09,.90, "Thin lines show annual values. Bold lines show centered five-year averages. "
             "Each panel has its own scale.", color=GRAY, fontsize=11)
    for ax, (key, label, color) in zip(axs, [
        ("Max","Highest monthly high",RED), ("Min","Lowest monthly low",BLUE)
    ]):
        series = p[key]
        average = series.rolling(5, center=True, min_periods=5).mean()
        if zoom_to_years and len(years) == 2:
            series = series.loc[years[0]:years[1]]
            average = average.reindex(series.index)
        ax.plot(series.index, series, ".-", ms=5, lw=1.15, alpha=.48, color=color)
        ax.plot(average.index, average, lw=2.6, color=color)
        ax.set_title(label, loc="left", color=color, fontsize=14, weight="bold", pad=11)
        if len(years)==2:
            a,b=years
            va,vb=series.at[a],series.at[b]
            ax.set_title(f"{a}   {va:.1f}°F     →     {b}   {vb:.1f}°F        Change   {vb-va:+.1f}°F",
                         loc="right",color=INK,fontsize=11,pad=11)
            ax.axvspan(a,b,color=color,alpha=.06)
            for t in years:
                ax.axvline(t,color=color,alpha=.6,ls="--",lw=1)
                ax.scatter(t,series.at[t],color=color,edgecolor="white",s=90,zorder=4)
        ax.set_axisbelow(True)
        ax.set_ylabel("Temperature (°F)",color=GRAY)
        ax.spines[:].set_visible(False)
        ax.grid(axis="y",color="#dfe6ea")
        ax.margins(x=.023,y=.13)
        ax.tick_params(length=0, colors=GRAY, pad=6)
    start, end = int(series.index.min()), int(series.index.max())
    axs[-1].set_xticks(np.unique(np.round(np.linspace(start,end,min(8,end-start+1))).astype(int)))
    if show:
        plt.show()
    return fig


def combined_history(choose_data, state, degree=5, *, years=(), show=True, figure=None):
    """Plot both annual series and the midpoint of the fitted curves."""
    p = history(choose_data, state, degree)
    fig = figure if figure is not None else plt.figure(figsize=(11, 5.6))
    fig.clear()
    ax = fig.subplots()
    fig.subplots_adjust(left=0.09, right=0.965, bottom=0.20, top=0.83)
    ax.set_title(
        f"{state}   ·   {p.index.min()}–{p.index.max()}",
        loc="left",
        pad=20,
        color=INK,
        fontsize=18,
        weight="bold",
    )
    if len(years) == 2:
        ax.axvspan(years[0], years[1], color="#537da7", alpha=0.10, zorder=-1)
        ax.set_title(f"Comparison   {years[0]}–{years[1]}", loc="right", fontsize=11, color=GRAY, pad=20)
    for kind, label, color in [
        ("Max", "Highest monthly high", RED),
        ("Min", "Lowest monthly low", BLUE),
    ]:
        ax.scatter(p.index, p[kind], color=color, s=22, alpha=0.4, linewidths=0)
        ax.plot(p.index, p[kind + " fit"], label=label, color=color, lw=2.1)
        for year in years:
            if year in p.index:
                ax.scatter(
                    year, p.loc[year, kind], s=66, color=color, edgecolors="white", zorder=4
                )
    for year in years:
        if year in p.index:
            ax.axvline(year, color=GRAY, lw=0.9, alpha=0.7, zorder=0)
            ax.text(
                year,
                1.012,
                str(year),
                transform=ax.get_xaxis_transform(),
                ha="center",
                fontsize=9,
                color=GRAY,
                visible=all(abs(year - y) > 6 for y in years if year != y),
            )
    ax.plot(p.index, p["Midpoint"], "--", color=PURPLE, lw=1.6, label="Midpoint of fits")
    ax.set_ylabel("Temperature (°F)", color=INK)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#e0e6eb")
    ax.tick_params(length=0, pad=8, colors=GRAY)
    ax.spines[:].set_visible(False)
    ax.margins(x=0.025, y=0.10)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3, frameon=False)
    if show:
        plt.show()
    return fig


def validate_year(value, state, earlier=None):
    """Check one answer at a time, before asking for the next one."""
    years = years_by_state[state]
    possible = years[:-1] if earlier is None else [y for y in years if y > earlier]
    label = "earlier" if earlier is None else "later"
    example = 1960 if earlier is None else 2021
    if example not in possible:
        example = possible[0] if earlier is None else possible[-1]
    text = str(value).strip()
    if not (len(text) == 4 and text.isascii() and text.isdigit()):
        raise ValueError(f"Enter a four-digit {label} year, such as {example}.")
    year = int(text)
    if earlier is not None and year <= earlier:
        raise ValueError(f"The later year must come after {earlier}. For example, enter {example}.")
    if year not in possible:
        if len(possible) == 1:
            raise ValueError(f"Only {possible[0]} is available after {earlier} for {state}.")
        raise ValueError(
            f"For {state}, enter an {label} year from {possible[0]} to {possible[-1]}."
            if earlier is None else
            f"For {state}, enter a later year from {possible[0]} to {possible[-1]}."
        )
    return year


def check_years(earlier, later, state):
    first = validate_year(earlier, state)
    return first, validate_year(later, state, first)


def save_figure(figure, stem):
    """Choose a new name on a repeat run. Never overwrite a previous result."""
    PLOT_DIR.mkdir(exist_ok=True, parents=True)
    path = PLOT_DIR / f"{stem}.png"
    n = 1
    while path.exists():
        n += 1
        path = PLOT_DIR / f"{stem}_{n}.png"
    with path.open("xb") as out:
        figure.savefig(out, format="png", dpi=160, facecolor="white")
    return path


def create_comparison(state, earlier, later):
    """Compute the table, history plot and four maps for a single selection."""
    if state not in states.index:
        raise ValueError("Choose a state on the map first.")
    first, last = check_years(earlier, later, state)

    values = history(df, state).loc[[first, last], ["Min", "Max"]].T.copy()
    values.index = ["Low", "High"]
    values["Change"] = values[last] - values[first]

    # Keep both figures open until the user closes their windows.
    with plt.ioff():
        chart = plt_state(df, state, years=(first, last), show=False)
        atlas = temp_plot(first, last, df, show=False, labels=show_numbers)

    # Emphasize the state on each of the four maps.
    for ax in atlas.axes[:4]:
        states.loc[[state]].boundary.plot(ax=ax, color=INK, linewidth=1.35, zorder=2)
        ax.set_autoscale_on(False)

    note = "Saving is off."
    if save_plots:
        try:
            name = state.replace(" ", "_")
            one = save_figure(chart, f"{name}_{first}_{last}")
            two = save_figure(atlas, f"maps_{name}_{first}_{last}")
            note = f"Saved {one.name} and {two.name} in {PLOT_DIR}"
        except OSError as error:
            note = f"Saving failed because {error}."

    return values.round(1), chart, atlas, note


state_by_code = dict(zip(states["postal"], states.index))

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from queue import Queue, Empty
from threading import Thread
from secrets import token_urlsafe


def selector_page():
    """Embed the map so each region and label returns its two-letter code."""
    image = photo_bytes.decode("utf-8")
    return """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hot in Here · Choose a state</title>
<style>
body{font:16px/1.4 system-ui;margin:0 auto;max-width:900px;color:#14344a;background:white}
#photo{display:block;cursor:crosshair;width:100%;height:auto;border-radius:7px}
p{margin:5px 0 8px}button{color:#154f80;background:white;border:1px solid #8ea7bd;
padding:6px 12px;border-radius:5px;font:inherit;cursor:pointer;margin-top:8px}
</style>
<p id="message" role="status">Click a state or its abbreviation.</p>
""" + image + """
<button id="keyboard">Type the state instead</button>
<script>
const photo = document.getElementById('photo');
const button = document.getElementById('keyboard');
const message = document.getElementById('message');
let waiting = false;
async function send(answer) {
  if (waiting) return;
  waiting = true;
  try {
    const response = await fetch(location.pathname, {
      method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(answer)
    });
    if (!response.ok) throw Error('Request failed');
    const result = await response.json();
    message.textContent = result.message;
    if (result.done) {
      photo.hidden = true;
      photo.style.display = 'none';
      button.hidden = true;
    }
  } catch {
    message.textContent = 'This map has closed. Return to Python and run the comparison again.';
  } finally { waiting = false; }
}
photo.onclick = event => {
  const item = event.target.closest("[data-code]");
  if (item) send({code:item.dataset.code});
  else message.textContent = "Click inside a state or on its abbreviation.";
};
button.onclick = () => send({keyboard:true});
</script></html>"""


def click_in_window():
    """Wait for one click from a local browser and return its state to Python."""
    picked = Queue()
    route = "/" + token_urlsafe(24)
    page = selector_page().encode("utf-8")

    class MapHandler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, body, content_type):
            self.send_response(200)
            self.send_header("Content-Type", content_type + "; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path != route or self.headers.get("Host") != host:
                return self.send_error(404)
            self.reply(page, "text/html")

        def do_POST(self):
            if (self.path != route or self.headers.get("Host") != host
                    or self.headers.get("Origin") not in (None, "http://" + host)
                    or self.headers.get_content_type() != "application/json"):
                return self.send_error(403)
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length < 512:
                    raise ValueError
                answer = json.loads(self.rfile.read(length))
                if not isinstance(answer, dict):
                    raise ValueError
                keyboard = answer.get("keyboard") is True
                name = None
                if not keyboard:
                    name = state_by_code.get(answer.get("code"))
            except (KeyError, ValueError, TypeError, OverflowError):
                return self.send_error(400)
            done = keyboard or name is not None
            if keyboard:
                message = "Return to Python to type the state."
            elif name:
                message = f"You selected {name}. Return to Python to enter both years."
            else:
                message = "No state there. Please click a state."
            self.reply(json.dumps(dict(done=done, message=message)).encode(), "application/json")
            if done:
                picked.put(name)

    # Only this computer can reach the page. Shut it down after one choice.
    with ThreadingHTTPServer(("127.0.0.1", 0), MapHandler) as server:
        host = f"127.0.0.1:{server.server_port}"
        thread = Thread(target=server.serve_forever, args=(0.1,), daemon=True)
        thread.start()
        try:
            handle = show_selector("http://" + host + route)
            try:
                state = picked.get(timeout=180)
            except Empty:
                print("Map timed out. Please type the state instead.")
                state = None
        finally:
            server.shutdown()
            thread.join()
    close_selector(handle, state)
    return state


def keyboard_state():
    """Allow a text choice when the computer has no graphical desktop."""
    names = {name.lower(): name for name in states.index}
    names.update({row.postal.lower(): name for name, row in states.iterrows()})
    while True:
        answer = input("State name or two-letter code (Q to quit) > ").strip().lower()
        if answer == "q":
            return None
        if answer in names:
            return names[answer]
        print("Choose one of the 50 U.S. states.")

def show_selector(url):
    import webbrowser
    print(f"Click a state in the browser. If it does not open, visit {url}", flush=True)
    webbrowser.open(url)


def close_selector(handle, state):
    pass


def show_results(state, table, chart, panels, note):
    print(f"{state} • Temperature in °F • Change = later minus earlier")
    print(table.to_string())
    print(note)
    if plt.get_backend().lower() != "agg":
        print("Close both plot windows to continue.")
        plt.show(block=True)
    plt.close(chart)
    plt.close(panels)


def ask_year(state, earlier=None):
    """Keep the correct first year if the second answer needs a change."""
    years = years_by_state[state]
    if earlier is None:
        question = f"{state} • Earlier year ({years[0]}–{years[-2]})"
    else:
        question = f"{state} • Later year ({earlier + 1}–{years[-1]})"
    while True:
        answer = input(question + " > ").strip()
        if answer.lower() == "q":
            return None
        if earlier is not None and answer.lower() == "back":
            return "back"
        try:
            return validate_year(answer, state, earlier)
        except ValueError as error:
            print(f"Warning! {error} Please try again.", flush=True)


def ask_for_years(state):
    print(f"Which two years would you like to compare for {state}?", flush=True)
    print("Enter one year at a time. Type BACK at the second prompt to change the first, or Q to quit.", flush=True)
    while True:
        first = ask_year(state)
        if first is None:
            return None
        last = ask_year(state, first)
        if last is None:
            return None
        if last != "back":
            return first, last


from urllib.request import Request,urlopen
from urllib.parse import urlencode
import json,re
def research_url(year):
    query = urlencode({"query.title":f"global climate {year}", "rows":24,
                       "select":"title,DOI,published,container-title"})
    return "https://api.crossref.org/works?" + query


def find_research(year):
    """Keep global physical-climate titles explicitly naming the comparison year."""
    req = Request(research_url(year),headers={"User-Agent":"HotInHere/1.0 (https://github.com/pborin/USA_Temperature)"})
    with urlopen(req, timeout=14) as response:
        records = json.load(response)["message"]["items"]
    papers = []
    seen = set()
    for item in records:
        title = re.sub("<[^>]*>", "", (item.get("title") or [""])[0]).strip()
        doi = item.get("DOI","")
        if (not re.search(rf"\b{year}\b",title)
                or not re.search(r"global and regional climate in|state of the (?:global )?climate|status of the global climate|global (?:mean |surface |ocean |air )*(?:temperatures?|warming|sea.level|climate in |climate of |climate during )",title,re.I)
                or re.search(r"mars |econom|provisional|retract|litigation|correction|conferenc|law |bibliometric|predict|policy|policies|projection|future|scenario",title,re.I)
                or not re.fullmatch(r"10\.\d{4,9}/[-A-Za-z0-9._();/:]+",doi)):
            continue
        if title.lower() in seen:
            continue
        seen.add(title.lower())
        pub = item.get("published",{}).get("date-parts",[[None]])[0][0]
        if isinstance(pub, int) and pub < year:
            continue
        papers.append([title, doi, pub])
    return papers[:3]


from html import escape
from concurrent.futures import ThreadPoolExecutor


def milestones(signals, a, b):
    """Largest step beyond a previous record in each series, excluding the endpoints."""
    events = []
    for key, label, sign, unit in [
        ("air", "Global surface temperature", 1, "°C"),
        ("water", "Ocean surface temperature", 1, "°C"),
        ("north", "September Arctic ice extent", -1, " million km²"),
        ("south", "February Antarctic ice extent", -1, " million km²")
    ]:
        values = signals[key][5]
        start = min(map(int, values))
        record = values[str(start)]
        best, event = 0, None
        for year in range(start+1, b):
            v = values[str(year)]
            step = sign * (v - record)
            if step > 0:
                if year > a and year >= start+5 and step > best and step >= 0.005:
                    best = step
                    direction = "above the previous high" if sign==1 else "below the previous low"
                    event = (year, f"{label} was {step:.2f}{unit} {direction} in the series since {start}.")
                record = v
        if event:
            events.append(event)
    return sorted(events, key=lambda e:e[0])


def climate_report(a, b, online=True):
    """Generate a worldwide report. The selected state is intentionally not an input."""
    signals = world["signals"]
    air = signals["air"][5]
    avg = lambda year: sum(air[str(t)] for t in range(year-9,year+1))/10
    highest = max(air[str(t)] for t in range(a,b+1))
    peak = ", ".join(str(t) for t in range(a,b+1) if air[str(t)]==highest)
    def describe(change, rise, fall, unit):
        if abs(change)<.005:
            return "unchanged at this precision"
        return f"{abs(change):.2f}{unit} {rise if change>0 else fall}"
    temp_diff = describe(air[str(b)]-air[str(a)], "warmer","cooler","°C")
    sea = signals["level"][5]
    sea_diff = describe(sea[str(b)]-sea[str(a)],"higher","lower"," cm")
    avg_diff = describe(avg(b)-avg(a), "warmer","cooler","°C")
    text = (f"Earth’s surface was {temp_diff} in {b} than in {a}. Global mean sea level was {sea_diff}. "
            f"The highest annual global temperature in this interval occurred in {peak} "
            f"({highest:+.2f}°C relative to 1951–1980).")
    longer = f"The global average for {b-9}–{b} was {avg_diff} than for {a-9}–{a}."
    if b-a<10:
        longer += " These two ten-year windows overlap."
    html = f"<h2>Worldwide climate changes · {a} to {b}</h2><p>{text}</p><p>{longer} Two individual years alone cannot establish a climate trend.</p>"
    for year in (a,b):
        html += f"<p><b>{year}</b> &nbsp; {escape(world['notes'][str(year)])}</p>"
    records = milestones(signals, a, b)
    if records:
        html += f"<h3>Records set between {a} and {b}</h3>"
        for t,event in records:
            html += f"<div><b>{t}</b> &nbsp; {event}</div>"
        html += "<small>Each series shows its largest record break between the two years, after at least five earlier observations.</small>"
    html += f"<table><thead><tr><th>Measure</th><th>{a}</th><th>{b}</th><th>Change</th><th>Source</th></tr></thead><tbody>"
    for name,unit,baseline,source,url,values in signals.values():
        v1, v2 = values.get(str(a)),values.get(str(b))
        one = "—" if v1 is None else f"{v1:.2f}"
        two = "—" if v2 is None else f"{v2:.2f}"
        delta = "—" if None in [v1,v2] else f"{v2-v1:+.2f}"
        html += (f"<tr><td>{name} · {unit}<br><small>{baseline}</small></td>"
                 f"<td>{one}</td><td>{two}</td><td>{delta}</td>"
                 f'<td><a href="{url}" target="_blank" rel="noopener">{source}</a></td></tr>')
    html += """</tbody></table><p>Changes use unrounded values. A dash means the series had not started.
    Sea level uses CSIRO through 1992 and NOAA from 1993. The two temperature series use different reference periods.
    Compare within each row. ppm and ppb mean parts per million and billion.</p>
    <p>El Niño and La Niña follow the <a href="https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/oni/v5/">NOAA historical Oceanic Niño Index</a>.
    Months indicate centers of three-month seasons. The threshold is ±0.5°C for at least five overlapping seasons.
    The global greenhouse gas data come from NOAA GML and its partners.
    HadSST.4.2.0.0 © Crown copyright, under the <a href="https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/">Open Government Licence v3</a>.</p>
    <h3>Research about these years</h3><p>Crossref matches titles. Publication years can be later.
    Some publishers limit full-text access. The calculations above use the included data.</p>"""
    def search(year):
        saved=world["cache"].get(str(year),[])
        if online:
            try:
                results=find_research(year)
                if results:
                    return "Crossref",results
            except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError):
                return "Search unavailable · saved sources" if saved else "Search unavailable",saved
        return "Saved sources" if saved else "No saved matches",saved
    with ThreadPoolExecutor(max_workers=2) as pool:
        for year,(status,papers) in zip((a,b),pool.map(search,(a,b))):
            html+=f"<h4>{year} · {status}</h4>"
            for title,doi,pub in papers:
                stamp=f" · Published {escape(str(pub))}" if pub else ""
                html+=f'<p><a href="https://doi.org/{escape(doi)}" target="_blank" rel="noopener">{escape(title)}</a>{stamp}</p>'
            query=urlencode({"q":f'global climate annual report WMO NOAA "{year}" worldwide temperature ocean sea level'})
            html+=f'<p><a href="https://www.google.com/search?{query}" target="_blank" rel="noopener">Search Google for {year} global reports</a></p>'
    return html


def save_world_report(html,a,b):
    """Write a standalone readable report with working source links."""
    folder = PLOT_DIR.parent / "reports"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"World_{a}_{b}.html"
    count = 1
    while path.exists():
        count += 1
        path = folder / f"World_{a}_{b}_{count}.html"
    page = """<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Hot in Here · Worldwide climate report</title>
    <style>body{margin:auto;max-width:900px;padding:4%;color:#193649;font:16px/1.6 system-ui}
    h2{font:600 32px Georgia}table{width:100%;border-collapse:collapse;font-size:clamp(11px,2vw,15px)}
    td,th{text-align:right;border-bottom:1px solid #dae3ea;padding:8px 2px}
    td:first-child,th:first-child{text-align:left}td:nth-child(4){background:#edf4f7;font-weight:bold}
    small{color:#536c7d}a{color:#145986}</style><body>"""
    with path.open("x",encoding="utf-8") as out:
        out.write(page + html + "</body></html>")
    return path


def main():
    """Pick a state, validate both years, display both figures and offer another round."""
    global chosen_state, old_year, new_year, result, state_plot, maps
    chosen_state = old_year = new_year = result = state_plot = maps = None
    use_window = use_map
    state = None
    while True:
        if state is None:
            if use_window:
                print("Select a state on the map or choose the keyboard option.", flush=True)
                try:
                    state = click_in_window()
                except (ImportError, RuntimeError, OSError) as error:
                    print("The map window could not open.", error)
                    use_window = False
            if state is None:
                state = keyboard_state()
                if state is None:
                    return
        chosen_state = state
        old_year = new_year = result = state_plot = maps = None
        print(f"You selected {chosen_state}.", flush=True)
        # Ask for the range once the map returns a valid state.
        pair = ask_for_years(chosen_state)
        if pair is None:
            return
        first, last = pair
        print(f"Drawing {state} history and maps for {first} and {last}…", flush=True)
        # create_comparison calls plt_state for the history and temp_plot for the maps.
        table, chart, panels, note = create_comparison(state, first, last)
        chosen_state, old_year, new_year = state, first, last
        result, state_plot, maps = table, chart, panels
        show_results(state, table, chart, panels, note)
        global world_report
        print("Building the global report…", flush=True)
        world_report = climate_report(first,last,online=search_online)
        if save_plots:
            try:
                print("Global report saved in", save_world_report(world_report,first,last))
            except OSError as error:
                print("Could not save the report.", error)
        while True:
            answer = input("Another comparison? Y = new state, S = same state, N = finish > ").strip().lower()
            if answer in ("n", "no", "q"):
                return
            if answer in ("y", "yes"):
                state = None
                break
            if answer in ("s", "same"):
                break
            print("Please type Y, S or N.", flush=True)


if __name__ == "__main__":
    main()
