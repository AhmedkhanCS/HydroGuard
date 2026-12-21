import argparse
from .ingest import read_battledim_csv

def main():
    parser = argparse.ArgumentParser(description="Inspect normalized BattLeDIM telemetry")
    parser.add_argument("csv", help="CSV with timestamp,sensor_id,value,unit columns")
    args = parser.parse_args()
    rows = read_battledim_csv(args.csv)
    print(f"Loaded {len(rows)} readings from {args.csv}")
    if rows:
        print(f"Sensors: {len({row['sensor_id'] for row in rows})}")

if __name__ == "__main__":
    main()
