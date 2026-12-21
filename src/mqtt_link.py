"""Everything about MQTT on the computer side (uses paho-mqtt)."""
import time

import paho.mqtt.client as mqtt


def make_client(client_id, user, password):
    """Create an MQTT client that uses TLS (port 8883) and a user name."""
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=client_id)
    client.username_pw_set(user, password)
    client.tls_set()          # use the normal certificates of this computer
    return client


def connect_with_retry(client, host, port, wait=1, tries=5):
    """Connect to the broker. If it fails, wait and try again.

    This function calls ITSELF (recursion) and the waiting time doubles
    each time (retry backoff): 1 s, 2 s, 4 s, ...
    Stop condition: connected, or tries == 0.
    """
    if tries == 0:
        return False
    try:
        client.connect(host, port, keepalive=60)
        return True
    except OSError as error:
        print("Connect failed (" + str(error) + "). Wait", wait, "s...")
        time.sleep(wait)
        return connect_with_retry(client, host, port, wait * 2, tries - 1)


def listen(config, how_many, max_seconds=60):
    """Listen to the data topic and return a list of (time, text) pairs.

    The time is written down when each message arrives.
    Stops when we have how_many messages or max_seconds have passed.
    """
    messages = []

    def on_connect(client, userdata, flags, reason_code, properties):
        """Subscribe again every time we (re)connect."""
        client.subscribe(config.TOPIC_DATA, qos=0)

    def on_message(client, userdata, msg):
        """Save the arrival time and the text of each message."""
        text = msg.payload.decode("utf-8", errors="replace")
        messages.append((time.strftime("%Y-%m-%d %H:%M:%S"), text))

    client = make_client(config.CLIENT_ID, config.MQTT_USER, config.MQTT_PASS)
    client.on_connect = on_connect
    client.on_message = on_message
    if not connect_with_retry(client, config.MQTT_BROKER, config.MQTT_PORT):
        print("Cannot reach the broker.")
        return messages
    client.loop_start()
    start = time.time()
    while len(messages) < how_many and time.time() - start < max_seconds:
        time.sleep(0.5)
    client.loop_stop()
    client.disconnect()
    return messages


def send_command(config, text):
    """Publish one command (QoS 1) to the cmd topic. Returns True if sent."""
    client = make_client(config.CLIENT_ID, config.MQTT_USER, config.MQTT_PASS)
    if not connect_with_retry(client, config.MQTT_BROKER, config.MQTT_PORT):
        print("Cannot reach the broker.")
        return False
    client.loop_start()
    info = client.publish(config.TOPIC_CMD, text, qos=1, retain=False)
    info.wait_for_publish(timeout=10)
    client.loop_stop()
    client.disconnect()
    return info.is_published()
