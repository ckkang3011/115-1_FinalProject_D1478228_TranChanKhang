"""Save and load sensor records (csv) and the summary (json)."""
import csv
import json
import os

FIELDS = ["time", "status", "cups", "distance", "temp", "hum"]


def save_record(path, record):
    """Append one record to a csv file. The header is written for a new file.

    Returns True if saved, False if the file could not be written.
    """
    try:
        is_new = not os.path.exists(path)
        with open(path, "a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            if is_new:
                writer.writeheader()
            writer.writerow(record)
        return True
    except OSError as error:
        print("Cannot write", os.path.basename(path), "->", error.strerror)
        return False


def to_number(text):
    """Convert text from csv to a float. Empty text becomes None."""
    if text is None or text == "":
        return None
    try:
        return float(text)
    except ValueError:
        return None


def load_records(path):
    """Read all records from a csv file. A missing file gives an empty list.

    Bad rows are skipped, so one broken line never stops the program.
    """
    records = []
    try:
        with open(path, "r", newline="", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                cups = to_number(row.get("cups"))
                records.append({
                    "time": row.get("time", ""),
                    "status": row.get("status", ""),
                    "cups": int(cups) if cups is not None else None,
                    "distance": to_number(row.get("distance")),
                    "temp": to_number(row.get("temp")),
                    "hum": to_number(row.get("hum")),
                })
    except FileNotFoundError:
        print("No log file yet:", os.path.basename(path))
    except (OSError, csv.Error) as error:
        print("Cannot read", os.path.basename(path), "->", error)
    return records


def save_summary(path, summary):
    """Write the summary dict to a json file. Returns True or False."""
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(summary, file, indent=2)
        return True
    except OSError as error:
        print("Cannot write", os.path.basename(path), "->", error.strerror)
        return False
