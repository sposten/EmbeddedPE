#!/usr/bin/env python3
"""Greenhouse alert service: watch MQTT, raise and clear alerts, publish them back.

Subscribes to greenhouse/+/+, keeps the latest value of each reading, and publishes alert
messages to greenhouse/alerts/<name> (retained, one per rule) when a rule trips or clears.
A real deployment would also send a phone notification (ntfy, email, Home Assistant).

    uv run --with paho-mqtt python alerts.py --host localhost
Pro Enough Guide to Embedded Electronics, Section 30.
"""
import argparse
import json
import os
import time

import paho.mqtt.client as mqtt

# rule name -> (topic, JSON field, test, message)
RULES = {
    "too_hot": ("greenhouse/climate-1/climate", "t", lambda v: v > 35.0, "Air above 35 C"),
    "too_cold": ("greenhouse/climate-1/climate", "t", lambda v: v < 4.0, "Frost risk: air below 4 C"),
    "soil_dry": ("greenhouse/soil-1/soil", "moisture", lambda v: v < 20.0, "Soil below 20 % moisture"),
}
STALE_AFTER_S = 15 * 60          # a node silent for 15 minutes is an alert too

latest: dict[str, tuple[float, dict]] = {}   # topic -> (time received, payload)
active: set[str] = set()


def publish_alert(client: mqtt.Client, name: str, on: bool, text: str) -> None:
    if on == (name in active):
        return                                   # no change: don't spam
    (active.add if on else active.discard)(name)
    msg = {"alert": name, "active": on, "text": text, "ts": int(time.time())}
    client.publish(f"greenhouse/alerts/{name}", json.dumps(msg), qos=1, retain=True)
    print(("RAISE " if on else "CLEAR ") + name + ": " + text, flush=True)


def evaluate(client: mqtt.Client) -> None:
    now = time.time()
    for name, (topic, field, test, text) in RULES.items():
        if topic not in latest:
            continue
        received, payload = latest[topic]
        value = payload.get(field)
        if isinstance(value, (int, float)):
            publish_alert(client, name, test(value), f"{text} (now {value})")
        stale_name = "stale_" + topic.replace("/", "_")
        publish_alert(client, stale_name, now - received > STALE_AFTER_S,
                      f"No data on {topic} for {STALE_AFTER_S // 60} min")


def on_connect(client, userdata, flags, reason_code, properties):
    print("connected:", reason_code, flush=True)
    client.subscribe("greenhouse/+/+")          # node/kind


def on_message(client, userdata, msg):
    if msg.topic.startswith("greenhouse/alerts/"):
        return                                   # ignore our own published alerts
    try:
        payload = json.loads(msg.payload)
    except ValueError:
        return                                   # status strings like "online" are not JSON
    if isinstance(payload, dict):
        latest[msg.topic] = (time.time(), payload)
        evaluate(client)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="localhost")
    ap.add_argument("--port", type=int, default=1883)
    ap.add_argument("--run-for", type=float, default=0, help="seconds (0 = forever)")
    args = ap.parse_args()

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="greenhouse-alerts")
    user, password = os.environ.get("MQTT_USER"), os.environ.get("MQTT_PASSWORD")
    if user:
        client.username_pw_set(user, password)   # secrets from the environment, not the code
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(args.host, args.port, keepalive=60)
    client.loop_start()
    start = time.time()
    try:
        while not args.run_for or time.time() - start < args.run_for:
            time.sleep(30 if not args.run_for else 0.2)
            evaluate(client)                     # catches stale nodes even with no traffic
    finally:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
