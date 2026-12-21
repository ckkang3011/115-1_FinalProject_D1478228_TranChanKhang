"""Functions that handle ONE message from the water dispenser.

This file does not use the network or files, so it is easy to test.
"""
import json

# Keys that every message from the ESP32 must have
REQUIRED_KEYS = ("sid", "status", "cups", "distance", "temp", "hum")

# Thresholds used for warnings
MAX_TEMP = 35.0       # degrees Celsius, the room is too hot
MAX_HUM = 80.0        # percent, the air is too wet
MIN_DISTANCE = 3.0    # cm, something is blocking the ultrasonic sensor


def parse_message(text):
    """Turn a JSON string from the ESP32 into a dict.

    Returns None if the text is not valid JSON or a key is missing.
    """
    try:
        data = json.loads(text)
    except (ValueError, TypeError):
        return None
    if not isinstance(data, dict):
        return None
    for key in REQUIRED_KEYS:
        if key not in data:
            return None
    return data


def clean_number(value, low, high):
    """Return value as a float if it is a number between low and high.

    Otherwise return None (for example when the sensor sent null).
    """
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if value < low or value > high:
        return None
    return float(value)


def make_record(data, time_text):
    """Build one flat record (a dict) that is ready to save in a csv file."""
    cups = clean_number(data["cups"], 0, 100000)
    return {
        "time": time_text,
        "status": str(data["status"]),
        "cups": int(cups) if cups is not None else None,
        "distance": clean_number(data["distance"], 0, 400),
        "temp": clean_number(data["temp"], -20, 80),
        "hum": clean_number(data["hum"], 0, 100),
    }


def check_alerts(record):
    """Return a list of warning texts for one record (empty list = all OK)."""
    alerts = []
    if record["temp"] is None or record["hum"] is None:
        alerts.append("DHT sensor read failed")
    else:
        if record["temp"] > MAX_TEMP:
            alerts.append("Temperature is high")
        if record["hum"] > MAX_HUM:
            alerts.append("Humidity is high")
    if record["distance"] is None:
        alerts.append("Ultrasonic sensor read failed")
    elif record["distance"] < MIN_DISTANCE:
        alerts.append("Something is very close to the sensor")
    return alerts


def average(values):
    """Average of a list of numbers. None values are ignored.

    Returns None when there is nothing to average.
    """
    numbers = [v for v in values if v is not None]
    if len(numbers) == 0:
        return None
    return sum(numbers) / len(numbers)


def summarize(records):
    """Make statistics from a list of records.

    Returns a dict with the count, average / max / min temperature,
    average humidity and the biggest cup counter.
    """
    temps = [r["temp"] for r in records if r["temp"] is not None]
    hums = [r["hum"] for r in records if r["hum"] is not None]
    cups = [r["cups"] for r in records if r["cups"] is not None]
    return {
        "count": len(records),
        "avg_temp": average(temps),
        "max_temp": max(temps) if temps else None,
        "min_temp": min(temps) if temps else None,
        "avg_hum": average(hums),
        "total_cups": max(cups) if cups else 0,
    }


def flatten(data, prefix=""):
    """Make a nested dict flat. This function calls ITSELF (recursion).

    Example: {"a": {"b": 1}} becomes {"a_b": 1}.
    Stop condition: when a value is not a dict, we just save it.
    """
    flat = {}
    for key, value in data.items():
        name = prefix + key
        if isinstance(value, dict):
            flat.update(flatten(value, name + "_"))   # call itself
        else:
            flat[name] = value
    return flat
