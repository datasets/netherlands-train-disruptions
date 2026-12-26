"""Build the list of disruptions announced on the Dutch railway since 2011 from Rijden de Treinen's yearly open data files.

Reads the list of yearly CSV files from the publisher's open data page, saves them in archive/, and writes:
  data/disruptions.csv           one row per disruption
  data/disruptions-by-year.csv   count, short and long disruptions, middle length
  data/cause-groups-by-year.csv  the same by the publisher's cause group
  data/causes-by-year.csv        the same by cause
  data/lines-by-year.csv         the same by railway line
Standard library only. Run: python3 scripts/build.py
"""
import csv
import io
import re
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent.parent
PAGE = "https://www.rijdendetreinen.nl/en/open-data/disruptions"
FILE = re.compile(r"https://opendata\.rijdendetreinen\.nl/public/disruptions/disruptions-(\d{4})\.csv")
HEADER = ["rdt_id", "ns_lines", "rdt_lines", "rdt_lines_id", "rdt_station_names", "rdt_station_codes", "cause_nl",
          "cause_en", "statistical_cause_nl", "statistical_cause_en", "cause_group", "start_time", "end_time",
          "duration_minutes"]
GROUPS = {"accidents", "engineering work", "external", "infrastructure", "logistical", "rolling stock", "staff",
          "unknown", "weather"}
TRANSLATE = {"staking bij NS": "strike at NS"}  # the one label the publisher leaves in Dutch


def get(url):
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "DataHub (+https://datahub.io)"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError:
            raise  # a refusal or a missing file is an answer, not a dropped connection
        except OSError:
            if attempt == 4:
                raise
            time.sleep(5 * (attempt + 1))


def split(text):
    return [p.strip() for p in text.split(",") if p.strip()]


def iso(text):
    return datetime.strptime(text, "%Y-%m-%d %H:%M:%S").isoformat() if text else ""


def middle(lengths):
    return f"{median(lengths):g}" if lengths else ""


def write(name, header, rows):
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def summarise(records, keys):
    """Count and middle length of the records under each key; `keys` returns the keys one record counts under."""
    lengths, counts = defaultdict(list), Counter()
    for r in records:
        for k in keys(r):
            counts[k] += 1
            if r["duration_minutes"] != "":
                lengths[k].append(r["duration_minutes"])
    return [(*k, counts[k], middle(lengths[k])) for k in sorted(counts)]


def main():
    urls = {int(m[1]): m[0] for m in FILE.finditer(get(PAGE).decode("utf-8"))}
    years = sorted(urls)
    assert years and years[0] == 2011 and years == list(range(2011, years[-1] + 1)) and years[-1] >= 2025, years
    raw = []
    for y in years:
        body = get(urls[y])
        (ROOT / "archive" / f"disruptions-{y}.csv").write_bytes(body)
        rd = csv.DictReader(io.StringIO(body.decode("utf-8"), newline=""))
        assert rd.fieldnames == HEADER, (y, rd.fieldnames)
        rows = list(rd)
        assert len(rows) >= 1800, (y, len(rows))
        assert all(r["start_time"].startswith(str(y)) for r in rows), f"{y}: a row starts in another year"
        raw += [(y, r) for r in rows]

    # The publisher leaves cause_group empty on a couple of rows: use the group it gives the same Dutch cause elsewhere
    group_of = {r["statistical_cause_nl"]: r["cause_group"] for _, r in raw if r["cause_group"]}
    english = lambda s: TRANSLATE.get(s, s)
    # A few announced lines arrive with accents encoded twice (MÃ¶nchengladbach): decode them once more
    unmangle = lambda s: s.encode("cp1252").decode("utf-8") if "Ã" in s else s
    out, filled = [], 0
    for y, r in raw:
        lines, stations = split(r["rdt_lines"]), split(r["rdt_station_names"])
        assert len(lines) == len(split(r["rdt_lines_id"])) and len(stations) == len(split(r["rdt_station_codes"])), r
        filled += not r["cause_group"]
        group = r["cause_group"] or group_of[r["statistical_cause_nl"]]
        assert group in GROUPS, group
        start, end = iso(r["start_time"]), iso(r["end_time"])
        assert not end or end >= start, r
        minutes = int(r["duration_minutes"]) if r["duration_minutes"] else ""
        assert minutes == "" or minutes >= 0, r
        out.append({"year": y, "disruption_id": int(r["rdt_id"]), "start_time": start, "end_time": end,
                    "duration_minutes": minutes, "cause_group": group, "cause": english(r["statistical_cause_en"]),
                    "cause_dutch": r["statistical_cause_nl"], "last_announced_cause": english(r["cause_en"]),
                    "lines": lines, "stations": stations, "announced_lines": unmangle(" ".join(r["ns_lines"].split()))})
    out.sort(key=lambda r: (r["start_time"], r["disruption_id"]))
    assert len({r["disruption_id"] for r in out}) == len(out) >= 62000, "disruption ids repeat, or rows are missing"
    assert filled < 20, f"{filled} rows without a cause group"

    head = ["disruption_id", "start_time", "end_time", "duration_minutes", "cause_group", "cause", "cause_dutch",
            "last_announced_cause", "lines", "stations", "announced_lines"]
    write("disruptions.csv", head,
          ([("; ".join(r[h]) if isinstance(r[h], list) else r[h]) for h in head] for r in out))

    by_year = []
    for y, n, mid in summarise(out, lambda r: [(r["year"],)]):
        known = [r["duration_minutes"] for r in out if r["year"] == y and r["duration_minutes"] != ""]
        short = sum(m < 60 for m in known)
        by_year.append((y, n, short, len(known) - short, n - len(known), mid))
    write("disruptions-by-year.csv", ["year", "disruptions", "under_one_hour", "one_hour_or_more", "length_unknown",
                                      "median_minutes"], by_year)
    groups = summarise(out, lambda r: [(r["year"], r["cause_group"])])
    write("cause-groups-by-year.csv", ["year", "cause_group", "disruptions", "median_minutes"], groups)
    causes = summarise(out, lambda r: [(r["year"], r["cause_group"], r["cause"] or "not given")])
    write("causes-by-year.csv", ["year", "cause_group", "cause", "disruptions", "median_minutes"], causes)
    lines = summarise(out, lambda r: [(r["year"], l) for l in set(r["lines"])])
    write("lines-by-year.csv", ["year", "line", "disruptions", "median_minutes"], lines)

    for y, n, *_ in by_year:
        assert sum(g[2] for g in groups if g[0] == y) == sum(c[3] for c in causes if c[0] == y) == n, y
        assert max(l[2] for l in lines if l[0] == y) <= n, y
    print(f"{len(out)} disruptions, {years[0]}-{years[-1]}; {filled} cause groups filled")


if __name__ == "__main__":
    main()
