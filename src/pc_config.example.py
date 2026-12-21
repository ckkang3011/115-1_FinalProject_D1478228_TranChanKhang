# Copy this file to pc_config.py and fill in the real values.
# pc_config.py is in .gitignore, so the real password is never uploaded.

MQTT_BROKER = "mqtt.clearsky.idv.tw"
MQTT_PORT = 8883                 # TLS port
MQTT_USER = "your_mqtt_user"
MQTT_PASS = "your_mqtt_password"
CLIENT_ID = "D1234567-pc"        # must be different from the ESP32 client id

TOPIC_DATA = "D1234567/aita/water/data"
TOPIC_STATUS = "D1234567/aita/water/status"
TOPIC_CMD = "D1234567/aita/water/cmd"
