"""Private lab only. Pass broker IPv4 and optionally --sample."""
import getpass
import sys
import paho.mqtt.client as mqtt


def connect(client, userdata, flags, reason, properties):
    if reason.is_failure:
        raise SystemExit(f"Connection refused: {reason}")
    if sample:
        client.publish("lab/rack1/temp", '{"ok":true,"tempC":22.50}',
                       qos=1, retain=False)
    else:
        client.subscribe("lab/rack1/#")
        print("Listening on lab/rack1/#", flush=True)


def display(client, userdata, msg):
    print(msg.topic, msg.payload.decode("utf-8", "replace"), flush=True)


def sent(client, userdata, mid, reason, properties):
    print("Sample acknowledged", flush=True)
    client.disconnect()


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit("python watch.py BROKER_IP [--sample]")
    sample = sys.argv[2:] == ["--sample"]
    user = "probe" if sample else "observer"
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.username_pw_set(user, getpass.getpass(user + " password: "))
    client.on_connect = connect
    client.on_message = display
    if sample:
        client.on_publish = sent
    client.connect(sys.argv[1], 1883, 30)
    try:
        client.loop_forever()
    except KeyboardInterrupt:
        client.disconnect()
