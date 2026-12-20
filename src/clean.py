
import pandas as pd
import json
from pathlib import Path
# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
BRONZE = BASE_DIR / "data" / "bronze"
SILVER = BASE_DIR / "data" / "silver"
LOGS = BASE_DIR / "logs"
SILVER.mkdir(parents=True, exist_ok=True)
LOGS.mkdir(parents=True, exist_ok=True)
def clean_bike_data():
    print("\nCLEANING BIKE DATA")
    # Read CSV files
    files = sorted(BRONZE.glob("*citibike*.csv"))
    df = pd.concat(
        [
            pd.read_csv(
                file,
                dtype={
                    "ride_id": "string",
                    "start_station_id": "string",
                    "end_station_id": "string"
                }
            )
            for file in files
        ],
        ignore_index=True
    )
    original_rows = len(df)
    missing_before = df.isna().sum().to_dict()
    # 1. Fix data types
    for col in ["started_at", "ended_at"]:
        df[col] = pd.to_datetime(
            df[col], format="mixed", errors="coerce"
        )
    for col in [
        "start_lat", "start_lng",
        "end_lat", "end_lng"
    ]:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )
    # 2. Standardise codes
    for col in [
        "ride_id",
        "start_station_id",
        "end_station_id"
    ]:
        df[col] = df[col].str.strip()
        df[col] = df[col].replace("", pd.NA)
    for col in ["member_casual", "rideable_type"]:
        df[col] = (
            df[col].astype("string")
            .str.strip()
            .str.lower()
            .replace("", pd.NA)
        )
    # 3. Remove exact duplicates
    before = len(df)
    df = df.drop_duplicates()
    duplicates = before - len(df)
    # 4. Handle missing station information
    for col in [
        "start_station_name",
        "end_station_name",
        "start_station_id",
        "end_station_id"
    ]:
        df[col] = (
            df[col].astype("string")
            .str.strip()
            .replace("", pd.NA)
            .fillna("unknown")
        )
    # Prepare hourly join key
    df["trip_hour"] = df["started_at"].dt.floor("h")
    # Calculate trip duration in minutes
    df["duration_minutes"] = (
        df["ended_at"] - df["started_at"]
    ).dt.total_seconds() / 60
    # 5. Save clean data as Parquet
    df.to_parquet(
        SILVER / "bike_trips_clean.parquet",
        index=False
    )
    print("Original rows:", original_rows)
    print("Duplicates removed:", duplicates)
    print("Cleaned rows:", len(df))
    return {
        "original_rows": original_rows,
        "duplicates_removed": duplicates,
        "cleaned_rows": len(df),
        "missing_before": missing_before,
        "missing_after": df.isna().sum().to_dict()
    }
def clean_weather_data():
    print("\nCLEANING WEATHER DATA")
    # Read JSON file
    with open(
        BRONZE / "weather_january_2024.json",
        encoding="utf-8"
    ) as file:
        weather = json.load(file)
    # Convert JSON to DataFrame
    df = pd.DataFrame(weather["hourly"])
    original_rows = len(df)
    missing_before = df.isna().sum().to_dict()
    # 1. Fix data types
    df["time"] = pd.to_datetime(
        df["time"], errors="coerce"
    )
    numeric_columns = [
        "temperature_2m",
        "relative_humidity_2m",
        "precipitation",
        "wind_speed_10m"
    ]
    for col in numeric_columns:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )
    # 2. Remove exact duplicates
    before = len(df)
    df = df.drop_duplicates()
    duplicates = before - len(df)
    # 3. Standardise column names
    df = df.rename(columns={
        "time": "weather_hour",
        "temperature_2m": "temperature",
        "relative_humidity_2m": "humidity",
        "wind_speed_10m": "wind_speed"
    })
    # 4. Handle missing values
    # Keep missing measurements as null
    # for validation in the data quality stage.
    df = df.sort_values("weather_hour")
    # 5. Save as Parquet
    df.to_parquet(
        SILVER / "weather_clean.parquet",
        index=False
    )
    print("Original records:", original_rows)
    print("Duplicates removed:", duplicates)
    print("Cleaned records:", len(df))
    return {
        "original_rows": original_rows,
        "duplicates_removed": duplicates,
        "cleaned_rows": len(df),
        "missing_before": missing_before,
        "missing_after": df.isna().sum().to_dict(),
        "source_timezone": weather.get("timezone"),
        "source_units": weather.get("hourly_units")
    }
def main():
    print("=" * 50)
    print("DATA CLEANING PIPELINE")
    print("=" * 50)
    bike_report = clean_bike_data()
    weather_report = clean_weather_data()
    report = {
        "bike_data": bike_report,
        "weather_data": weather_report
    }
    with open(
        LOGS / "cleaning_report.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(report, file, indent=4)
    print("\n" + "=" * 50)
    print("CLEANING COMPLETED SUCCESSFULLY!")
    print("Clean data saved in:", SILVER)
    print("Cleaning report saved in:", LOGS)
    print("=" * 50)
if __name__ == "__main__":
    main()
