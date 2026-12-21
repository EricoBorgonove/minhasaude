"""Rótulo legível e minimizado do dispositivo (sem IP e sem user-agent completo)."""

import re

_BROWSERS = (
    ("Edge", re.compile(r"Edg(e|A|iOS)?/")),
    ("Opera", re.compile(r"OPR/|Opera")),
    ("Firefox", re.compile(r"Firefox/|FxiOS/")),
    ("Chrome", re.compile(r"Chrome/|CriOS/")),
    ("Safari", re.compile(r"Safari/")),
)
_SYSTEMS = (
    ("iOS", re.compile(r"iPhone|iPad|iPod")),
    ("Android", re.compile(r"Android")),
    ("Windows", re.compile(r"Windows")),
    ("macOS", re.compile(r"Macintosh|Mac OS X")),
    ("Linux", re.compile(r"Linux")),
)


def _first(patterns, ua: str) -> str | None:
    return next((name for name, pattern in patterns if pattern.search(ua)), None)


def device_label(user_agent: str | None) -> str:
    ua = (user_agent or "")[:512]
    browser = _first(_BROWSERS, ua) or "Navegador desconhecido"
    system = _first(_SYSTEMS, ua)
    return f"{browser} em {system}" if system else browser
