import pandas as pd
import json
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
SILVER = BASE / "data" / "silver"
QUARANTINE = BASE / "data" / "quarantine"
LOGS = BASE / "logs"
QUARANTINE.mkdir(parents=True, exist_ok=True)
LOGS.mkdir(parents=True, exist_ok=True)
print("=" * 60)
print("DATA QUALITY PIPELINE")
print("=" * 60)
# 1. Load cleaned data
bike = pd.read_parquet(
    SILVER / "bike_trips_clean.parquet"
)
weather = pd.read_parquet(
    SILVER / "weather_clean.parquet"
)
print("Bike records:", len(bike))
print("Weather records:", len(weather))
# 2. Standardize datetime columns
bike["started_at"] = pd.to_datetime(
    bike["started_at"], errors="coerce"
)
bike["ended_at"] = pd.to_datetime(
    bike["ended_at"], errors="coerce"
)
bike["trip_hour"] = pd.to_datetime(
    bike["trip_hour"], errors="coerce"
)
weather["weather_hour"] = pd.to_datetime(
    weather["weather_hour"], errors="coerce"
)
# 3. Weather quality rules
weather_rules = {
    "missing_weather_values":
        weather.isna().any(axis=1),
    "duplicate_weather_hour":
        weather["weather_hour"].duplicated(keep=False),
    "invalid_temperature":
        ~weather["temperature"].between(-90, 60),
    "invalid_humidity":
        ~weather["humidity"].between(0, 100),
    "invalid_precipitation":
        ~(weather["precipitation"] >= 0),
    "invalid_wind_speed":
        ~(weather["wind_speed"] >= 0)
}
# 4. Quality validation function
def validate_data(df, rules, name):
    failed = pd.Series(False, index=df.index)
    reasons = pd.Series("", index=df.index)
    rule_counts = {}
    print("\nCHECKING:", name)
    for rule_name, mask in rules.items():
        mask = mask.fillna(True)
        count = int(mask.sum())
        rule_counts[rule_name] = count
        failed = failed | mask
        reasons.loc[mask] = (
            reasons.loc[mask] + rule_name + "; "
        )
        print(rule_name, ":", count)
    valid = df.loc[~failed].copy()
    rejected = df.loc[failed].copy()
    rejected["failure_reason"] = (
        reasons.loc[failed]
    )
    rejected.to_parquet(
        QUARANTINE / f"{name}_quarantine.parquet",
        index=False
    )
    valid.to_parquet(
        SILVER / f"{name}_validated.parquet",
        index=False
    )
    report = {
        "total_records": len(df),
        "passed_records": len(valid),
        "quarantined_records": len(rejected),
        "quality_score": round(
            len(valid) / len(df) * 100, 2
        ) if len(df) else 0,
        "failed_per_rule": rule_counts
    }
    print("Passed records:", len(valid))
    print("Quarantined records:", len(rejected))
    print("Quality score:", report["quality_score"], "%")
    return valid, report
# 5. Validate weather data
valid_weather, weather_report = validate_data(
    weather, weather_rules, "weather"
)
# 6. Bike quality rules
bike_rules = {
    "missing_required_values":
        bike[
            ["ride_id", "started_at", "ended_at",
             "rideable_type", "member_casual"]
        ].isna().any(axis=1),
    "duplicate_ride_id":
        bike["ride_id"].duplicated(keep=False),
    "invalid_trip_duration":
        ~(bike["duration_minutes"] > 0)
        | ~(bike["ended_at"] > bike["started_at"]),
    "invalid_start_coordinates":
        ~bike["start_lat"].between(-90, 90)
        | ~bike["start_lng"].between(-180, 180),
    "invalid_end_coordinates":
        ~bike["end_lat"].between(-90, 90)
        | ~bike["end_lng"].between(-180, 180),
    "invalid_member_type":
        ~bike["member_casual"].isin(
            ["member", "casual"]
        ),
    "invalid_bike_type":
        ~bike["rideable_type"].isin(
            ["classic_bike", "electric_bike",
             "docked_bike"]
        ),
    "missing_weather_reference":
        ~bike["trip_hour"].isin(
            valid_weather["weather_hour"]
        )
}
# 7. Validate bike data
valid_bike, bike_report = validate_data(
    bike, bike_rules, "bike_trips"
)
# 8. Save quality report
quality_report = {
    "bike_data": bike_report,
    "weather_data": weather_report
}
with open(
    LOGS / "quality_report.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(quality_report, file, indent=4)
print("\n" + "=" * 60)
print("DATA QUALITY COMPLETED SUCCESSFULLY!")
print("Validated data saved in:", SILVER)
print("Rejected data saved in:", QUARANTINE)
print("Quality report saved in:", LOGS)
print("=" * 60)
