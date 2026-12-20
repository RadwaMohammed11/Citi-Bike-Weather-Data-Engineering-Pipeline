
import pandas as pd
import json
from pathlib import Path
from datetime import datetime

# 1. Define project paths
BASE_DIR = Path(__file__).resolve().parent.parent

BRONZE_DIR = BASE_DIR / "data" / "bronze"
LOG_DIR = BASE_DIR / "logs"

LOG_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 50)
print("CITI BIKE DATA INGESTION")
print("=" * 50)

# 2. Read Citi Bike CSV files
csv_files = [
    BRONZE_DIR / "202401-citibike-tripdata_1.csv",
    BRONZE_DIR / "202401-citibike-tripdata_2.csv"
]

total_trips = 0

for file_path in csv_files:

    print(f"\nReading: {file_path.name}")

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    row_count = 0
    columns = None

    # Read large CSV files in chunks
    for chunk in pd.read_csv(file_path, chunksize=100000):
        row_count += len(chunk)

        if columns is None:
            columns = chunk.columns.tolist()

    total_trips += row_count

    print("Rows:", row_count)
    print("Columns:", columns)

print("\nTotal Bike Trips:", total_trips)


# 3. Read Weather JSON file
weather_file = BRONZE_DIR / "weather_january_2024.json"

print("\nReading Weather Data...")

if not weather_file.exists():
    raise FileNotFoundError("Weather JSON file not found")

with open(weather_file, "r", encoding="utf-8") as file:
    weather_data = json.load(file)

hourly_data = weather_data["hourly"]

print("Weather Location: New York")
print("Weather Records:", len(hourly_data["time"]))
print("Weather Variables:", list(hourly_data.keys()))


# 4. Create ingestion report
report = {
    "ingestion_date": datetime.now().isoformat(),
    "bike_source": "Citi Bike CSV",
    "bike_files": [f.name for f in csv_files],
    "total_bike_trips": total_trips,
    "weather_source": "Open-Meteo JSON",
    "weather_records": len(hourly_data["time"]),
    "status": "SUCCESS"
}

report_file = LOG_DIR / "ingestion_report.json"

with open(report_file, "w", encoding="utf-8") as file:
    json.dump(report, file, indent=4)

print("\n" + "=" * 50)
print("INGESTION COMPLETED SUCCESSFULLY!")
print("Report saved at:", report_file)
print("=" * 50)
