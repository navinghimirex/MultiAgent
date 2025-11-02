from __future__ import annotations

import subprocess
from typing import Iterable

from loguru import logger


class BluetoothError(RuntimeError):
    """Raised when bluetoothctl returns a non-zero exit status."""


class BluetoothManager:
    """Thin wrapper around bluetoothctl for repeatable pairing/connection logic."""

    def __init__(self, device_name: str, runner=subprocess.run) -> None:
        self.device_name = device_name
        self._runner = runner

    def _run(self, commands: Iterable[str]) -> str:
        if not self.device_name:
            logger.debug("Bluetooth manager skipped because device_name is empty.")
            return ""
        process = self._runner(
            ["bluetoothctl", *commands],
            capture_output=True,
            check=False,
            text=True,
        )
        if process.returncode != 0:
            raise BluetoothError(process.stderr.strip() or "bluetoothctl failed")
        output = (process.stdout or "").strip()
        logger.debug("bluetoothctl %s -> %s", " ".join(commands), output)
        return output

    def ensure_paired(self) -> None:
        self._run(["pair", self.device_name])
        self._run(["trust", self.device_name])

    def connect(self) -> None:
        self._run(["connect", self.device_name])

    def connection_state(self) -> str:
        return self._run(["info", self.device_name])


def ensure_bluetooth_ready(manager: BluetoothManager) -> None:
    """Ensure pairing and connection succeeds, logging state."""
    manager.ensure_paired()
    manager.connect()
    state = manager.connection_state()
    if "Connected: yes" not in state:
        logger.warning("Bluetooth device %s not connected: %s", manager.device_name, state)
    else:
        logger.info("Bluetooth device %s connected.", manager.device_name)
