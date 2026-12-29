import struct
from importlib import resources

from PyQt6.QtWidgets import QApplication

from roku_remote.main import MainWindow


def test_package_resources_are_installed() -> None:
    package = resources.files("roku_remote")
    ui = package / "resources" / "mainwindow.ui"
    icon = package / "resources" / "roku-remote.png"

    with ui.open("rb") as stream:
        assert b"<ui" in stream.read()
    with icon.open("rb") as stream:
        header = stream.read(24)
    assert header[:8] == b"\x89PNG\r\n\x1a\n"
    width, height = struct.unpack(">II", header[16:24])
    assert width <= 512 and height <= 512


def test_main_window_loads_from_package_resources() -> None:
    app = QApplication.instance() or QApplication([])

    window = MainWindow()

    assert window.windowTitle() == "Controle Roku"
    window.close()
    app.processEvents()
