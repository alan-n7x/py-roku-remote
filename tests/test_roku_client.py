from roku_remote import roku_client
from roku_remote.roku_client import ECP_PORT, RokuDevice


def test_device_base_url() -> None:
    device = RokuDevice("192.168.0.10")

    assert device.base_url == f"http://192.168.0.10:{ECP_PORT}"


def test_device_info_parses_xml(monkeypatch) -> None:
    payload = (
        b"<device-info>"
        b"<serial-number>ABC123</serial-number>"
        b"<model-name>Roku TV</model-name>"
        b"</device-info>"
    )
    monkeypatch.setattr(roku_client, "request", lambda device, path: payload)

    info = roku_client.device_info(RokuDevice("192.168.0.10"))

    assert info == {"serial-number": "ABC123", "model-name": "Roku TV"}


def test_keypress_sends_post_to_ecp(monkeypatch) -> None:
    calls = []

    def fake_request(device, path, *, method="GET", timeout=3.0):
        calls.append((path, method))
        return b""

    monkeypatch.setattr(roku_client, "request", fake_request)

    roku_client.keypress(RokuDevice("192.168.0.10"), "Home")

    assert calls == [("/keypress/Home", "POST")]
