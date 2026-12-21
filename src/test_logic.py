"""Simple automatic tests for the important functions (uses assert).

Run:  uv run src/test_logic.py
The values below are typed by hand to check the functions.
They are NOT measurements from the real device.
"""
import os
import tempfile

import sensor_data
import storage


def test_parse_message():
    good = '{"sid":"D1","status":"ready","cups":1,"distance":14.6,"temp":25,"hum":59}'
    assert sensor_data.parse_message(good)["cups"] == 1
    assert sensor_data.parse_message("not json") is None
    assert sensor_data.parse_message('{"sid":"D1"}') is None      # keys missing
    assert sensor_data.parse_message(None) is None
    assert sensor_data.parse_message("[1, 2]") is None            # not a dict


def test_make_record_with_null_sensor():
    data = {"sid": "D1", "status": "ready", "cups": 2,
            "distance": 14.6, "temp": None, "hum": None}
    record = sensor_data.make_record(data, "2026-12-21 10:00:00")
    assert record["temp"] is None and record["cups"] == 2
    assert "DHT sensor read failed" in sensor_data.check_alerts(record)


def test_alerts():
    hot = {"temp": 40.0, "hum": 90.0, "distance": 10.0}
    alerts = sensor_data.check_alerts(hot)
    assert "Temperature is high" in alerts and "Humidity is high" in alerts
    normal = {"temp": 25.0, "hum": 59.0, "distance": 14.6}
    assert sensor_data.check_alerts(normal) == []


def test_average_and_summarize():
    assert sensor_data.average([]) is None
    assert sensor_data.average([None, 2, 4]) == 3
    records = [
        {"temp": 20.0, "hum": 50.0, "cups": 1},
        {"temp": 30.0, "hum": None, "cups": 3},
    ]
    summary = sensor_data.summarize(records)
    assert summary["avg_temp"] == 25.0
    assert summary["max_temp"] == 30.0 and summary["min_temp"] == 20.0
    assert summary["avg_hum"] == 50.0 and summary["total_cups"] == 3
    assert sensor_data.summarize([])["total_cups"] == 0


def test_flatten_recursion():
    nested = {"a": 1, "b": {"c": 2, "d": {"e": 3}}}
    assert sensor_data.flatten(nested) == {"a": 1, "b_c": 2, "b_d_e": 3}
    assert sensor_data.flatten({}) == {}


def test_storage_round_trip():
    folder = tempfile.mkdtemp()
    path = os.path.join(folder, "log.csv")
    record = {"time": "t", "status": "done", "cups": 1,
              "distance": 9.5, "temp": None, "hum": 59.0}
    assert storage.save_record(path, record) is True
    loaded = storage.load_records(path)
    assert len(loaded) == 1 and loaded[0]["temp"] is None and loaded[0]["hum"] == 59.0
    assert storage.load_records(os.path.join(folder, "missing.csv")) == []
    assert storage.save_record(os.path.join(folder, "no_folder", "x.csv"), record) is False


if __name__ == "__main__":
    tests = [name for name in dir() if name.startswith("test_")]
    for name in tests:
        globals()[name]()
        print("OK  ", name)
    print(len(tests), "tests passed")
