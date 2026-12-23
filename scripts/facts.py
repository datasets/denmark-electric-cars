"""Print the figures quoted in README.md, datapackage.json and FACT.md:  python3 scripts/facts.py"""
import csv, pathlib
D = pathlib.Path(__file__).resolve().parent.parent / "data"
Y = {(r["year"], r["buyer"]): r for r in csv.DictReader(open(D / "yearly.csv"))}
M = list(csv.DictReader(open(D / "monthly.csv")))
for b in ("all", "households", "companies"):
    print(b, "electric share by year:", {y: float(r["electric_share_percent"]) for (y, x), r in Y.items() if x == b})
for f in ("new_cars", "electric", "petrol", "diesel", "plug_in_hybrid"):
    print(f"{f}, all buyers:", {y: int(r[f]) for (y, x), r in Y.items() if x == "all"})
last = max(r["month"] for r in M)
print("latest month:", [r for r in M if r["month"] == last])
print("household cars that burn petrol, by year:", {y: int(r["petrol"]) for (y, x), r in Y.items() if x == "households"})
print("first month over half electric:", {b: next(r["month"] for r in M if r["buyer"] == b and float(r["electric_share_percent"]) > 50) for b in ("all", "households", "companies")})
print("same 11 months of 2025 and 2026:", {b: [round(100 * sum(int(r["electric"]) for r in s) / sum(int(r["new_cars"]) for r in s), 1) for y in ("2025", "2026") for s in [[r for r in M if r["buyer"] == b and r["month"][:4] == y and r["month"][5:] <= "11"]]] for b in ("all", "households", "companies")})
print("companies' share of new cars:", {y: round(100 * int(Y[y, "companies"]["new_cars"]) / int(Y[y, "all"]["new_cars"]), 1) for y in sorted({k[0] for k in Y})})
P = [r for r in csv.DictReader(open(D / "municipalities.csv")) if r["year"] == last[:4] and int(r["household_new_cars"]) >= 100]
s = sorted((float(r["household_electric_share_percent"]), r["municipality"], int(r["household_new_cars"])) for r in P)
print(len(P), "municipalities with at least 100 household cars, lowest and highest electric share:", s[:3], s[-3:])
s = sorted((float(r["electric_share_percent"]), r["municipality"], int(r["new_cars"])) for r in P)
print("all buyers, lowest:", s[:6])
