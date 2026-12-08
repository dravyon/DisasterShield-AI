from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = ROOT / "data/raw/daily_rainfall.csv"
OUTPUT_DIR = ROOT / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_FILE, parse_dates=["date"])
df["rain_mm"] = pd.to_numeric(df["rain_mm"], errors="coerce")

# Treat negative readings as invalid/missing, not as rainfall.
df.loc[df["rain_mm"] < 0, "rain_mm"] = float("nan")

print("Date range:", df["date"].min().date(), "to", df["date"].max().date())
print("Missing/invalid rainfall readings:", df["rain_mm"].isna().sum())
print("\nDaily rainfall summary by district:")
print(df.groupby("district")["rain_mm"].agg(
    ["count", "mean", "median", "max"]
).round(2))

# Plot average daily rainfall by month over the full record.
monthly = (
    df.set_index("date")
      .groupby("district")["rain_mm"]
      .resample("MS")
      .mean()
      .reset_index()
)

fig, ax = plt.subplots(figsize=(12, 5))
for district, group in monthly.groupby("district"):
    ax.plot(group["date"], group["rain_mm"], label=district, linewidth=1)

ax.set(title="Monthly Average Daily Rainfall by District",
       xlabel="Date", ylabel="Rainfall (mm/day)")
ax.legend()
fig.tight_layout()
fig.savefig(OUTPUT_DIR / "monthly_rainfall_by_district.png", dpi=160)
plt.show()

# Compare the average daily rainfall for each calendar month.
df["month"] = df["date"].dt.month
seasonal = (
    df.groupby(["month", "district"])["rain_mm"]
      .mean()
      .unstack("district")
      .reindex(range(1, 13))
)

ax = seasonal.plot(figsize=(10, 5), marker="o")
ax.set(title="Average Daily Rainfall by Calendar Month",
       xlabel="Month", ylabel="Rainfall (mm/day)")
ax.set_xticks(range(1, 13))
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "seasonal_rainfall_by_district.png", dpi=160)
plt.show()

print("\nCharts saved in:", OUTPUT_DIR)