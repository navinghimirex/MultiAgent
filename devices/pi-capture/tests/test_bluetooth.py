import subprocess
from types import SimpleNamespace

import pytest

from pi_capture.bluetooth import BluetoothError, BluetoothManager, ensure_bluetooth_ready


def test_bluetooth_manager_skips_when_name_missing(caplog):
    manager = BluetoothManager("", runner=lambda *args, **kwargs: None)
    assert manager.connection_state() == ""


def test_bluetooth_manager_raises_on_failure():
    def runner(args, capture_output, check, text):
        return SimpleNamespace(returncode=1, stderr="fail", stdout="")

    manager = BluetoothManager("BoomMic", runner=runner)
    with pytest.raises(BluetoothError):
        manager.connect()


def test_ensure_bluetooth_ready_happy_path():
    calls = []

    def runner(args, capture_output, check, text):
        calls.append(args)
        return SimpleNamespace(returncode=0, stdout="Connected: yes", stderr="")

    manager = BluetoothManager("BoomMic", runner=runner)
    ensure_bluetooth_ready(manager)
    assert ["bluetoothctl", "pair", "BoomMic"] in calls
