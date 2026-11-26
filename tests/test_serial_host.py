import pytest
from unittest.mock import patch
from serial_send import send_serial_message

@pytest.mark.parametrize(
    "message, port, baud, expected_status, expected_written", [
        ("test_message", "/dev/ttyACM0", 9600, None, 12)
    ]
)
def test_serial_send(message, port, baud, expected_status, expected_written):
    result = send_serial_message(message, port, baud)
    assert result == (expected_status, expected_written)



@patch("serial_send.serial.Serial")
def test_serial_data_send(mock_serial):
    port = mock_serial.return_value.__enter__
    port.return_value.write.return_value = 12

    result = send_serial_message("test_message", "/dev/ttyACM0", 9600)

    assert result == (None, 12)
    port.return_value.write.assert_called_once_with(b"test_message")