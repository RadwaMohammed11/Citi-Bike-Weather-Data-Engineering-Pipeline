import pandas as pd
import json
from pathlib import Path
# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
SILVER_DIR = BASE_DIR / "data" / "silver"
GOLD_DIR = BASE_DIR / "data" / "gold"
LOGS_DIR = BASE_DIR / "logs"
def main():
    GOLD_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    print("Starting Gold Layer pipeline...")
    # 1. Load validated Silver datasets
    bike = pd.read_parquet(
        SILVER_DIR / "bike_trips_validated.parquet"
    )
    weather = pd.read_parquet(
        SILVER_DIR / "weather_validated.parquet"
    )
    print(f"Bike records: {len(bike):,}")
    print(f"Weather records: {len(weather):,}")
    # 2. Prepare timestamps
    bike["trip_hour"] = pd.to_datetime(bike["trip_hour"])
    weather["weather_hour"] = pd.to_datetime(
        weather["weather_hour"]
    )
    # 3. Integrate bike trips and weather data
    merged = bike.merge(
        weather,
        left_on="trip_hour",
        right_on="weather_hour",
        how="left",
        validate="many_to_one",
        indicator=True
    )
    unmatched = int(
        (merged["_merge"] == "left_only").sum()
    )
    integrated = merged.loc[
        merged["_merge"] == "both"
    ].drop(columns=["_merge"]).copy()
    if integrated.empty:
        raise ValueError(
            "No matching bike and weather records."
        )
    # 4. Create analytical features
    integrated["date"] = (
        integrated["trip_hour"].dt.normalize()
    )
    integrated["hour"] = (
        integrated["trip_hour"].dt.hour
    )
    integrated["day_of_week"] = (
        integrated["trip_hour"].dt.day_name()
    )
    integrated["is_weekend"] = (
        integrated["trip_hour"].dt.day_of_week >= 5
    )
    # 5. Save integrated dataset
    integrated.to_parquet(
        GOLD_DIR / "bike_weather_integrated.parquet",
        index=False
    )
    # 6. Create hourly analytics
    hourly = integrated.groupby("trip_hour").agg(
        total_trips=("ride_id", "count"),
        avg_duration_minutes=("duration_minutes", "mean"),
        temperature=("temperature", "first"),
        humidity=("humidity", "first"),
        precipitation=("precipitation", "first"),
        wind_speed=("wind_speed", "first")
    ).reset_index()
    # Include weather hours with zero matched trips
    hourly = weather.merge(
        hourly[[
            "trip_hour",
            "total_trips",
            "avg_duration_minutes"
        ]],
        left_on="weather_hour",
        right_on="trip_hour",
        how="left",
        validate="one_to_one"
    )
    hourly["total_trips"] = (
        hourly["total_trips"].fillna(0).astype(int)
    )
    hourly = hourly.drop(columns=["trip_hour"])
    hourly = hourly.rename(
        columns={"weather_hour": "trip_hour"}
    ).sort_values("trip_hour")
    hourly.to_parquet(
        GOLD_DIR / "hourly_analytics.parquet",
        index=False
    )
    # 7. Create daily analytics
    hourly["date"] = (
        hourly["trip_hour"].dt.normalize()
    )
    daily = hourly.groupby("date").agg(
        total_trips=("total_trips", "sum"),
        avg_temperature=("temperature", "mean"),
        avg_humidity=("humidity", "mean"),
        total_precipitation=("precipitation", "sum"),
        avg_wind_speed=("wind_speed", "mean")
    ).reset_index()
    daily_duration = integrated.groupby("date")[
        "duration_minutes"
    ].mean().reset_index(
        name="avg_duration_minutes"
    )
    daily = daily.merge(
        daily_duration,
        on="date",
        how="left"
    )
    daily.to_parquet(
        GOLD_DIR / "daily_analytics.parquet",
        index=False
    )
    # 8. Generate Gold Layer report
    report = {
        "status": "success",
        "bike_input_records": len(bike),
        "weather_input_records": len(weather),
        "integrated_records": len(integrated),
        "unmatched_records": unmatched,
        "match_rate_percent": round(
            len(integrated) / len(bike) * 100, 2
        ),
        "hourly_records": len(hourly),
        "daily_records": len(daily),
        "output_files": [
            "data/gold/bike_weather_integrated.parquet",
            "data/gold/hourly_analytics.parquet",
            "data/gold/daily_analytics.parquet"
        ]
    }
    with open(
        LOGS_DIR / "gold_report.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(report, file, indent=4)
    print("\nGold Layer completed successfully!")
    print(json.dumps(report, indent=4))
if __name__ == "__main__":
    main()

