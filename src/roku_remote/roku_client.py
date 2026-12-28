"""Cliente mínimo para descoberta SSDP e comandos Roku ECP."""

from __future__ import annotations

import re
import socket
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass

ECP_PORT = 8060
SSDP_ADDRESS = ("239.255.255.250", 1900)


@dataclass(frozen=True)
class RokuDevice:
    ip: str
    usn: str = ""

    @property
    def base_url(self) -> str:
        return f"http://{self.ip}:{ECP_PORT}"


class RokuError(Exception):
    """Erro de comunicação ou resposta recusada pelo Roku."""


def discover(timeout: float = 2.5) -> list[RokuDevice]:
    """Descobre aparelhos Roku anunciados por SSDP na rede local."""
    request = (
        "M-SEARCH * HTTP/1.1\r\n"
        "HOST: 239.255.255.250:1900\r\n"
        'MAN: "ssdp:discover"\r\n'
        "MX: 2\r\n"
        "ST: roku:ecp\r\n\r\n"
    ).encode("ascii")
    found: dict[str, RokuDevice] = {}
    end_time = time.monotonic() + timeout

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP) as sock:
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
        sock.settimeout(0.25)
        sock.sendto(request, SSDP_ADDRESS)
        while time.monotonic() < end_time:
            try:
                response, _address = sock.recvfrom(4096)
            except TimeoutError:
                continue
            headers = response.decode("utf-8", errors="replace")
            location = re.search(r"^Location:\s*http://([^/:]+)(?::\d+)?/?", headers, re.IGNORECASE | re.MULTILINE)
            usn = re.search(r"^USN:\s*(.+)$", headers, re.IGNORECASE | re.MULTILINE)
            if location:
                ip = location.group(1)
                found[ip] = RokuDevice(ip=ip, usn=usn.group(1).strip() if usn else "")

    return sorted(found.values(), key=lambda device: device.ip)


def request(device: RokuDevice, path: str, *, method: str = "GET", timeout: float = 3.0) -> bytes:
    """Faz uma requisição ECP e retorna o corpo da resposta."""
    url = f"{device.base_url}/{path.lstrip('/')}"
    data = b"" if method.upper() == "POST" else None
    req = urllib.request.Request(url, data=data, method=method.upper())
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return response.read()
    except urllib.error.HTTPError as exc:
        raise RokuError(f"O Roku recusou o comando (HTTP {exc.code}).") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        reason = getattr(exc, "reason", exc)
        raise RokuError(f"Não foi possível comunicar com {device.ip}: {reason}") from exc


def device_info(device: RokuDevice) -> dict[str, str]:
    """Consulta os dados básicos do Roku e devolve os campos XML."""
    payload = request(device, "/query/device-info")
    try:
        root = ET.fromstring(payload)
    except ET.ParseError as exc:
        raise RokuError("O Roku respondeu com dados inválidos.") from exc
    return {child.tag: (child.text or "").strip() for child in root}


def keypress(device: RokuDevice, key: str) -> None:
    """Envia um pressionamento simples de tecla ECP."""
    request(device, f"/keypress/{key}", method="POST")
