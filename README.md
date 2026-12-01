# Airport ETL Pipeline

## Project Overview

This project implements a containerized ETL pipeline that analyzes
medium and large airports by country using the OurAirports dataset.
The pipeline extracts data from two CSV files, cleans and transforms
the records, and saves airport counts by country to an output CSV file.

## Data Source

The data comes from OurAirports:

- https://ourairports.com/data/
- https://github.com/davidmegginson/ourairports-data

The fixed sample includes 500 airport records:
- 200 large airports
- 200 medium airports
- 50 small airports
- 50 heliports

The countries dataset contains 249 records.

The airport sample was created by selecting the first specified
number of records from each airport type. Therefore, the results
represent the sample rather than worldwide airport totals.

OurAirports data is provided as public domain data.

## ETL Process

### Extract
Read airport and country records from the two CSV files.

### Transform
- Reject records with missing or invalid required values.
- Remove duplicate airports based on airport identifiers.
- Filter records to retain medium and large airports.
- Join airport and country records using country codes.
- Calculate airport counts by country.

### Load
Save the transformed results to output/airport_counts.csv.

## Architecture Diagram

![Airport ETL Architecture](assets/architecture.svg)

## Requirements

- Docker
- No external Python dependencies
- No API keys, credentials, or environment variables required

The sample datasets are included in the repository.

## Build the Docker Image

```powershell
docker build -t airport-etl:1.0.0 .
```

## Run the Pipeline

From the project directory in PowerShell:

```powershell
mkdir output -Force
docker run --rm -v "${PWD}/output:/app/output" airport-etl:1.0.0
```

The output directory is mounted from the host so the results
remain available after the container finishes.

## Run Automated Tests

```powershell
docker run --rm airport-etl:1.0.0 python -m unittest discover -s tests -v
```

The five automated tests verify:
1. Extraction
2. Transformation
3. Invalid or missing data handling
4. Loading
5. Complete pipeline execution

## Expected Output

The pipeline generates output/airport_counts.csv with three columns:

| country_code | country_name | airport_count |
| --- | --- | --- |
| AE | United Arab Emirates | 1 |
| AG | Antigua and Barbuda | 1 |
| AQ | Antarctica | 4 |
| AR | Argentina | 3 |
| AU | Australia | 2 |

The complete output contains 57 country summaries representing
400 medium and large airports from the fixed sample.

## Extra Credit: Run Metrics (+5 Points)

The pipeline reports useful execution metrics, including record
counts and elapsed execution time.

Example Docker run:

| Metric | Result |
| --- | --- |
| Airport records read | 500 |
| Country records read | 249 |
| Records rejected | 0 |
| Duplicates removed | 0 |
| Records filtered | 100 |
| Airports retained | 400 |
| Records written | 57 |
| Elapsed time | 0.0778 seconds |

Execution time may vary between runs.

## Credits

Data provided by OurAirports.
OpenAI ChatGPT assisted with code development, testing, and documentation.

## License

See LICENSE for the source code license.

## Extra Credit: GitHub Container Registry (+5 Points)

The Docker image is publicly available on GitHub Container Registry.

Image: ghcr.io/akale07/airport-etl:1.0.0

Run the published image without building locally:

    mkdir output -Force
    docker run --rm --pull always -v "${PWD}/output:/app/output" ghcr.io/akale07/airport-etl:1.0.0

The image was successfully tested after logging out of GHCR.
The pipeline processed 500 airport records, retained 400 airports,
and generated 57 country summaries in 0.0231 seconds.

The output CSV was successfully saved to the mounted host directory.

## Extra Credit: AWS EC2 Cloud Execution (+5 Points)

The published Docker image was successfully executed on an AWS EC2
t3.micro instance running Amazon Linux 2023 on December 1, 2026.

Docker was installed and started using:

    sudo dnf install -y docker
    sudo systemctl start docker

The pipeline was executed using:

    mkdir -p output
    sudo docker run --rm --pull always -v "$PWD/output:/app/output" ghcr.io/akale07/airport-etl:1.0.0

### Cloud Execution Results

| Metric | Result |
| --- | --- |
| Airport records read | 500 |
| Country records read | 249 |
| Records rejected | 0 |
| Duplicates removed | 0 |
| Records filtered | 100 |
| Airports retained | 400 |
| Records written | 57 |
| Elapsed time | 0.0114 seconds |
| Output file size | 982 bytes |

### Evidence

- [EC2 execution log](results/ec2-run.txt)
- [EC2 generated output](results/ec2-airport-counts.csv)

The SHA256 hash of the cloud-generated CSV matches the local
and GHCR-generated output files, demonstrating reproducibility
across all three execution environments.

The EC2 instance was terminated after successful execution
and retrieval of the evidence.

## Extra Credit Summary

| Extra Credit Option | Points Requested |
| --- | --- |
| Useful run metrics | 5 |
| GitHub Container Registry | 5 |
| Successful cloud execution | 5 |
| Total | 15 |

