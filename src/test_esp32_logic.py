"""Check the ESP32 logic on the computer with FAKE hardware and a FAKE broker.

Run from the project folder:  uv run src/test_esp32_logic.py
This is NOT a test on the real board. It only checks the rules in esp32/main.py.
"""
import sys, types, time as _t
def mod(name, **kw):
    m = types.ModuleType(name); m.__dict__.update(kw); sys.modules[name] = m; return m
class Pin:
    OUT = 1; IN = 0
    log = []
    def __init__(self, n, mode=None, value=0): self.n = n; self.v = value
    def value(self, v=None):
        if v is None: return self.v
        self.v = v
        if self.n == 26: Pin.log.append(v)
class PWM:
    def __init__(self, *a, **k): pass
    def deinit(self): pass
mod("machine", Pin=Pin, PWM=PWM, time_pulse_us=lambda *a: 580)
class WLAN:
    def __init__(self, *a): pass
    def active(self, *a): pass
    def config(self, **k): pass
    def isconnected(self): return True
mod("network", WLAN=WLAN, STA_IF=0)
class DHT11:
    def __init__(self, p): pass
    def measure(self): raise OSError(116)
mod("dht", DHT11=DHT11)
state = {"fail": True, "sent": [], "subs": [], "will": None}
class MQTTClient:
    def __init__(self, *a, **k): pass
    def set_last_will(self, t, m, retain=False, qos=0): state["will"] = (t, m, retain, qos)
    def set_callback(self, cb): state["cb"] = cb
    def connect(self):
        if state["fail"]: raise OSError("no broker")
    def subscribe(self, t, q=0): state["subs"].append(t)
    def publish(self, t, m, retain=False, qos=0): state["sent"].append((t, m, retain, qos))
    def check_msg(self): pass
mod("umqtt", simple=None); mod("umqtt.simple", MQTTClient=MQTTClient)
mod("wifi_config", WIFI_SSID="x", WIFI_PASS="x", MQTT_BROKER="b", MQTT_PORT=8883, MQTT_USER="u", MQTT_PASS="p")
_t.sleep_ms = lambda ms: None; _t.sleep_us = lambda us: None
_t.ticks_ms = lambda: int(_t.time() * 1000); _t.ticks_diff = lambda a, b: a - b
sys.path.insert(0, "esp32")
import importlib.util
spec = importlib.util.spec_from_file_location("esp32main", "esp32/main.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
ok = []
def check(name, cond): ok.append(cond); print(("PASS " if cond else "FAIL ") + name)

# 1) broker down: send_data must not raise and client stays None
m.send_data("ready", 14.6); check("broker down: no crash, client is None", m.client is None)
# 2) broker up: connect, subscribe 2 cmd topics, will + online retained
state["fail"] = False; m.last_try = None; m.send_data("ready", 14.6)
check("connected: client exists", m.client is not None)
check("subscribed to 2 command topics", len(state["subs"]) == 2 and all(b"water/cmd" in s for s in state["subs"]))
check("last will offline, retained, QoS 1", state["will"] == (m.TOPIC_STATUS, b"offline", True, 1))
check("sent retained 'online'", any(s[0] == m.TOPIC_STATUS and s[1] == b"online" and s[2] for s in state["sent"]))
data = [s for s in state["sent"] if s[0] == m.TOPIC_DATA][-1]
import json; d = json.loads(data[1]); check("JSON has 6 keys, temp is None when DHT fails", set(d) == {"sid","status","cups","distance","temp","hum"} and d["temp"] is None)
# 3) commands
m.on_command(b"t", b"mute"); check("command mute", m.muted is True)
m.on_command(b"t", b"unmute"); check("command unmute", m.muted is False)
m.on_command(b"t", b"start_pump"); check("unknown command does not start the pump", Pin.log == [])
# 4) pour safety: cup removed at once -> relay ends OFF, cups unchanged
m.measure_distance = lambda: 14.6
Pin.log.clear(); res = m.pour(14.6, 5.0)
check("cup removed: stops early, returns False", res is False and m.cups == 0)
check("relay: on then off, last state is OFF", Pin.log and Pin.log[0] == 1 and Pin.log[-1] == 0)
# 5) normal pour (cup stays) with POUR_SECONDS shortened
m.measure_distance = lambda: 5.0; m.POUR_SECONDS = 0.05
Pin.log.clear(); res = m.pour(14.6, 5.0)
check("pour finished: True, cups=1, relay OFF", res is True and m.cups == 1 and Pin.log[-1] == 0)
# 6) connection drops while publishing
class Bad(MQTTClient):
    def publish(self, *a, **k): raise OSError("drop")
m.client = Bad(); m.send_data("ready", 1.0); check("connection lost while sending: no crash, client is None", m.client is None)
print("TOTAL:", sum(ok), "/", len(ok))
