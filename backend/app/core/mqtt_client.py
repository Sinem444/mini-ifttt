import os

import paho.mqtt.client as mqtt


def start_mqtt():
    client = mqtt.Client()
    host = os.getenv("MQTT_BROKER_HOST", "127.0.0.1")
    port = int(os.getenv("MQTT_BROKER_PORT", "1883"))
    client.connect(host, port, 60)
    client.loop_start()
    print("--- MQTT İstemcisi Başlatıldı ---")
    return client
