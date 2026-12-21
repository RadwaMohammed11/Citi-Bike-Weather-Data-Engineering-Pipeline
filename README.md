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

## Gold Layer - Data Integration and Aggregation

### 1. Data Integration

The Gold layer integrates validated Citi Bike trip data and weather data from the Silver layer to produce analytics-ready datasets.

The integration process includes:

- Loading validated bike trips and weather datasets.
- Joining bike trips with weather records using hourly timestamps.
- Creating time-based features for analysis.
- Generating hourly and daily aggregated datasets.
- Saving analytics-ready datasets in Parquet format.
- Generating a JSON integration report.

### 2. Integration Results

| Metric | Result |
|---|---:|
| Bike input records | 1,881,631 |
| Weather input records | 744 |
| Integrated records | 1,881,631 |
| Unmatched records | 0 |
| Match rate | 100% |
| Hourly analytics records | 744 |
| Daily analytics records | 31 |

All validated bike trips were successfully matched with weather records.

### 3. Output Files

Gold Layer:

- `data/gold/bike_weather_integrated.parquet`
- `data/gold/hourly_analytics.parquet`
- `data/gold/daily_analytics.parquet`

Reports:

- `logs/gold_report.json`

### 4. How to Run

Run the Gold layer pipeline after completing the data cleaning and quality validation pipelines:

```bash
python src/gold.py
```

The large integrated Parquet file is managed using Git LFS.

The Gold layer provides analytics-ready datasets for studying the relationship between weather conditions and Citi Bike usage patterns.

