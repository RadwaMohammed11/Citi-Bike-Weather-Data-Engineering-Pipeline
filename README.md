# Citi-Bike-Weather-Data-Engineering-Pipeline
Building an automated data pipeline to collect, clean, integrate, and store NYC Citi Bike trip data and weather data to analyze the relationship between weather conditions and bike usage patterns



## Member 2 - Data Cleaning and Data Quality

### 1. Data Cleaning

The data cleaning pipeline processes raw Citi Bike trip data and weather data from the Bronze layer and stores the cleaned datasets in the Silver layer.

Cleaning operations include:

- Removing duplicate records.
- Handling missing values.
- Standardizing column names and data types.
- Converting timestamps into datetime format.
- Calculating trip duration in minutes.
- Creating hourly timestamps for data integration.
- Standardizing weather variables.
- Saving cleaned datasets in Parquet format.
- Generating a JSON cleaning report.

### 2. Data Quality Validation

The data quality pipeline validates the cleaned datasets using the following checks:

- Missing required values.
- Duplicate ride IDs.
- Invalid trip durations.
- Invalid geographical coordinates.
- Invalid membership and bike types.
- Missing weather references.
- Duplicate weather timestamps.
- Invalid temperature, humidity, precipitation, and wind speed.

Records that fail validation are stored in the Quarantine layer, while valid records are stored in the Silver layer.

### 3. Data Quality Results

| Metric | Bike Trips | Weather |
|---|---:|---:|
| Total records | 1,888,085 | 744 |
| Valid records | 1,881,631 | 744 |
| Quarantined records | 6,454 | 0 |
| Quality score | 99.66% | 100% |

The validation identified 410 bike trips without matching weather records because their trip timestamps fall outside the available January 2024 weather coverage.

### 4. Output Files

Silver Layer:

- data/silver/bike_trips_clean.parquet
- data/silver/weather_clean.parquet
- data/silver/bike_trips_validated.parquet
- data/silver/weather_validated.parquet

Quarantine Layer:

- data/quarantine/bike_trips_quarantine.parquet
- data/quarantine/weather_quarantine.parquet

Reports:

- logs/cleaning_report.json
- logs/quality_report.json

### 5. How to Run

Install the required dependencies:

```bash
pip install pandas pyarrow
```

Run the data cleaning pipeline:

```bash
python src/clean.py
```

Run the data quality pipeline:

```bash
python src/quality.py
```

Large Parquet files are managed using Git LFS.
