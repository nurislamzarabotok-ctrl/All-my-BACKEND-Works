"""Разбор текста HTTP: проценты, query-строка, чтение запроса из сокета."""

import socket

from config import HEX


def percent_decode(text: str) -> str:
    raw = bytearray()
    i = 0

    while i < len(text):
        if text[i] == "%":
            pair = text[i + 1: i + 3]

            if len(pair) != 2 or pair[0] not in HEX or pair[1] not in HEX:
                raise ValueError(f"broken percent-encoding: {text!r}")

            raw.append(int(pair, 16))
            i += 3
        else:
            raw.extend(text[i].encode("utf-8"))
            i += 1

    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError(f"not valid utf-8: {text!r}")


def parse_query(query: str) -> dict[str, list[str]]:
    params: dict[str, list[str]] = {}

    for pair in query.split("&"):
        if not pair:
            continue

        key, _, value = pair.partition("=")

        key = percent_decode(key.replace("+", " "))
        value = percent_decode(value.replace("+", " "))

        params.setdefault(key, []).append(value)

    return params


def read_request(conn: socket.socket) -> bytes:
    data = b""

    while b"\r\n\r\n" not in data:
        chunk = conn.recv(1024)

        if not chunk:
            break

        data += chunk

    return data
