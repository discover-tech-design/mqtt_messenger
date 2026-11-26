"""Subscribe to LED 0 messages from the local MQTT broker."""

from pymosquitto import Mosquitto
from pymosquitto.client import MQTTMessage
from pymosquitto.constants import ConnackCode

BROKER_HOST = "10.0.2.15"
BROKER_PORT = 1883
# TODO 2: implement here subscription for boardcast message "broadcast/led0/#"
TOPIC = "devuser/led0/#"


def on_connect(client: Mosquitto, userdata: object, result: ConnackCode) -> None:
    if result == ConnackCode.ACCEPTED:
        print(f"Connected; subscribing to {TOPIC}")
        client.subscribe(TOPIC)
    else:
        print(f"Broker rejected the connection: {result.name}")


def on_message(client: Mosquitto, userdata: object, message: MQTTMessage) -> None:
    payload = message.payload.decode("utf-8", errors="replace")
    print(f"{message.topic}: {payload}")
  
    # TODO implement here the serial communication toward the embedded device.
    

def main() -> None:
    client = Mosquitto(client_id="led0-subscriber")
    client.on_connect = on_connect
    client.on_message = on_message

    try:
        client.connect(BROKER_HOST, BROKER_PORT)
        print(f"Listening on {BROKER_HOST}:{BROKER_PORT} for {TOPIC}")
        client.loop_forever()
    except KeyboardInterrupt:
        print("\nStopping MQTT client")
        client.disconnect(strict=False)


if __name__ == "__main__":
    main()