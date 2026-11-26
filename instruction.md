# Lab instructions

## References

- [Environment Setup — picolab - Embedded Systems](https://www.aut.uni-obuda.hu/es/Architecture%20Of%20Embedded%20Systems/setup/#2-download-and-install-picolab)
- [Lab 2 — Task 5 RGB - Embedded Systems](https://www.aut.uni-obuda.hu/es/Architecture%20Of%20Embedded%20Systems/Labs/02-gpio-timers-interrupts/#task-5-rgb-waveform)

## Lab environment

The lab uses a Linux distribution and the `picolab` environment. Topics include
Un Micro and PW watchdog; confirm their exact setup and naming with the lab
instructor.

## Repositories

### Main lab repository

- Repository: [sdat_lab](https://github.com/discover-tech-design/sdat_lab/tree/main)
- Clone:

  ```bash
  git clone https://github.com/discover-tech-design/sdat_lab.git
  ```

### Lab 2 materials

```bash
git clone --depth 1 --branch main \
  https://github.com/gsebik/aoes-labs.git ~/aoes-labs
```

## Set up picolab

Install the base packages:

```bash
sudo apt update
sudo apt install -y git gawk curl
```

Install Visual Studio Code on Ubuntu:

```bash
sudo snap install --classic code
```

If your Ubuntu release provides the Python 3.14 virtual-environment package,
install it with:

```bash
sudo apt install python3.14-venv
```

Clone and install `picolab` and its tools:

```bash
git clone https://github.com/OE-KVK-H2IoT/picolab.git ~/picolab
cd ~/picolab
./picolab install --tools --all --yes
picolab doctor
picolab doctor --fix
```

The Pico SDK is set up as part of the `picolab` installation above. See the
[picolab environment setup guide](https://www.aut.uni-obuda.hu/es/Architecture%20Of%20Embedded%20Systems/setup/#2-download-and-install-picolab)
for details.

## Install and test the Mosquitto MQTT broker

Install Mosquitto and its command-line clients:

```bash
sudo apt update
sudo apt install -y mosquitto mosquitto-clients net-tools
```

Check the network interfaces and note the IP address of the bridge adapter
(shown as `enp0s3` in the example):

```bash
ifconfig
```

Example address:

```text
enp0s3:
    inet 10.0.2.15  netmask 255.255.255.0  broadcast 10.0.2.255
```

### Local broker test

In the first terminal, subscribe to the `test` topic:

```bash
mosquitto_sub -t "test"
```

In a second terminal, publish a test message:

```bash
mosquitto_pub -m "message from mosquitto_pub client" -t "test"
```

The first terminal should display:

```text
message from mosquitto_pub client
```

Press `Ctrl+C` in the subscriber terminal to exit.

To see command-line options and usage:

```bash
mosquitto_sub --help
```

## Configure Mosquitto for the lab network

Edit `/etc/mosquitto/mosquitto.conf` and add a listener for the bridge
interface's IP address. Replace `10.0.2.15` if your interface has a different
address:

```conf
listener 1883 10.0.2.15
allow_anonymous true
```

> **Network security:** `allow_anonymous true` permits clients to connect
> without credentials. Binding to a network interface can make the broker
> accessible to other devices on that network. Use this configuration only on
> a trusted, isolated lab network, and do not expose port 1883 to the internet.

Restart Mosquitto after changing the configuration:

```bash
sudo systemctl restart mosquitto
```

Check that the broker is listening:

```bash
sudo netstat -tunlp
```

Alternatively, on systems where `netstat` is unavailable:

```bash
sudo ss -ltnp
```

### Publish and subscribe on the lab topic

In one terminal, subscribe to the topic tree:

```bash
mosquitto_sub -h 10.0.2.15 -p 1883 -t "devuser/led0"
```

In another terminal, publish a message:

```bash
mosquitto_pub -h 10.0.2.15 -p 1883 \
  -m "g" -t "devuser/led0"
```

The subscriber should display `g`.

## Lab exercises

### Exercise 1: Run the Lab 2 RGB app on the Pico

Complete the RGB waveform implementation in `~/aoes-labs/lab02/05-rgb`, then
build and flash it to the Pico board:

```bash
export PICOLAB_BUILD_TYPE=Release
cd ~/aoes-labs/lab02/05-rgb
picolab build aoes_lab02_rgb
picolab flash build/aoes_lab02_rgb.elf
picolab monitor
```

Use the board and wiring specified in the Lab 2 course instructions. In the
monitor, enter `r`, `g`, `b`, `w`, or `o` to set red, green, blue, white, or off.
Confirm that the RGB LED responds to each command.

### Exercise 2: Forward MQTT messages to the Pico over serial

In `mqtt_host.py`, complete the serial-communication TODO in `on_message`.
Import the helper from `serial_send.py`:

```python
from serial_send import send_serial_message
```

The Lab 2 RGB app accepts the single-character commands `r`, `g`, `b`, `w`, and
`o`. After decoding the MQTT payload, validate and send the command to the Pico's
serial port (change the port if your board uses a different device):

```python
command = payload.strip()
if command not in {"r", "g", "b", "w", "o"}:
    print(f"Ignoring unsupported LED command: {command!r}")
    return

status, written = send_serial_message(command, "/dev/ttyACM0", 115200)
if status is not None:
    print(f"Serial communication failed: {status}")
elif written != len(command):
    print(f"Only sent {written} of {len(command)} bytes")
```

Run `mqtt_host.py`, then publish a valid command to the topic it subscribes to.
For example:

```bash
mosquitto_pub -h 10.0.2.15 -p 1883 -m "g" -t "devuser/led0"
```

Verify that the Pico changes the LED to green.

### Exercise 3: Handle the broadcast LED topic

Extend `mqtt_host.py` to also subscribe to the `/broadcast/led0` MQTT topic.
Keep the existing subscription, and add this subscription in `on_connect`:

```python
client.subscribe("/broadcast/led0")
```

Use the serial forwarding from Exercise 2 in `on_message` so a valid command
received on either topic is sent to the Pico. MQTT topic names are exact strings:
the publisher must publish to `/broadcast/led0` (including the leading slash).
Test it from another terminal:

```bash
mosquitto_pub -h 10.0.2.15 -p 1883 -m "b" -t "/broadcast/led0"
```

Verify that the Pico changes the LED to blue.

### Exercise 4: Add unit tests for the system

Implement unit tests for the Python modules and the system behaviours developed
in the previous exercises. Focus tests on the MQTT connection and subscriptions,
message handling and command validation, and serial forwarding. Mock the MQTT
broker and serial device so tests run without network access or a connected Pico.
Include cases for valid LED commands, unsupported payloads, serial errors, and
messages received on both the device topic and `/broadcast/led0`.

Run the tests from the `mqtt_host` directory:

```bash
cd ~/mqtt_host
.venv/bin/python -m pytest
```

Tests should pass without requiring a live broker or hardware.
