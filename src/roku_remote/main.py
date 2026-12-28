"""Interface gráfica do controle Roku."""

from __future__ import annotations

import os
import sys
from collections.abc import Callable
from importlib import resources

from PyQt6 import uic
from PyQt6.QtCore import QObject, QRunnable, Qt, QThreadPool, pyqtSignal
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication, QMainWindow, QMessageBox

from roku_remote.device_store import DeviceStore, DeviceStoreError
from roku_remote.roku_client import RokuDevice, RokuError, device_info, discover, keypress

DEVICE_ID_ROLE = Qt.ItemDataRole.UserRole + 1
DEVICE_SAVED_ROLE = Qt.ItemDataRole.UserRole + 2
DEVICE_ONLINE_ROLE = Qt.ItemDataRole.UserRole + 3
RESOURCES = resources.files("roku_remote") / "resources"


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
        except Exception as exc:  # noqa: BLE001 - qualquer falha da thread é exibida na interface
            self.signals.failed.emit(str(exc))


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        with resources.as_file(RESOURCES / "mainwindow.ui") as ui_path:
            uic.loadUi(str(ui_path), self)
        self.setWindowTitle("Controle Roku")
        self.pool = QThreadPool.globalInstance()
        self.device: RokuDevice | None = None
        self.device_store = DeviceStore()
        self.discovered_devices: list[dict[str, str]] = []
        self.store_error = ""
        try:
            self.saved_devices = self.device_store.load()
        except DeviceStoreError as exc:
            self.saved_devices = []
            self.store_error = str(exc)
        self._wire_controls()
        self.rememberCheck.setToolTip(
            "Guarda os dados desta TV somente neste computador. Desmarcar uma TV salva a remove da lista."
        )
        self._populate_device_list()
        if self.store_error:
            self.statusbar.showMessage(f"Não foi possível ler aparelhos lembrados: {self.store_error}")
        elif self.saved_devices:
            self.statusbar.showMessage("Aparelhos lembrados carregados. Selecione uma TV e conecte para verificar.")
        else:
            self.statusbar.showMessage("Informe um IP ou procure aparelhos Roku na rede.")

    def _wire_controls(self) -> None:
        self.scanButton.clicked.connect(self.scan_devices)
        self.connectButton.clicked.connect(self.connect_device)
        self.deviceList.currentIndexChanged.connect(self._select_device)
        self.rememberCheck.toggled.connect(self._remember_toggled)
        self.powerButton.clicked.connect(self.toggle_power)
        buttons = {
            "homeButton": "Home", "backButton": "Back", "optionsButton": "Info", "upButton": "Up",
            "downButton": "Down", "leftButton": "Left", "rightButton": "Right",
            "selectButton": "Select", "playButton": "Play", "revButton": "Rev",
            "fwdButton": "Fwd", "volumeDownButton": "VolumeDown",
            "muteButton": "VolumeMute", "volumeUpButton": "VolumeUp",
        }
        for button_name, key in buttons.items():
            getattr(self, button_name).clicked.connect(lambda _checked=False, value=key: self.send_key(value))

    def _select_device(self, index: int) -> None:
        if index < 0:
            return
        ip = self.deviceList.itemData(index) or ""
        device_id = self.deviceList.itemData(index, DEVICE_ID_ROLE) or ""
        is_saved = bool(self.deviceList.itemData(index, DEVICE_SAVED_ROLE))
        record = next((item for item in self.saved_devices if item["id"] == device_id), None)
        self.ipInput.setText(ip)
        self.aliasInput.setText(record["alias"] if record else "")
        self.rememberCheck.blockSignals(True)
        self.rememberCheck.setChecked(is_saved)
        self.rememberCheck.blockSignals(False)
        if record:
            self.deviceInfoLabel.setText(
                f"{record['alias'] or record['name'] or 'Roku salva'}\n"
                f"{record['model'] or 'Modelo não informado'} · Série: "
                f"{record['serial_number'] or 'não informada'}\n"
                f"Salva neste computador · último IP: {record['last_ip'] or 'não informado'}"
            )
            self.statusbar.showMessage("TV lembrada; conecte para confirmar se está online.")
        else:
            self.deviceInfoLabel.setText("Aparelho encontrado na rede. Conecte para carregar os detalhes.")
            self.statusbar.showMessage("Aparelho encontrado; ainda não foi salvo neste computador.")

    def _remember_toggled(self, checked: bool) -> None:
        index = self.deviceList.currentIndex()
        if index < 0 or checked or not self.deviceList.itemData(index, DEVICE_SAVED_ROLE):
            return
        device_id = self.deviceList.itemData(index, DEVICE_ID_ROLE)
        current_ip = self.ipInput.text().strip()
        try:
            self.device_store.remove(str(device_id))
            self.saved_devices = self.device_store.load()
        except DeviceStoreError as exc:
            self._show_error(str(exc))
            return
        self._populate_device_list(preferred_ip=current_ip)
        self.statusbar.showMessage("Aparelho removido da lista lembrada neste computador.")

    def _populate_device_list(self, *, preferred_id: str = "", preferred_ip: str = "") -> None:
        combo = self.deviceList
        combo.blockSignals(True)
        combo.clear()

        for record in self.saved_devices:
            online = self._find_discovered(record) is not None
            title = record["alias"] or record["name"] or record["model"] or "Roku"
            model = record["model"]
            label = f"{title} · {model}" if model and model.casefold() not in title.casefold() else title
            label += " · online" if online else " · salva"
            index = combo.count()
            combo.addItem(label, record["last_ip"])
            combo.setItemData(index, record["id"], DEVICE_ID_ROLE)
            combo.setItemData(index, True, DEVICE_SAVED_ROLE)
            combo.setItemData(index, online, DEVICE_ONLINE_ROLE)
            combo.setItemData(
                index,
                f"{record['name']}\nSérie: {record['serial_number']}\nÚltimo IP: {record['last_ip']}",
                Qt.ItemDataRole.ToolTipRole,
            )

        for record in self.discovered_devices:
            if self._find_saved(record):
                continue
            title = record["name"] or record["model"] or f"Roku — {record['last_ip']}"
            model = record["model"]
            label = f"{title} · {model}" if model and model.casefold() not in title.casefold() else title
            label += " · online"
            index = combo.count()
            combo.addItem(label, record["last_ip"])
            combo.setItemData(index, record["id"], DEVICE_ID_ROLE)
            combo.setItemData(index, False, DEVICE_SAVED_ROLE)
            combo.setItemData(index, True, DEVICE_ONLINE_ROLE)
            combo.setItemData(
                index,
                f"{record['name']}\nSérie: {record['serial_number']}\nIP: {record['last_ip']}",
                Qt.ItemDataRole.ToolTipRole,
            )

        selected = -1
        if preferred_id:
            for index in range(combo.count()):
                if combo.itemData(index, DEVICE_ID_ROLE) == preferred_id:
                    selected = index
                    break
        if selected < 0 and preferred_ip:
            selected = combo.findData(preferred_ip)
        if selected < 0 and combo.count():
            selected = 0
        combo.setCurrentIndex(selected)
        combo.blockSignals(False)
        if selected >= 0:
            self._select_device(selected)

    def _find_discovered(self, record: dict[str, str]) -> dict[str, str] | None:
        serial = record.get("serial_number", "")
        device_id = record.get("id", "")
        for found in self.discovered_devices:
            if serial and found.get("serial_number") == serial:
                return found
            if serial and found.get("serial_number"):
                continue
            if device_id and found.get("id") == device_id:
                return found
            if record.get("last_ip") and found.get("last_ip") == record["last_ip"]:
                return found
        return None

    def _find_saved(self, record: dict[str, str]) -> dict[str, str] | None:
        serial = record.get("serial_number", "")
        device_id = record.get("id", "")
        for saved in self.saved_devices:
            if serial and saved.get("serial_number") == serial:
                return saved
            if serial and saved.get("serial_number"):
                continue
            if device_id and saved.get("id") == device_id:
                return saved
            if record.get("last_ip") and saved.get("last_ip") == record["last_ip"]:
                return saved
        return None

    @staticmethod
    def _record_from_info(ip: str, usn: str, info: dict[str, str], alias: str = "") -> dict[str, str]:
        serial = info.get("serial-number") or info.get("device-id") or ""
        device_id = f"serial:{serial}" if serial else (f"usn:{usn}" if usn else f"ip:{ip}")
        return {
            "id": device_id,
            "serial_number": serial,
            "name": info.get("user-device-name") or info.get("friendly-device-name") or "",
            "model": info.get("model-name") or info.get("model-number") or "",
            "alias": alias.strip(),
            "last_ip": ip,
            "usn": usn,
        }

    def _run(self, task: Callable[[], object], on_success: Callable[[object], None]) -> None:
        worker = Worker(task)
        worker.signals.finished.connect(on_success)
        worker.signals.failed.connect(self._show_error)
        self.pool.start(worker)

    def scan_devices(self) -> None:
        self.scanButton.setEnabled(False)
        self.statusbar.showMessage("Procurando aparelhos Roku na rede…")

        def scan() -> list[dict[str, str]]:
            found: list[dict[str, str]] = []
            for device in discover():
                try:
                    info = device_info(device)
                except RokuError:
                    info = {}
                found.append(self._record_from_info(device.ip, device.usn, info))
            return found

        def complete(result: object) -> None:
            self.scanButton.setEnabled(True)
            devices = result if isinstance(result, list) else []
            self.discovered_devices = devices
            try:
                for found in devices:
                    saved = self._find_saved(found)
                    if saved:
                        found["alias"] = saved["alias"]
                        self.device_store.save(found)
                self.saved_devices = self.device_store.load()
            except DeviceStoreError as exc:
                self.store_error = str(exc)
            self._populate_device_list(preferred_ip=self.ipInput.text().strip())
            if devices:
                self.statusbar.showMessage(f"{len(devices)} aparelho(s) encontrado(s). Selecione e conecte.")
            else:
                self.statusbar.showMessage("Nenhum Roku encontrado. Confira a rede ou informe o IP manualmente.")

        worker = Worker(scan)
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
            record = self._record_from_info(ip, candidate.usn, info, self.aliasInput.text())
            self._upsert_discovered(record)
            if self.rememberCheck.isChecked():
                try:
                    saved = self.device_store.save(record)
                    self.saved_devices = self.device_store.load()
                    record["id"] = saved["id"]
                except DeviceStoreError as exc:
                    self._show_error(str(exc))
            self._populate_device_list(preferred_id=record["id"], preferred_ip=ip)
            title = record["alias"] or record["name"] or "Roku"
            details = [f"Modelo: {record['model'] or 'não informado'}"]
            details.append(f"Série: {record['serial_number'] or 'não informada'}")
            details.append(f"IP: {ip}")
            self.deviceInfoLabel.setText(f"{title}\n" + "  ·  ".join(details))
            state = " e lembrada neste computador" if self.rememberCheck.isChecked() else ""
            self.statusbar.showMessage(f"Conectado a {record['name'] or title}{state}")

        worker = Worker(lambda: device_info(candidate))
        worker.signals.finished.connect(complete)
        worker.signals.failed.connect(self._show_error)
        worker.signals.failed.connect(lambda _message: self.connectButton.setEnabled(True))
        self.pool.start(worker)

    def _upsert_discovered(self, record: dict[str, str]) -> None:
        for index, current in enumerate(self.discovered_devices):
            if (record["serial_number"] and current["serial_number"] == record["serial_number"]) or current["last_ip"] == record["last_ip"]:
                self.discovered_devices[index] = record
                return
        self.discovered_devices.append(record)

    def send_key(self, key: str) -> None:
        if self.device is None:
            self.statusbar.showMessage("Conecte-se a um Roku antes de enviar comandos.")
            return
        device = self.device
        self._run(lambda: keypress(device, key), lambda _result: self.statusbar.showMessage(f"Comando enviado: {key}", 1500))

    def toggle_power(self) -> None:
        ip = self.ipInput.text().strip()
        if self.device is not None:
            device = self.device
        elif ip:
            device = RokuDevice(ip=ip)
        else:
            self.statusbar.showMessage("Selecione uma TV salva ou informe o IP para usar o botão de energia.")
            return

        self.powerButton.setEnabled(False)
        self.statusbar.showMessage("Verificando o estado da TV…")

        def toggle() -> str:
            power_mode = device_info(device).get("power-mode", "").casefold()
            if power_mode == "poweron":
                key = "powerOff"
            elif power_mode in {"displayoff", "poweroff", "standby"}:
                key = "powerOn"
            else:
                # Alguns modelos não expõem power-mode; powerOn ainda pode
                # acordá-los pela rede, como em TVs Philco Roku.
                key = "powerOn"
            keypress(device, key)
            return key

        def complete(result: object) -> None:
            self.powerButton.setEnabled(True)
            if result == "powerOff":
                message = "Desligando a TV Roku…"
            elif result == "powerOn":
                message = "Ligando a TV Roku…"
            else:
                message = "Comando de energia enviado à TV Roku…"
            self.statusbar.showMessage(message)

        worker = Worker(toggle)
        worker.signals.finished.connect(complete)
        worker.signals.failed.connect(self._show_error)
        worker.signals.failed.connect(lambda _message: self.powerButton.setEnabled(True))
        self.pool.start(worker)

    def _show_error(self, message: str) -> None:
        self.statusbar.showMessage(message)
        QMessageBox.warning(self, "Falha de comunicação", message)


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("roku-remote")
    app.setApplicationDisplayName("Controle Roku")
    app.setDesktopFileName(os.environ.get("FLATPAK_ID", "roku-remote"))
    with resources.as_file(RESOURCES / "roku-remote.png") as icon_path:
        app_icon = QIcon(str(icon_path))
    app.setWindowIcon(app_icon)

    window = MainWindow()
    window.setWindowIcon(app_icon)
    window.show()
    sys.exit(app.exec())
