from itertools import groupby
import calendar

def classify_oni(observations):
    """Historical ONI method. Require five overlapping 3-month seasons of one sign."""
    def flag(row):
        value = round(row[2], 1)
        return 1 if value >= 0.5 else -1 if value <= -0.5 else 0
    months = {}
    for sign, run in groupby(observations, key=flag):
        rows = list(run)
        if sign and len(rows) >= 5:
            for year, month, value in rows:
                months.setdefault(year, []).append((month, sign))
    return months


def year_notes(signals, observations):
    """Describe global records through each year and tropical Pacific conditions."""
    phases = classify_oni(observations)
    notes = {}
    for year in range(1895, 2024):
        air = signals["air"][5]
        past = [temp for t, temp in air.items() if t < year]
        higher = sum(t > air[year] for t in past)
        if air[year] > max(past):
            lines = [f"{year} was the warmest year recorded up to that point in NASA’s series, which starts in 1880."]
        elif higher == 0:
            lines = ["Earth tied the previous high in this global series starting in 1880."]
        elif higher == 1:
            other = next(t for t,v in air.items() if t < year and v > air[year])
            lines = [f"Only {other} was warmer in NASA’s global record from 1880 through {year}."]
        else:
            lines = [f"Of the {len(past)} years from 1880 through {year-1}, {higher} had a higher global mean temperature."]
        for key, label in [("water","Annual ocean surface temperature"), ("north","September Arctic ice extent"), ("south","February Antarctic ice extent")]:
            values = signals[key][5]
            if year < min(values) + 5:
                continue
            earlier = [val for t, val in values.items() if t < year]
            if key == "water" and values[year] > max(earlier):
                lines.append(f"{label} also exceeded all earlier values since {min(values)}." if higher==0 else f"{label} exceeded all earlier values since {min(values)}.")
            elif key != "water" and values[year] < min(earlier):
                lines.append(f"{label} fell to its lowest value since {min(values)}.")
        if year >= 1950:
            events = []
            for sign, period in groupby(phases.get(year, []), key=lambda row: row[1]):
                months = [calendar.month_abbr[m] for m, _ in period]
                dates = months[0] if len(months)==1 else months[0]+"–"+months[-1]
                events.append(("El Niño" if sign==1 else "La Niña")+f" ({dates})")
            lines.append("Tropical Pacific conditions included "+" followed by ".join(events)+"." if events else "No three-month season centered in this year qualified as part of an El Niño or La Niña episode.")
        notes[year]=" ".join(lines)
    return notes
