# Step 1: combine all daily TripUpdate files, clean lightly, print a few numbers.
# Needs only: pandas, numpy.   Usage: set GB_FOLDER and OUT_FOLDER below, then run.
import glob
import os
import pandas as pd
import numpy as np

GB_FOLDER = r"C:\Data\gb"          # folder that holds the daily csv files (any number of days)
OUT_FOLDER = r"C:\Data\clean"      # where the clean files will be saved
os.makedirs(OUT_FOLDER, exist_ok=True)

# only the columns we need (keeps memory small)
cols = ["service_date", "route", "route_id", "trip_id", "stop_sequence", "stop_id",
        "stop_name", "scheduled_arrival", "arrival_delay_min", "departure_delay_min",
        "trip_status", "stop_status"]

# 1) read every file and stack them
files = sorted(glob.glob(os.path.join(GB_FOLDER, "gb-aubin-TripUpdate-*.csv")))
print("files found:", len(files))
parts = []
for f in files:
    day = pd.read_csv(f, usecols=cols)
    print(os.path.basename(f), "->", len(day), "rows")
    parts.append(day)
df = pd.concat(parts, ignore_index=True)
print("rows after combining:", len(df))

# 2) light cleaning
rows_start = len(df)
df = df.drop_duplicates()                                   # exact duplicate rows
df = df.dropna(subset=["stop_sequence", "stop_name"])       # rows missing stop info
df["service_date"] = pd.to_datetime(df["service_date"])
df["scheduled_arrival"] = pd.to_datetime(df["scheduled_arrival"])
df["stop_sequence"] = df["stop_sequence"].astype(int)
# duplicate stop of the same trip on the same day: keep the first
df = df.drop_duplicates(subset=["service_date", "trip_id", "stop_sequence"])
print("rows removed by cleaning:", rows_start - len(df))

# delay column: use arrival delay, if missing use departure delay
df["delay_min"] = df["arrival_delay_min"].fillna(df["departure_delay_min"])

# flags
df["is_cancelled"] = (df["trip_status"] == "cancelled")
df["is_skipped"] = (df["stop_status"] == "skipped")
df["hour"] = df["scheduled_arrival"].dt.hour
df["weekday"] = df["service_date"].dt.day_name()

# only rows with a real delay value are used for delay numbers
ok = df[(~df["is_cancelled"]) & (~df["is_skipped"]) & df["delay_min"].notna()].copy()
# extreme values (more than 3 hours early/late) are most likely errors
ok = ok[(ok["delay_min"] >= -60) & (ok["delay_min"] <= 180)]
ok["is_late"] = ok["delay_min"] > 5         # late = more than 5 minutes

# 3) a few numbers
print("\n--- numbers ---")
print("days:", df["service_date"].nunique())
print("stop records:", len(df))
print("trips:", df["trip_id"].nunique())
print("cancelled stop records:", int(df["is_cancelled"].sum()))
print("skipped stop records:", int(df["is_skipped"].sum()))
print("average delay (min):", round(ok["delay_min"].mean(), 2))
print("median delay (min):", ok["delay_min"].median())
print("late % (>5 min):", round(ok["is_late"].mean() * 100, 2))

print("\naverage delay per day:")
print(ok.groupby("service_date")["delay_min"].mean().round(2))
print("\nworst 5 routes by average delay (routes with 1000+ records):")
r = ok.groupby("route").agg(records=("delay_min", "size"), avg_delay=("delay_min", "mean"))
print(r[r["records"] >= 1000].sort_values("avg_delay", ascending=False).head(5).round(2))
print("\nworst 5 stations by average delay (500+ records):")
s = ok.groupby("stop_name").agg(records=("delay_min", "size"), avg_delay=("delay_min", "mean"))
print(s[s["records"] >= 500].sort_values("avg_delay", ascending=False).head(5).round(2))

# 4) save the clean files (these go to SQL in the next step)
df["service_date"] = df["service_date"].dt.strftime("%Y-%m-%d")
df.to_csv(os.path.join(OUT_FOLDER, "trip_stops_clean.csv"), index=False)

daily = (df.assign(delay_ok=df["delay_min"].where(~df["is_cancelled"] & ~df["is_skipped"]))
           .groupby(["service_date", "route_id", "route"])
           .agg(stop_records=("trip_id", "size"),
                trips=("trip_id", "nunique"),
                cancelled_records=("is_cancelled", "sum"),
                skipped_records=("is_skipped", "sum"),
                avg_delay_min=("delay_ok", "mean"),
                max_delay_min=("delay_ok", "max"))
           .reset_index())
daily["avg_delay_min"] = daily["avg_delay_min"].round(2)
daily.to_csv(os.path.join(OUT_FOLDER, "daily_route_summary.csv"), index=False)
print("\nsaved: trip_stops_clean.csv and daily_route_summary.csv in", OUT_FOLDER)
