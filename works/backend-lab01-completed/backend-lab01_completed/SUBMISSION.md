# Отчёт

Заполните перед тем, как сдавать.

**ФИО:** [Укажите ваше ФИО]
**Группа:** [Укажите вашу группу]
**Дата:** 21.11.2026

## Что сделано

Отметьте что работает. Не отмечаете то, что не работает или почти работает. Засчитывается только полноценно завершенная контрольная точка.

- [x] M0: Code versioning
- [x] M1: Everything prior works
- [x] M2: GET and POST handlers
- [x] M3: Reading whole body
- [x] M4: POST method

## Как проверить

Команда, которую я должен выполнить, чтобы увидеть работу:

```powershell
py http_server.py
```

В другом терминале:

```powershell
curl.exe -i localhost:8000/hello/Danil
curl.exe -i localhost:8000/hello/%zz
curl.exe -i -X POST -d "hello" localhost:8000/messages
curl.exe -i localhost:8000/messages
```

Что должно появиться после неё:

```
HTTP/1.1 200 OK
Hello, Danil!

HTTP/1.1 400 Bad Request
400 Bad Request: Invalid percent-encoding: %zz

HTTP/1.1 201 Created
Saved: hello

HTTP/1.1 200 OK
hello
```

## Что не доделано



## Где застрял(а) и как решил(а)

При отправке POST-запроса с завышенным значением `Content-Length` сервер зависал в цикле `recv()`, ожидая недостающие байты, и не мог принимать следующие подключения. Решил проблему установкой таймаута на клиентский сокет (`conn.settimeout(2.0)`) и обработкой `socket.timeout` с возвратом ответа `408 Request Timeout` и закрытием соединения. Также вынес маршрутизацию до чтения тела запроса, чтобы не тратить время на чтение body для несуществующих путей или запрещённых методов.

## Источники

Официальная документация Python (`socket`).
