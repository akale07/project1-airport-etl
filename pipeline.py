import csv
import time
from pathlib import Path
from collections import Counter


def extract(file_path):
    """Read a CSV file and return its records."""
    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def transform(airports, countries):
    """Clean, filter, join, and summarize airport records."""
    country_lookup = {
        country["code"]: country["name"]
        for country in countries
    }

    seen = set()
    counts = Counter()
    rejected = 0
    filtered = 0
    duplicates = 0

    for airport in airports:
        ident = airport.get("ident")
        country_code = airport.get("iso_country")
        airport_type = airport.get("type")

        # Reject invalid or missing data
        if not ident or country_code not in country_lookup or not airport_type:
            rejected += 1
            continue

        # Remove duplicate airports
        if ident in seen:
            duplicates += 1
            continue

        seen.add(ident)

        # Keep only medium and large airports
        if airport_type not in ("medium_airport", "large_airport"):
            filtered += 1
            continue

        # Join country data and count airports
        country_name = country_lookup[country_code]
        counts[(country_code, country_name)] += 1

    # Create summary records
    summary = [
        {
            "country_code": code,
            "country_name": name,
            "airport_count": count
        }
        for (code, name), count in sorted(counts.items())
    ]

    metrics = {
        "records_read": len(airports),
        "records_rejected": rejected,
        "duplicates_removed": duplicates,
        "records_filtered": filtered,
        "airports_retained": sum(counts.values()),
        "records_written": len(summary)
    }

    return summary, metrics


def load(records, output_path):
    """Save the transformed records to a CSV file."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = ["country_code", "country_name", "airport_count"]

    with open(output_path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)


def main():
    """Run the complete ETL pipeline and report metrics."""
    start_time = time.perf_counter()

    # Extract
    airports = extract("data/airports_sample.csv")
    countries = extract("data/countries.csv")

    # Transform
    summary, metrics = transform(airports, countries)

    # Load
    load(summary, "output/airport_counts.csv")

    # Report run metrics
    elapsed_time = time.perf_counter() - start_time

    print("Airport ETL Pipeline Complete")
    print("-----------------------------")
    print(f"Airport records read: {metrics['records_read']}")
    print(f"Country records read: {len(countries)}")
    print(f"Records rejected: {metrics['records_rejected']}")
    print(f"Duplicates removed: {metrics['duplicates_removed']}")
    print(f"Records filtered: {metrics['records_filtered']}")
    print(f"Airports retained: {metrics['airports_retained']}")
    print(f"Records written: {metrics['records_written']}")
    print(f"Elapsed time: {elapsed_time:.4f} seconds")
    print("Output saved to output/airport_counts.csv")


if __name__ == "__main__":
    main()
