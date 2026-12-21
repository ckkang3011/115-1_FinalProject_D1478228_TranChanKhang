"""Computer side of the smart touchless water dispenser.

A small menu (CLI):
  1) Listen to the device and save the data in data/log.csv
  2) Show statistics from the saved data
  3) Send a command to the device (mute / unmute / led_test)
  0) Quit

Run:  uv run src/main.py
"""
import os
import time

import sensor_data
import storage

LOG_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "log.csv")
SUMMARY_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "summary.json")
COMMANDS = ["mute", "unmute", "led_test"]

try:
    import pc_config as config
except ImportError:
    config = None      # the program still starts, option 2 works without it


def ask_int(question, low, high):
    """Ask the user for a whole number between low and high (asks again if wrong)."""
    while True:
        text = input(question)
        try:
            number = int(text)
        except ValueError:
            print("Please type a whole number.")
            continue
        if low <= number <= high:
            return number
        print("The number must be from", low, "to", high)


def show_value(label, value, unit):
    """Print one value with 1 decimal place, or 'no data' when it is None."""
    if value is None:
        print(f"  {label}: no data")
    else:
        print(f"  {label}: {value:.1f} {unit}")


def do_listen():
    """Menu 1: listen to MQTT, check each message, save it and show warnings."""
    if config is None:
        print("Copy src/pc_config.example.py to src/pc_config.py and fill it in.")
        return
    how_many = ask_int("How many messages to save (1-100)? ", 1, 100)
    print("Listening... (up to 60 seconds)")
    from mqtt_link import listen          # imported here: paho is only needed now
    texts = listen(config, how_many)
    saved = 0
    for text in texts:                    # loop over the batch of messages
        data = sensor_data.parse_message(text)
        if data is None:
            print("Skip a bad message:", text[:60])
            continue
        record = sensor_data.make_record(data, time.strftime("%Y-%m-%d %H:%M:%S"))
        for alert in sensor_data.check_alerts(record):
            print("  WARNING:", alert)
        if storage.save_record(LOG_FILE, record):
            saved += 1
    print(f"Received {len(texts)} message(s), saved {saved}.")


def do_stats():
    """Menu 2: read the csv file, make statistics, show and save them."""
    records = storage.load_records(LOG_FILE)
    if len(records) == 0:
        print("No data yet. Use option 1 first.")
        return
    summary = sensor_data.summarize(records)
    print("Statistics of", summary["count"], "record(s):")
    show_value("average temperature", summary["avg_temp"], "C")
    show_value("max temperature", summary["max_temp"], "C")
    show_value("min temperature", summary["min_temp"], "C")
    show_value("average humidity", summary["avg_hum"], "%")
    print("  cups poured:", summary["total_cups"])
    if storage.save_summary(SUMMARY_FILE, summary):
        print("Summary saved in data/summary.json")


def do_command():
    """Menu 3: send a command to the ESP32 through MQTT."""
    if config is None:
        print("Copy src/pc_config.example.py to src/pc_config.py and fill it in.")
        return
    for number, name in enumerate(COMMANDS, start=1):
        print(f"  {number}) {name}")
    choice = ask_int("Which command? ", 1, len(COMMANDS))
    from mqtt_link import send_command
    if send_command(config, COMMANDS[choice - 1]):
        print("Command sent.")
    else:
        print("Command NOT sent.")


def main():
    """Show the menu again and again until the user chooses 0."""
    while True:
        print("\n=== Smart water dispenser (D1478228) ===")
        print("1) Listen and save data")
        print("2) Show statistics")
        print("3) Send a command")
        print("0) Quit")
        choice = ask_int("Choose: ", 0, 3)
        try:
            if choice == 1:
                do_listen()
            elif choice == 2:
                do_stats()
            elif choice == 3:
                do_command()
            else:
                print("Bye!")
                return
        except Exception as error:          # the menu must never crash
            print("Something went wrong:", error)


if __name__ == "__main__":
    main()
