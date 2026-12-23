"""Build data/ from archive/: new cars in Denmark by fuel, buyer and municipality.
    python3 scripts/build.py        (standard library only)
"""
import collections, csv, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
A, OUT = ROOT / "archive", ROOT / "data"
BUYER = {"1000": "all", "1100": "households", "1200": "companies"}
TOTAL, ELECTRIC = "20200", "20225"
FUEL = {ELECTRIC: "electric", "20232": "plug_in_hybrid", "20205": "petrol", "20210": "diesel"}  # the rest go to "other"
NOT_MUNICIPAL = {"000", "084", "085", "083", "082", "081"}  # Denmark and its five regions; provinces have two digits


def stop(msg):
    raise SystemExit("build: " + msg)


def share(part, whole):
    return f"{100 * part / whole:.1f}" if whole else ""


def rows(name):
    with open(A / name, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=";"))


cars = collections.defaultdict(int)
for r in rows("national.csv"):
    if r["BRUG"] not in BUYER:
        stop(f"new buyer group {r['BRUG']}")
    cars[r["TID"], r["BRUG"], r["DRIV"]] += int(r["INDHOLD"])
months = sorted({k[0] for k in cars})
fuels = {k[2] for k in cars} - {TOTAL}
if months[0] != "2018M01" or len(months) != 12 * (int(months[-1][:4]) - 2018) + int(months[-1][-2:]):
    stop("a month is missing")

OUT.mkdir(exist_ok=True)
HEAD = ["buyer", "new_cars", *FUEL.values(), "other", "electric_share_percent"]


def line(period, buyer):
    """One row for a list of months."""
    n = {f: sum(cars[m, buyer, f] for m in period) for f in fuels | {TOTAL}}
    if sum(n[f] for f in fuels) != n[TOTAL]:
        stop(f"{period[0]} {BUYER[buyer]}: the fuels don't add up")
    return [BUYER[buyer], n[TOTAL], *(n[f] for f in FUEL), sum(n[f] for f in fuels - set(FUEL)), share(n[ELECTRIC], n[TOTAL])]


for m in months:
    for f in fuels | {TOTAL}:
        if cars[m, "1000", f] != cars[m, "1100", f] + cars[m, "1200", f]:
            stop(f"{m}: households and companies don't add up")
years = {y: [m for m in months if m[:4] == y] for y in sorted({m[:4] for m in months})}
with open(OUT / "monthly.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["month", *HEAD])
    w.writerows([f"{m[:4]}-{m[-2:]}", *line([m], b)] for m in months for b in BUYER)
with open(OUT / "yearly.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["year", "months_covered", *HEAD])
    w.writerows([y, len(ms), *line(ms, b)] for y, ms in years.items() for b in BUYER)

names = json.load(open(A / "regions.json"))
local = collections.defaultdict(int)
for r in rows("municipalities.csv"):
    local[r["TID"][:4], r["OMRÅDE"], r["BRUG"], r["DRIV"]] += int(r["INDHOLD"])
places = [c for c in names if len(c) == 3 and c not in NOT_MUNICIPAL and names[c] != "Not stated"]
if len(places) != 99:  # 98 municipalities and Christiansø
    stop(f"{len(places)} municipalities, expected 99")
with open(OUT / "municipalities.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["year", "months_covered", "municipality_code", "municipality", "new_cars", "electric", "electric_share_percent",
                "household_new_cars", "household_electric", "household_electric_share_percent"])
    for y, ms in years.items():
        gap = sum(cars[m, "1000", TOTAL] for m in ms) - sum(local[y, c, "1000", TOTAL] for c in places)
        if not 0 <= gap < 0.02 * sum(cars[m, "1000", TOTAL] for m in ms):
            stop(f"{y}: municipalities are {gap} cars short of the national total")
        for c in sorted(places):
            v = [local[y, c, b, d] for b in ("1000", "1100") for d in (TOTAL, ELECTRIC)]
            w.writerow([y, len(ms), c, names[c], v[0], v[1], share(v[1], v[0]), v[2], v[3], share(v[3], v[2])])
print(f"{len(months)} months to {months[-1]}, {len(years) * 99} municipality rows")
