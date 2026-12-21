# D1478228 - Smart touchless water dispenser (ESP32, MicroPython)
# Put a cup under the sensor -> the pump runs for a few seconds -> done.
# The ESP32 also sends data by MQTT and listens to commands.
import network, time, json, dht
from machine import Pin, PWM, time_pulse_us
from umqtt.simple import MQTTClient
import wifi_config as cfg          # secrets live in wifi_config.py (not on GitHub)

STUDENT_ID = "D1478228"
# The broker only accepts a topic that starts with our own client id.
TOPIC_DATA = (STUDENT_ID + "/aita/esp32/water/data").encode()
TOPIC_STATUS = (STUDENT_ID + "/aita/esp32/water/status").encode()
# Commands may come from Node-RED or from the PC program (each has its own client id)
COMMAND_TOPICS = [
    (STUDENT_ID + "-nr/aita/esp32/water/cmd").encode(),
    (STUDENT_ID + "-pc/aita/esp32/water/cmd").encode(),
]

POUR_SECONDS = 3        # how long the pump runs
VOLUME = 1015           # 512 = loudest, 1015 = very quiet, 1023 = silent
DHT_PIN = 4             # DHT11 data pin
REPORT_MS = 5000        # send data every 5 seconds while waiting
RETRY_MS = 15000        # wait this long before trying the broker again

# ---- pins (hardware is NOT changed) ----
red, green, blue = Pin(16, Pin.OUT), Pin(17, Pin.OUT), Pin(5, Pin.OUT)
trig, echo = Pin(18, Pin.OUT), Pin(19, Pin.IN)
relay = Pin(26, Pin.OUT, value=0)      # relay is active-high, the pump starts OFF
Pin(25, Pin.OUT, value=1)              # passive buzzer: idle level is HIGH
sensor = dht.DHT11(Pin(DHT_PIN))

# ---- state ----
client = None           # MQTT client (None = not connected)
last_try = None         # time of the last connection try
cups = 0                # how many cups were poured
temp, hum = None, None  # last DHT values (None = read failed)
last_dht = None
muted = False           # True = the buzzer is silent


def color(r, g, b):
    """Set the RGB LED. 1 = on, 0 = off for each color."""
    red.value(r)
    green.value(g)
    blue.value(b)


def beep(notes):
    """Play a list of notes (frequencies in Hz) unless muted."""
    if muted:
        return
    for freq in notes:
        buzzer = PWM(Pin(25), freq=freq, duty=VOLUME)
        time.sleep_ms(70)
        buzzer.deinit()
        Pin(25, Pin.OUT, value=1)
        time.sleep_ms(30)


def measure_distance():
    """Distance in cm from the ultrasonic sensor (median of 3 readings).

    Returns None if there was no echo.
    """
    values = []
    for _ in range(3):
        trig.value(0)
        time.sleep_us(2)
        trig.value(1)
        time.sleep_us(10)
        trig.value(0)
        pulse = time_pulse_us(echo, 1, 30000)
        if pulse > 0:
            values.append(pulse * 0.0343 / 2)
        time.sleep_ms(40)
    if not values:
        return None
    values.sort()
    return round(values[len(values) // 2], 1)


def read_dht():
    """Read temperature and humidity (at most once every 2.5 s).

    If the sensor fails, the old values stay and we print the error.
    """
    global temp, hum, last_dht
    now = time.ticks_ms()
    if last_dht is not None and time.ticks_diff(now, last_dht) < 2500:
        return
    last_dht = now
    try:
        sensor.measure()
        temp, hum = sensor.temperature(), sensor.humidity()
    except Exception as error:
        temp, hum = None, None
        print("DHT error:", error)


def connect_wifi():
    """Connect to Wi-Fi. Waits up to 20 seconds. Returns True or False."""
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.config(txpower=2)
    if not wlan.isconnected():
        wlan.connect(cfg.WIFI_SSID, cfg.WIFI_PASS)
        for _ in range(20):
            if wlan.isconnected():
                break
            print("Connecting to Wi-Fi...")
            time.sleep(1)
    print("Wi-Fi:", wlan.isconnected())
    return wlan.isconnected()


def on_command(topic, message):
    """Runs when a command arrives: mute, unmute or led_test.

    The pump can NOT be started from here (safety).
    """
    global muted
    text = message.decode().strip().lower()
    print("Command:", text)
    if text == "mute":
        muted = True
    elif text == "unmute":
        muted = False
    elif text == "led_test":
        old = (red.value(), green.value(), blue.value())
        for led in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0)):
            color(*led)
            time.sleep_ms(300)
        color(*old)                     # go back to the color shown before the test


def connect_mqtt():
    """Connect to the broker with a last will, then subscribe to the commands.

    Raises an error if something fails (the caller handles it).
    """
    global client
    new_client = MQTTClient(STUDENT_ID.encode(), cfg.MQTT_BROKER, port=cfg.MQTT_PORT,
                            user=cfg.MQTT_USER, password=cfg.MQTT_PASS,
                            keepalive=60, ssl=True)
    # Last will: if we vanish, the broker publishes "offline" for us (retained)
    new_client.set_last_will(TOPIC_STATUS, b"offline", retain=True, qos=1)
    new_client.set_callback(on_command)
    new_client.connect()
    for topic in COMMAND_TOPICS:
        new_client.subscribe(topic, 1)
    new_client.publish(TOPIC_STATUS, b"online", retain=True, qos=1)
    client = new_client
    print("MQTT connected")


def check_commands():
    """Look for new commands. If the connection is broken, forget the client."""
    global client
    if client is None:
        return
    try:
        client.check_msg()
    except Exception as error:
        print("MQTT error:", error)
        client = None


def send_data(status, distance):
    """Send one JSON message. Never stops the dispenser if the network is bad."""
    global client, last_try
    read_dht()
    if client is None:
        now = time.ticks_ms()
        if last_try is not None and time.ticks_diff(now, last_try) < RETRY_MS:
            return                                   # do not try too often
        last_try = now
        try:
            if not network.WLAN(network.STA_IF).isconnected():
                connect_wifi()                       # Wi-Fi dropped: reconnect
            connect_mqtt()
        except Exception as error:
            print("Cannot connect to broker:", error)
            client = None
            return
    message = json.dumps({"sid": STUDENT_ID, "status": status, "cups": cups,
                          "distance": distance, "temp": temp, "hum": hum})
    try:
        client.publish(TOPIC_DATA, message.encode(), qos=0)
        print("Sent:", message)
    except Exception as error:
        print("MQTT error:", error)
        client = None


def calibrate():
    """Measure the empty distance (no cup). Returns the median of 8 readings."""
    print("Calibrating, keep the sensor clear...")
    values = []
    while len(values) < 8:
        distance = measure_distance()
        if distance is not None:
            values.append(distance)
        time.sleep_ms(200)
    values.sort()
    print("No cup:", values[4], "cm. Ready!")
    return values[4]


def wait_for_cup(base):
    """Wait until a cup stays under the sensor for 4 readings in a row.

    Returns the last distance. Reports "ready" every 5 seconds.
    """
    color(0, 1, 0)
    send_data("ready", base)
    count, t = 0, time.ticks_ms()
    distance = base
    while count < 4:
        distance = measure_distance()
        count = count + 1 if (distance is not None and distance < base - 3) else 0
        if time.ticks_diff(time.ticks_ms(), t) > REPORT_MS:
            send_data("ready", distance)
            t = time.ticks_ms()
        check_commands()
        time.sleep_ms(150)
    return distance


def pour(base, distance):
    """Run the pump for POUR_SECONDS. Stop early if the cup is taken away.

    Returns True if the pouring finished, False if the cup was removed.
    """
    global cups
    send_data("pouring", distance)
    color(0, 0, 1)
    relay.value(1)
    start, gone = time.ticks_ms(), 0
    while time.ticks_diff(time.ticks_ms(), start) < POUR_SECONDS * 1000 and gone < 3:
        distance = measure_distance()
        gone = gone + 1 if (distance is None or distance > base - 2) else 0
    relay.value(0)                      # the pump is always switched off here
    if gone >= 3:
        color(1, 0, 0)
        beep([500, 500])
        send_data("cup removed", distance)
        return False
    cups += 1
    color(0, 1, 0)
    beep([1000, 1500])
    send_data("done", distance)
    return True


def wait_cup_removed(base):
    """Wait until the cup is taken away (4 readings in a row)."""
    count, t = 0, time.ticks_ms()
    while count < 4:
        distance = measure_distance()
        count = count + 1 if (distance is None or distance > base - 2) else 0
        if time.ticks_diff(time.ticks_ms(), t) > REPORT_MS:
            send_data("remove cup", distance)
            t = time.ticks_ms()
        check_commands()
        time.sleep_ms(150)


def main():
    """Start-up, then repeat: wait for a cup -> pour -> wait until it is removed."""
    color(1, 0, 1)                      # purple = starting
    time.sleep(2)
    connect_wifi()                      # the dispenser also works without Wi-Fi
    base = calibrate()
    beep([1200])
    while True:
        distance = wait_for_cup(base)
        pour(base, distance)
        wait_cup_removed(base)


if __name__ == "__main__":
    try:
        main()
    finally:
        relay.value(0)                  # whatever happens, the pump is OFF
        color(0, 0, 0)
