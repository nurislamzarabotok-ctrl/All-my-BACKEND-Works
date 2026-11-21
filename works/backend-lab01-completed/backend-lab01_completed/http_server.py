import socket
import string

HOST = "127.0.0.1"
PORT = 8000
SOCKET_TIMEOUT = 2.0

# Хранилище сообщений в памяти сервера
MESSAGES = []

HEX_DIGITS = set(string.hexdigits)


def make_response(status_code, status_text, body, content_type="text/plain; charset=utf-8", extra_headers=None):
    """Собирает HTTP-ответ в байтах."""
    if isinstance(body, str):
        body_bytes = body.encode("utf-8")
    else:
        body_bytes = body

    headers = [
        f"HTTP/1.1 {status_code} {status_text}",
        f"Content-Type: {content_type}",
        f"Content-Length: {len(body_bytes)}",
        "Connection: close",
    ]
    if extra_headers:
        for key, value in extra_headers.items():
            headers.append(f"{key}: {value}")

    head = "\r\n".join(headers) + "\r\n\r\n"
    return head.encode("utf-8") + body_bytes


# --- Страницы ошибок ---

def error_400(detail="Bad Request"):
    return make_response(400, "Bad Request", f"400 Bad Request: {detail}\n")


def error_404(detail="Not Found"):
    return make_response(404, "Not Found", f"404 Not Found: {detail}\n")


def error_405(allowed_methods=None):
    extra = {}
    if allowed_methods:
        extra["Allow"] = ", ".join(sorted(allowed_methods))
    return make_response(405, "Method Not Allowed", "405 Method Not Allowed\n", extra_headers=extra)


def error_408(detail="Request Timeout"):
    return make_response(408, "Request Timeout", f"408 Request Timeout: {detail}\n")


# --- Декодирование URL ---

def decode_url_component(raw_value):
    """
    Декодирует percent-encoding (%XX) в строку UTF-8.
    Если последовательность %XX некорректна (например, %zz), бросает ValueError.
    Если байты не образуют валидный UTF-8, заменяет битые символы на читабельный символ замены.
    """
    result = bytearray()
    i = 0
    length = len(raw_value)

    while i < length:
        ch = raw_value[i]
        if ch == "%":
            if i + 2 >= length:
                raise ValueError("Incomplete percent-encoding")
            hex_part = raw_value[i + 1 : i + 3]
            if hex_part[0] not in HEX_DIGITS or hex_part[1] not in HEX_DIGITS:
                raise ValueError(f"Invalid percent-encoding: %{hex_part}")
            result.append(int(hex_part, 16))
            i += 3
        else:
            result.extend(ch.encode("utf-8"))
            i += 1

    return result.decode("utf-8", errors="replace")


# --- Обработчики эндпоинтов ---

def handle_index(params, body):
    return make_response(200, "OK", "Server is running.\n")


def handle_hello(params, body):
    name = decode_url_component(params["name"])
    return make_response(200, "OK", f"Hello, {name}!\n")


def handle_get_messages(params, body):
    if not MESSAGES:
        return make_response(200, "OK", "")
    return make_response(200, "OK", "\n".join(MESSAGES) + "\n")


def handle_post_messages(params, body):
    text = body.decode("utf-8", errors="replace")
    MESSAGES.append(text)
    return make_response(201, "Created", f"Saved: {text}\n")


# Словарь маршрутов с указанием разрешенных методов для каждого пути
ROUTES = {
    "/": {
        "GET": handle_index,
    },
    "/hello/<name>": {
        "GET": handle_hello,
    },
    "/messages": {
        "GET": handle_get_messages,
        "POST": handle_post_messages,
    },
}


def match_pattern(pattern, path):
    """Сравнивает шаблон маршрута с путем запроса и извлекает параметры."""
    pattern_parts = pattern.strip("/").split("/")
    path_parts = path.strip("/").split("/")

    if len(pattern_parts) != len(path_parts):
        return None

    params = {}
    for pat_part, path_part in zip(pattern_parts, path_parts):
        if pat_part.startswith("<") and pat_part.endswith(">"):
            param_name = pat_part[1:-1]
            params[param_name] = path_part
        elif pat_part != path_part:
            return None

    return params


def find_route(path, method):
    """
    Ищет обработчик для пути и метода.
    Возвращает (handler, params, status, allowed_methods).
    """
    for pattern, methods_map in ROUTES.items():
        params = match_pattern(pattern, path)
        if params is not None:
            if method in methods_map:
                return methods_map[method], params, 200, list(methods_map.keys())
            return None, {}, 405, list(methods_map.keys())

    return None, {}, 404, []


# --- Чтение и парсинг HTTP-запроса ---

def read_headers(conn):
    """Читает данные из сокета до пустой строки (\r\n\r\n)."""
    buffer = b""
    while b"\r\n\r\n" not in buffer:
        chunk = conn.recv(1024)
        if not chunk:
            break
        buffer += chunk
        if len(buffer) > 65536:
            raise ValueError("Headers too large")

    if b"\r\n\r\n" not in buffer:
        return None, b""

    header_bytes, _, rest = buffer.partition(b"\r\n\r\n")
    return header_bytes, rest


def parse_request_head(header_bytes):
    """Разбирает стартовую строку и заголовки в словарь."""
    text = header_bytes.decode("utf-8", errors="replace")
    lines = text.split("\r\n")
    if not lines or not lines[0].strip():
        raise ValueError("Empty request line")

    parts = lines[0].split(" ")
    if len(parts) != 3:
        raise ValueError("Malformed request line")

    method, raw_target, version = parts
    # Отделяем query string, если она есть
    path = raw_target.split("?", 1)[0]

    headers = {}
    for line in lines[1:]:
        if not line:
            continue
        if ":" not in line:
            raise ValueError("Malformed header line")
        key, value = line.split(":", 1)
        headers[key.strip().lower()] = value.strip()

    return method.upper(), path, version, headers


def read_body(conn, initial_data, content_length):
    """Дочитывает тело запроса ровно до content_length байт."""
    body = bytearray(initial_data[:content_length])
    while len(body) < content_length:
        remaining = content_length - len(body)
        chunk = conn.recv(min(4096, remaining))
        if not chunk:
            raise EOFError("Client disconnected before sending full body")
        body.extend(chunk)
    return bytes(body)


def handle_client(conn):
    """Обрабатывает одно клиентское соединение."""
    conn.settimeout(SOCKET_TIMEOUT)
    try:
        header_bytes, rest = read_headers(conn)
        if header_bytes is None:
            return

        method, path, version, headers = parse_request_head(header_bytes)

        # Сначала маршрутизация, и только потом чтение body
        handler, params, status, allowed_methods = find_route(path, method)

        if status == 404:
            conn.sendall(error_404(f"Path '{path}' not found"))
            return

        if status == 405:
            conn.sendall(error_405(allowed_methods))
            return

        body = b""
        if method == "POST":
            raw_length = headers.get("content-length", "0")
            try:
                content_length = int(raw_length)
                if content_length < 0:
                    raise ValueError
            except ValueError:
                conn.sendall(error_400("Invalid Content-Length"))
                return

            if content_length > 0:
                body = read_body(conn, rest, content_length)

        response = handler(params, body)
        conn.sendall(response)

    except ValueError as exc:
        conn.sendall(error_400(str(exc)))
    except socket.timeout:
        # Если клиент указал слишком большой Content-Length и перестал слать данные,
        # не зависаем, а возвращаем 408 и освобождаем сервер для следующего клиента.
        try:
            conn.sendall(error_408("Incomplete request body"))
        except OSError:
            pass
    except EOFError:
        try:
            conn.sendall(error_400("Incomplete request body"))
        except OSError:
            pass
    finally:
        conn.close()


def run_server(host=HOST, port=PORT):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        # Позволяет сразу перезапустить сервер на том же порту после Ctrl-C
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((host, port))
        server_socket.listen(5)
        print(f"Listening on http://{host}:{port}")

        while True:
            conn, _ = server_socket.accept()
            handle_client(conn)


if __name__ == "__main__":
    try:
        run_server()
    except KeyboardInterrupt:
        print("\nServer stopped.")
