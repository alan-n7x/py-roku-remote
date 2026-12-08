"""Armazenamento local e versionado de aparelhos Roku lembrados."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from PyQt6.QtCore import QIODevice, QSaveFile, QStandardPaths


class DeviceStoreError(Exception):
    """Erro ao ler ou gravar a lista local de aparelhos."""


class DeviceStore:
    VERSION = 1

    def __init__(self) -> None:
        config_dir = QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.AppConfigLocation
        )
        if not config_dir:
            raise DeviceStoreError("O sistema não informou uma pasta de configuração gravável.")
        self.path = Path(config_dir) / "devices.json"

    def load(self) -> list[dict[str, str]]:
        if not self.path.exists():
            return []
        try:
            document = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise DeviceStoreError(f"Não foi possível ler {self.path}: {exc}") from exc

        if not isinstance(document, dict) or document.get("version") != self.VERSION:
            raise DeviceStoreError("A versão do arquivo de aparelhos não é compatível.")
        devices = document.get("devices", [])
        if not isinstance(devices, list):
            raise DeviceStoreError("A lista de aparelhos salva está inválida.")
        return [self._clean(item) for item in devices if isinstance(item, dict)]

    def save(self, device: dict[str, Any]) -> dict[str, str]:
        record = self._clean(device)
        serial = record["serial_number"]
        device_id = record["id"]
        devices = self.load()

        for index, existing in enumerate(devices):
            same_serial = serial and existing["serial_number"] == serial
            if same_serial or existing["id"] == device_id:
                if not record["alias"]:
                    record["alias"] = existing["alias"]
                devices[index] = record
                break
        else:
            devices.append(record)

        self._write(devices)
        return record

    def remove(self, device_id: str) -> None:
        devices = self.load()
        remaining = [device for device in devices if device["id"] != device_id]
        if len(remaining) != len(devices):
            self._write(remaining)

    def _write(self, devices: list[dict[str, str]]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        save_file = QSaveFile(str(self.path))
        if not save_file.open(QIODevice.OpenModeFlag.WriteOnly):
            raise DeviceStoreError(f"Não foi possível gravar a lista local: {save_file.errorString()}")

        payload = json.dumps(
            {"version": self.VERSION, "devices": devices},
            ensure_ascii=False,
            indent=2,
        ).encode("utf-8")
        if save_file.write(payload) != len(payload) or not save_file.commit():
            raise DeviceStoreError(f"Não foi possível salvar a lista local: {save_file.errorString()}")

        if os.name != "nt":
            try:
                self.path.chmod(0o600)
            except OSError:
                pass

    @staticmethod
    def _clean(device: dict[str, Any]) -> dict[str, str]:
        serial = str(device.get("serial_number") or "").strip()
        usn = str(device.get("usn") or "").strip()
        ip = str(device.get("last_ip") or "").strip()
        identity = f"serial:{serial}" if serial else (f"usn:{usn}" if usn else f"ip:{ip}")
        return {
            "id": str(device.get("id") or identity),
            "serial_number": serial,
            "name": str(device.get("name") or "").strip(),
            "model": str(device.get("model") or "").strip(),
            "alias": str(device.get("alias") or "").strip(),
            "last_ip": ip,
            "usn": usn,
        }
