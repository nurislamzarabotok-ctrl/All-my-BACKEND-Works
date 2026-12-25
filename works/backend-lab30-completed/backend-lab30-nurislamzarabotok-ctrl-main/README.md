# Live Auction API

An auction API where users create lots, place bids, and watch new bids arrive live over WebSockets.

Live: https://live-auction-nurislam.onrender.com

## How to run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
alembic upgrade head
fastapi dev app/main.py
```

Run tests:

```bash
pytest
```

<!-- lab 30 instructions below -->

---

# Lab 30: A web client for your API

In class Thu 10.12, parts 0 to D. Parts E and F at home. Deadline: **Sat 12.12, 23:59**.

So far only `/docs`, Bruno and the tests called your API. Today a real page does: a phone opens it, logs in, sees the items and gets new actions live. It is one HTML file with JavaScript, and your API serves it at `/web/`.

The page in `web/index.html` is already laid out for the auction: a login form, a list, a form for a new item, an item with its actions. The examples are for lots and bids; change the words and fields to yours.

| Part | What | Min |
|---|---|---|
| 0 | Bring your code | 5 |
| A | The API serves the page | 5 |
| B | Log in with fetch | 15 |
| C | The list of items | 10 |
| D | New actions live over WebSocket | 15 |
| E | CORS: the page on another address (at home) | 10 |
| F | On Render, from a phone (at home) | 5 |

## 0. Bring your code (5 min)

- [ ] Clone this repository.
- [ ] Copy from your lab 35 folder (or lab 34): `app/`, `docs/`, `migrations/`, `alembic.ini`, `service.py`, `ARCHITECTURE.md`, `requirements.txt`, `pytest.ini`, `.python-version`, `.env.example`, `.env`, and from lab 35 also `.github/` and `CHANGELOG.md`.
- [ ] Do not copy `tests/`, `bench.py`, `conftest.py`, `make_admin.py`, `.gitignore`, `web/`, `uploads/`, `.git`, `.venv` or `.db` files.
- [ ] Copy the top part of that README over the first 3 lines of this one.
- [ ] `git add .`, `git commit -m "Lab 35 code"`, `git push`. Then `git switch -c web`.
- [ ] In `web/index.html`, change `ITEMS` and `ACTIONS` at the top of the `<script>` to your words from `service.py`, and the headings and placeholders in the HTML to your items.

## Part A. The API serves the page (5 min)

- [ ] In `app/main.py`, after the `include_router` lines:

```python
from pathlib import Path

from fastapi.staticfiles import StaticFiles

WEB = Path(__file__).resolve().parent.parent / "web"
app.mount("/web", StaticFiles(directory=WEB, html=True), name="web")   # the web client: /web/
```

- [ ] `fastapi dev app/main.py`, open http://127.0.0.1:8000/web/. You see the login form. Nothing works yet.
- [ ] Open the browser's developer tools (F12): **Console** shows JavaScript errors, **Network** shows every request the page makes. Keep them open all lesson.
- [ ] `pytest tests/test_19_web.py -k served`: 1 passed

> **Что такое StaticFiles.** Обычный маршрут FastAPI считает ответ кодом. StaticFiles просто отдаёт файлы из папки как есть: HTML, картинки, JavaScript. `html=True` значит: на адрес `/web/` отдать `index.html`.

## Part B. Log in with fetch (15 min)

`fetch` is how JavaScript sends a request. `await` waits for the answer, like `await` in your WebSocket route.

- [ ] Under `// Part B:` in the `<script>`, add one function that every request goes through. It puts the token into the header, sends JSON, and turns an error answer into a message:

```javascript
// Every request goes through here: the token goes into the Authorization header.
async function call(path, { method = "GET", json, form } = {}) {
  const headers = {};
  if (token) headers["Authorization"] = `Bearer ${token}`;
  let body;
  if (json !== undefined) {
    headers["Content-Type"] = "application/json";
    body = JSON.stringify(json);
  }
  if (form !== undefined) body = new URLSearchParams(form);   // like a form: for /auth/token
  const r = await fetch(API + path, { method, headers, body });
  const data = r.status === 204 ? null : await r.json().catch(() => null);
  if (r.status === 401 && token) {
    logOut();
    throw new Error("Your session ended: log in again.");
  }
  if (!r.ok) {
    const detail = data && data.detail;
    throw new Error(Array.isArray(detail) ? `${r.status}: ${detail[0].msg}` : `${r.status}: ${detail || "error"}`);
  }
  return data;
}
```

- [ ] Log in, log out, and show the main part:

```javascript
async function logIn(name, password) {
  const data = await call("/auth/token", { method: "POST", form: { username: name, password } });
  token = data.access_token;
  sessionStorage.setItem("token", token);
  sessionStorage.setItem("name", name);
  showMain();
}

function logOut() {
  token = null;
  sessionStorage.clear();
  if (socket) socket.close();
  $("login-box").hidden = false;
  $("items-box").hidden = true;
  $("item-box").hidden = true;
  $("logout").hidden = true;
  $("who").textContent = "";
}

async function showMain() {
  $("login-box").hidden = true;
  $("items-box").hidden = false;
  $("logout").hidden = false;
  $("who").textContent = sessionStorage.getItem("name");
}
```

- [ ] And the buttons. At the very end of the `<script>`:

```javascript
$("login-form").onsubmit = (e) => {
  e.preventDefault();                       // do not reload the page
  const f = e.target;
  say("");
  logIn(f.elements.username.value, f.elements.password.value).catch((err) => say(err.message));
};

$("signup").onclick = async () => {
  const f = $("login-form");
  say("");
  try {
    await call("/users", { method: "POST", json: { name: f.elements.username.value, password: f.elements.password.value } });
    await logIn(f.elements.username.value, f.elements.password.value);
  } catch (err) {
    say(err.message);
  }
};

$("logout").onclick = logOut;

if (token) showMain().catch((e) => say(e.message));
```

- [ ] Reload the page. Sign up a new user: your name appears at the top. In **Network**, click `token` and find the `access_token` in **Response**.
- [ ] Log out, log in with a wrong password: `401: ...` in red.
- [ ] `pytest tests/test_19_web.py -k token`: 1 passed

> **Почему `sessionStorage`.** Токен нужно где-то держать, чтобы после перезагрузки страницы не входить заново. `sessionStorage` живёт, пока открыта вкладка. Пароль не храним нигде: он нужен только один раз, чтобы получить токен.
>
> **Почему вход через `form`, а остальное через `json`.** `/auth/token` из lab 14 принимает форму (`OAuth2PasswordRequestForm`), как кнопка Authorize в `/docs`. Все остальные маршруты принимают JSON.

## Part C. The list of items (10 min)

- [ ] Under `// Part C:`:

```javascript
async function loadItems() {
  const items = await call(`/${ITEMS}?limit=50`);
  const list = $("items");
  list.replaceChildren();
  for (const item of items) {
    const li = document.createElement("li");
    const button = document.createElement("button");
    button.textContent = `${item.title}, from ${item.start_price} (${item.owner})`;   // textContent: text, never HTML
    button.onclick = () => openItem(item).catch((e) => say(e.message));
    li.append(button);
    list.append(li);
  }
}
```

Use your item's fields instead of `title`, `start_price`, `owner`.

- [ ] At the end of `showMain()`, add `await loadItems();`.
- [ ] The new item form, at the end of the `<script>` before `if (token)`:

```javascript
$("new-item").onsubmit = async (e) => {
  e.preventDefault();
  const f = e.target;
  try {
    await call(`/${ITEMS}`, { method: "POST", json: { title: f.elements.title.value, start_price: Number(f.elements.start_price.value) } });
    f.reset();
    await loadItems();
  } catch (err) {
    say(err.message);
  }
};
```

The JSON must have the same fields as `NEW_ITEM` in `service.py`; the `name=` of the inputs in the HTML too.

- [ ] Make an item whose title is `<b>hi</b>`. On the page it must show `<b>hi</b>` as text, not bold.
- [ ] `pytest tests/test_19_web.py -k html`: 1 passed

> **Никогда `innerHTML` с чужим текстом.** Если вставить название через `innerHTML`, браузер выполнит его как HTML. Название `<img src=x onerror=...>` запустит чужой JavaScript у каждого, кто откроет список, и он заберёт токен из `sessionStorage`. Это XSS. `textContent` всегда показывает текст как текст.

## Part D. New actions live over WebSocket (15 min)

The history comes once with `fetch`. New actions come over the WebSocket from lab 19, and new actions are sent there too, so everyone watching gets them.

- [ ] Under `// Part D:`:

```javascript
function addAction(action) {
  const li = document.createElement("li");
  li.textContent = `${action.author}: ${action.amount}`;
  $("actions").append(li);
}

async function openItem(item) {
  openId = item.id;
  $("item-box").hidden = false;
  $("item-title").textContent = item.title;
  $("item-info").textContent = `Start price ${item.start_price}, by ${item.owner}`;
  const actions = await call(`/${ITEMS}/${item.id}/${ACTIONS}`);    // history: fetch
  $("actions").replaceChildren();
  actions.forEach(addAction);
  watch(item.id);                                                  // new ones: WebSocket
}

function watch(id) {
  if (socket) socket.close();
  const http = API.startsWith("http") ? API : location.origin + API;
  const url = http.replace(/^http/, "ws") + `/ws/${ITEMS}/${id}?token=${encodeURIComponent(token)}`;
  socket = new WebSocket(url);
  socket.onmessage = (e) => {
    const event = JSON.parse(e.data);
    if (event.type === "bid" && event.lot_id === openId) addAction(event);
    if (event.type === "join" || event.type === "leave") $("online").textContent = `Watching now: ${event.online}`;
    if (event.type === "error") say(event.detail);
  };
  socket.onclose = (e) => {
    if (e.code === 1008) say("The server closed the live connection: log in again.");
  };
}
```

Check your `app/routers/ws.py`: the event type (`"bid"`), the fields (`author`, `amount`, `lot_id`) and the address must be the ones your server sends.

- [ ] The action form, before `if (token)`:

```javascript
$("new-action").onsubmit = (e) => {
  e.preventDefault();
  const f = e.target;
  if (!socket || socket.readyState !== WebSocket.OPEN) return say("Not connected yet, try again in a second.");
  socket.send(JSON.stringify({ amount: Number(f.elements.amount.value) }));
  f.reset();
};
```

- [ ] Open the page in two windows (the second one private, so it has its own `sessionStorage`), log in as two users, open the same item. An action in one window appears in the other at once, and "Watching now" says 2.
- [ ] `pytest tests/test_19_web.py -k websocket`: 1 passed

> **`ws://` и `wss://`.** На вашем компьютере адрес `http://...`, и WebSocket открывается на `ws://...`. На Render адрес `https://...`, и WebSocket должен быть `wss://...`, иначе браузер его запретит. `replace(/^http/, "ws")` делает и то, и другое: `http` становится `ws`, `https` становится `wss`.

## Part E. CORS: the page on another address (10 min, at home)

In real projects the page often lives on another address than the API. Try it: open `web/index.html` with **Live Server** in VS Code (right click, **Open with Live Server**). It opens on `http://127.0.0.1:5500`, and the page calls your API on port 8000.

- [ ] Log in. It fails. The Console says: `blocked by CORS policy`.
- [ ] In `app/config.py`:

```python
    cors_origins: list[str] = ["http://127.0.0.1:5500", "http://localhost:5500"]   # pages on other addresses that may call the API
```

and in `.env.example`: `CORS_ORIGINS=["http://127.0.0.1:5500","http://localhost:5500"]`.

- [ ] In `app/main.py`, after the `include_router` lines:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,      # only these pages may read our answers in a browser
    allow_methods=["*"],
    allow_headers=["*"],                      # Authorization and Content-Type
)
```

- [ ] Restart the server. Log in from the Live Server page: it works. In **Network** find an `OPTIONS` request just before the GET of your items: the browser asked first, because that request carries the token.
- [ ] `pytest tests/test_19_web.py`: 7 passed

> **Что такое CORS.** Браузер не даёт странице с одного адреса читать ответы с другого адреса, пока сервер сам не скажет «этому адресу можно». Иначе любой сайт, который вы открыли, мог бы тихо читать ваш API от вашего имени. Заголовок `Access-Control-Allow-Origin` и есть этот ответ сервера.
>
> **CORS не защищает API.** Это правило браузера, а не сервера. Bruno, curl и Python вообще не смотрят на CORS: защищают токен, проверка владельца и лимиты из прошлых лаб. И никогда не пишите `allow_origins=["*"]` вместе с токенами: это «любой сайт может».

## Part F. On Render, from a phone (5 min, at home)

- [ ] `pytest`: everything passes. Commit, push, PR from `web`, wait for the green check, merge.
- [ ] Render, your web service, **Settings**, **Build & Deploy**: repository `kilc-po25/backend-lab30-<your login>`, branch `main`. Save. The address and the database stay the same.
- [ ] On your phone: `https://<name>.onrender.com/web/`. Log in, open an item; make an action from your computer and watch it appear on the phone.

On Render the page and the API have the same address, so CORS is not needed there.

## Hand in by Sat 12.12, 23:59

- [ ] `REPORT.md` filled in
- [ ] `pytest`: everything passes
- [ ] `/web/` works on Render
