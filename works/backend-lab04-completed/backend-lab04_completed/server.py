"""Сокет, цикл приёма соединений и обработка одного клиента."""

import http
import inspect
import json
import socket

import config
from parsing import parse_query, read_request
from router import find_route, path_exists


def respond(conn: socket.socket, status: int, body: str,
            content_type: str = "text/html;charset=utf-8") -> None:
    data = body.encode("utf-8")

    conn.sendall(
        f"HTTP/1.1 {status} {http.HTTPStatus(status).phrase}\r\n"
        f"Content-Type: {content_type}\r\n"
        f"Content-Length: {len(data)}\r\n"
        f"Connection: close\r\n"
        f"\r\n".encode() + data
    )


def respond_json(conn: socket.socket, status: int, data) -> None:
    body = "" if data is None else json.dumps(data, ensure_ascii=False)
    respond(conn, status, body, "application/json")


def handle_client(conn: socket.socket) -> None:
    conn.settimeout(config.TIMEOUT)

    try:
        req = read_request(conn)
    except TimeoutError:
        respond(conn, 408, "<h1>Request Timeout</h1>")
        return

    if not req:
        return

    head, _, body = req.partition(b"\r\n\r\n")

    header_lines = head.decode().splitlines()
    request_line = header_lines[0]

    headers: dict[str, str] = {}

    for line in header_lines[1:]:
        key, _, value = line.partition(":")
        headers[key.strip().lower()] = value.strip()

    req_parts = request_line.split(" ")

    if len(req_parts) != 3:
        respond(conn, 400, "<h1>Bad Request</h1>")
        return

    method, target, protocol = req_parts

    if protocol != "HTTP/1.1":
        respond(conn, 505, "<h1>HTTP version not supported</h1>")
        return

    if method not in ("GET", "POST", "PUT", "PATCH", "DELETE"):
        respond(conn, 405, "<h1>Method Not Allowed</h1>")
        return

    if method in ("POST", "PUT", "PATCH"):
        length = int(headers.get("content-length", 0))

        try:
            while len(body) < length:
                chunk = conn.recv(length - len(body))
                if not chunk:  # the client hung up before the whole body arrived
                    break
                body += chunk
        except TimeoutError:
            respond(conn, 408, "<h1>Request Timeout</h1>")
            return

    path, _, raw_query = target.partition("?")

    try:
        query = parse_query(raw_query)
        route = find_route(method, path)
    except ValueError:
        respond(conn, 400, "<h1>Bad Request</h1>")
        return

    if route is None:
        if path_exists(path):
            respond(conn, 405, "<h1>Method Not Allowed</h1>")
        else:
            respond(conn, 404, "<h1>Not Found</h1>")
        return

    handler, params = route

    try:
        kwargs = {}

        if "query" in inspect.signature(handler).parameters:
            kwargs["query"] = query

        if "body" in inspect.signature(handler).parameters:
            kwargs["body"] = body.decode()

        result = handler(**params, **kwargs)
    except ValueError:
        respond(conn, 400, "<h1>Bad Request</h1>")
        return

    if isinstance(result, tuple):  # JSON routes return (status, data)
        status, data = result
        respond_json(conn, status, data)
    else:                          # the old HTML routes return a string
        respond(conn, 200, result)


def run() -> None:
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    server_socket.bind((config.HOST, config.PORT))
    server_socket.listen(config.BACKLOG)

    print(f"Сервер слушает http://{config.HOST}:{config.PORT}")

    while True:
        client_socket, _address = server_socket.accept()

        try:
            handle_client(client_socket)
        finally:
            client_socket.close()
