# Step 2: make the ORR tables SQL-ready (tidy column names, numbers as numbers).
import os
import pandas as pd

DATA = r"C:\Data"                  # folder with the ORR csv files
OUT = r"C:\Data\clean"
os.makedirs(OUT, exist_ok=True)

def find(prefix):
    return os.path.join(DATA, [f for f in os.listdir(DATA) if f.startswith(prefix)][0])

# stations
st = pd.read_csv(find("stations"))
st = st.rename(columns={"stationName": "station_name", "crsCode": "crs_code",
                        "long": "lon", "iataAirportCode": "iata_code",
                        "constituentCountry": "country"})
st = st.drop_duplicates(subset="crs_code")
st.to_csv(os.path.join(OUT, "dim_station.csv"), index=False)

# station usage (table 1410)
u = pd.read_csv(find("table-1410"), encoding="utf-8-sig")
u.columns = [c.replace("\n", " ").strip() for c in u.columns]
keep = {"Station name": "station_name",
        "Entries and exits: Full price tickets": "full_price",
        "Entries and exits: Reduced price tickets": "reduced_price",
        "Entries and exits: Season tickets": "season",
        "Entries and exits: All tickets": "all_tickets",
        "Interchanges": "interchanges",
        "Three Letter Code (TLC)": "crs_code", "Region": "region"}
u = u.rename(columns=lambda c: " ".join(c.split()))
u = u[[c for c in keep if c in u.columns]].rename(columns=keep)
for c in ["full_price", "reduced_price", "season", "all_tickets", "interchanges"]:
    u[c] = pd.to_numeric(u[c].astype(str).str.replace(",", ""), errors="coerce")
u = u.dropna(subset=["crs_code"])
u.to_csv(os.path.join(OUT, "fact_station_usage.csv"), index=False)

# delay minutes by operator and cause (table 3184) -> long format
d = pd.read_csv(find("table-3184"), encoding="utf-8-sig")
d = d.rename(columns={"Time Period": "period", "Train Operating Company Name": "operator"})
long = d.melt(id_vars=["period", "operator"], var_name="cause", value_name="delay_minutes")
long["delay_minutes"] = pd.to_numeric(long["delay_minutes"], errors="coerce")
long = long.dropna(subset=["delay_minutes"])
long.to_csv(os.path.join(OUT, "fact_delay_minutes.csv"), index=False)

# cancellations (table 3123)
c = pd.read_csv(find("table-3123"))
c.columns = [x.strip() for x in c.columns]
c = c.rename(columns={"Time period": "period", "National or Operator": "operator",
                      "Number of trains planned": "trains_planned",
                      "Cancellations": "cancellations"})
c = c[["period", "operator", "trains_planned", "cancellations"]]
c.to_csv(os.path.join(OUT, "fact_cancellations.csv"), index=False)
print({n: len(x) for n, x in [("dim_station", st), ("fact_station_usage", u),
                              ("fact_delay_minutes", long), ("fact_cancellations", c)]})
