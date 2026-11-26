"""Send one ASCII message to a serial port."""

import argparse

import serial

__ALL__ = ["send_serial_message"]

def __ascii_message(value: str) -> str:
    try:
        value.encode("ascii")
    except UnicodeEncodeError as error:
        raise argparse.ArgumentTypeError(
            "message must contain only ASCII characters"
        ) from error
    return value


def send_serial_message(message: str, port: serial.Serial = "/dev/ttyACM0", baud: int = 115200) -> tuple:
    status = None
    written = 0
    try:
        with serial.Serial(port, baud, write_timeout=1) as port:
            written = port.write(message.encode("ascii"))
            port.flush()
    except serial.SerialException as error:
        status = error
    return status, written

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("message", type=__ascii_message, help="ASCII text to send")
    parser.add_argument(
        "--port", default="/dev/ttyACM0", help="serial device (default: %(default)s)"
    )
    parser.add_argument(
        "--baud", type=int, default=115200, help="baud rate (default: %(default)s)"
    )
    args = parser.parse_args()

    status, written = send_serial_message(args.message, args.port, args.baud)

    if status is not None:
        parser.error(f"serial communication failed on {args.port}: {status}")

    print(f"Sent {written} bytes to {args.port} at {args.baud} baud")


if __name__ == "__main__":
    main()
