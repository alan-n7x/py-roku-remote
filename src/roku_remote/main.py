"""Interface gráfica do controle Roku."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Callable

from PyQt6 import uic
from PyQt6.QtCore import QObject, QRunnable, QThreadPool, Qt, pyqtSignal
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication, QMainWindow, QMessageBox

from roku_remote.roku_client import RokuDevice, device_info, discover, keypress


class WorkerSignals(QObject):
    finished = pyqtSignal(object)
    failed = pyqtSignal(str)


class Worker(QRunnable):
    """Executa chamadas de rede fora da thread da interface."""

    def __init__(self, task: Callable[[], object]) -> None:
        super().__init__()
        self.task = task
        self.signals = WorkerSignals()

    def run(self) -> None:
        try:
            self.signals.finished.emit(self.task())
        except Exception as exc:
            self.signals.failed.emit(str(exc))


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        ui_path = Path(__file__).resolve().parents[2] / "untitled.ui"
        uic.loadUi(str(ui_path), self)
        self.setWindowTitle("Controle Roku")
        self.pool = QThreadPool.globalInstance()
        self.device: RokuDevice | None = None
        self._wire_controls()
        self.statusbar.showMessage("Informe o IP da Roku ou procure aparelhos na rede.")

    def _wire_controls(self) -> None:
        self.scanButton.clicked.connect(self.scan_devices)
        self.connectButton.clicked.connect(self.connect_device)
        self.deviceList.currentIndexChanged.connect(self._select_device)
        buttons = {
            "homeButton": "Home", "backButton": "Back", "upButton": "Up",
            "downButton": "Down", "leftButton": "Left", "rightButton": "Right",
            "selectButton": "Select", "playButton": "Play", "revButton": "Rev",
            "fwdButton": "Fwd", "volumeDownButton": "VolumeDown",
            "muteButton": "VolumeMute", "volumeUpButton": "VolumeUp",
        }
        for button_name, key in buttons.items():
            getattr(self, button_name).clicked.connect(lambda _checked=False, value=key: self.send_key(value))

    def _select_device(self, index: int) -> None:
        if index >= 0:
            ip = self.deviceList.itemData(index)
            if ip:
                self.ipInput.setText(ip)

    def _run(self, task: Callable[[], object], on_success: Callable[[object], None]) -> None:
        worker = Worker(task)
        worker.signals.finished.connect(on_success)
        worker.signals.failed.connect(self._show_error)
        self.pool.start(worker)

    def scan_devices(self) -> None:
        self.scanButton.setEnabled(False)
        self.statusbar.showMessage("Procurando aparelhos Roku na rede…")

        def complete(result: object) -> None:
            self.scanButton.setEnabled(True)
            devices = result if isinstance(result, list) else []
            self.deviceList.clear()
            for device in devices:
                if isinstance(device, RokuDevice):
                    self.deviceList.addItem(f"Roku — {device.ip}", device.ip)
            if devices:
                self.deviceList.setCurrentIndex(0)
                self.statusbar.showMessage(f"{len(devices)} aparelho(s) encontrado(s). Selecione e conecte.")
            else:
                self.statusbar.showMessage("Nenhum Roku encontrado. Confira a rede ou informe o IP manualmente.")

        worker = Worker(discover)
        worker.signals.finished.connect(complete)
        worker.signals.failed.connect(self._show_error)
        worker.signals.failed.connect(lambda _message: self.scanButton.setEnabled(True))
        self.pool.start(worker)

    def connect_device(self) -> None:
        ip = self.ipInput.text().strip()
        if not ip:
            self.statusbar.showMessage("Informe o endereço IP do Roku.")
            return
        candidate = RokuDevice(ip=ip)
        self.connectButton.setEnabled(False)
        self.statusbar.showMessage(f"Conectando a {ip}…")

        def complete(result: object) -> None:
            self.connectButton.setEnabled(True)
            info = result if isinstance(result, dict) else {}
            self.device = candidate
            name = info.get("user-device-name") or info.get("friendly-device-name") or "Roku"
            model = info.get("model-name") or info.get("model-number") or "Modelo não informado"
            serial = info.get("serial-number") or info.get("device-id") or "Não informado"

            item_index = self.deviceList.findData(ip)
            label = f"{name} — {ip}"
            if item_index < 0:
                self.deviceList.addItem(label, ip)
                item_index = self.deviceList.count() - 1
            else:
                self.deviceList.setItemText(item_index, label)
            self.deviceList.setItemData(item_index, f"{model} · Série: {serial}", Qt.ItemDataRole.ToolTipRole)
            self.deviceList.setCurrentIndex(item_index)

            self.deviceInfoLabel.setText(
                f"{name}\nModelo: {model}  ·  Série: {serial}\nIP: {ip}"
            )
            self.statusbar.showMessage(f"Conectado a {name}")

        worker = Worker(lambda: device_info(candidate))
        worker.signals.finished.connect(complete)
        worker.signals.failed.connect(self._show_error)
        worker.signals.failed.connect(lambda _message: self.connectButton.setEnabled(True))
        self.pool.start(worker)

    def send_key(self, key: str) -> None:
        if self.device is None:
            self.statusbar.showMessage("Conecte-se a um Roku antes de enviar comandos.")
            return
        device = self.device
        self._run(lambda: keypress(device, key), lambda _result: self.statusbar.showMessage(f"Comando enviado: {key}", 1500))

    def _show_error(self, message: str) -> None:
        self.statusbar.showMessage(message)
        QMessageBox.warning(self, "Falha de comunicação", message)


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("roku-remote")
    app.setApplicationDisplayName("Controle Roku")
    app.setDesktopFileName("roku-remote")
    icon_path = Path(__file__).resolve().parents[2] / "assets" / "roku-remote.png"
    app_icon = QIcon(str(icon_path))
    app.setWindowIcon(app_icon)

    window = MainWindow()
    window.setWindowIcon(app_icon)
    window.show()
    sys.exit(app.exec())
