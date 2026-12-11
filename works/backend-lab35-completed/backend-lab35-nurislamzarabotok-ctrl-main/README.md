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

<!-- lab 35 instructions below -->

---

# Lab 35: Deploy only what passed the tests, and roll back

Today, after lab 34. Deadline: **Thu 10.12, 23:59**. Do lab 34 first: you need your service on Render.

In lab 34 every push to `main` went online at once, even a broken one. Today GitHub runs your tests on every push, and Render deploys only a commit whose tests passed. And when a bad version gets online anyway, you go back to the previous one in two clicks.

| Part | What | Min |
|---|---|---|
| 0 | Bring lab 34 here, point Render at this repository | 10 |
| A | Tests on GitHub | 15 |
| B | Render waits for green | 10 |
| C | Versions: CHANGELOG and tags | 15 |
| D | Roll back | 10 |

## 0. Bring lab 34 here (10 min)

- [ ] Clone this repository.
- [ ] Copy from your lab 34 folder: `app/`, `docs/`, `migrations/`, `alembic.ini`, `service.py`, `ARCHITECTURE.md`, `requirements.txt`, `pytest.ini`, `.python-version`, `.env.example`, `.env` (and `locustfile.py`, `results/` if you have them).
- [ ] Do not copy `tests/`, `bench.py`, `conftest.py`, `make_admin.py`, `.gitignore`, `uploads/`, `.git`, `.venv` or `.db` files.
- [ ] Copy the top part of your lab 34 README over the first 3 lines of this one.
- [ ] `pytest`: only `test_18_ci.py` fails.
- [ ] `git add .`, `git commit -m "Lab 34 code"`, `git push`.
- [ ] Render, your web service, **Settings**, **Build & Deploy**: change the repository to `kilc-po25/backend-lab35-<your login>`, branch `main`. Save. Render deploys from the new repository.
- [ ] When it is live: `/health` shows the commit you just pushed. Your address and your database stay the same.

## Part A. Tests on GitHub (15 min)

GitHub Actions is a computer at GitHub that runs commands for you on every push. You write the commands in a YAML file in `.github/workflows/`.

- [ ] `git switch -c ci`
- [ ] Make `.github/workflows/tests.yml`:

```yaml
name: tests

on:
  push:
    branches: [main]
  pull_request:

jobs:
  pytest:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-python@v6
        with:
          python-version-file: .python-version
          cache: pip
      - run: pip install -r requirements.txt
      - run: pytest
```

- [ ] `pytest tests/test_18_ci.py -k workflow`: 3 passed
- [ ] Commit, push, open a PR from `ci`. Do not merge yet. Under the PR wait for **tests / pytest**: a yellow dot, then a green check. Click **Details** and find your tests in the log.
- [ ] Break it on purpose: in `app/main.py` change `/health` to return `"status": "fine"`. Commit, push. The check turns red. Open **Details** and find the failing test.
- [ ] Put `"ok"` back, commit, push. Green again. Now merge the PR.

> **Как читать YAML.** Отступы значат вложенность, как в Python. `on:` говорит когда: при push в `main` и при каждом PR. `jobs:` говорит что: на чистой Ubuntu скачать ваш код (`checkout`), поставить Python из `.python-version`, поставить пакеты и запустить `pytest`. Тот же порядок, что вы делаете руками на новом компьютере.
>
> **Зачем это, если тесты есть у меня.** У вас тесты проходят, потому что у вас есть `.env`, нужные пакеты и старый `test.db`. Компьютер GitHub пустой: если вы забыли пакет в `requirements.txt` или файл в git, он это покажет. Render упал бы точно так же.

## Part B. Render waits for green (10 min)

- [ ] Render, your web service, **Settings**, **Auto-Deploy**: choose **After CI Checks Pass**. Save.
- [ ] Try it: on `main` change something small and safe (a word in a docstring). Commit, push. Watch two pages: GitHub **Actions** runs the tests; only after the green check Render starts the deploy. `/health` shows the new commit.

> **Что изменилось.** Раньше: push в `main` и сразу деплой. Теперь: push, тесты на GitHub, и только если они зелёные, деплой. Красный коммит Render пропускает, в сети остаётся последняя хорошая версия.
>
> **Deploy hook.** Есть второй способ: секретный адрес (Settings, Deploy Hook), который запускает деплой, и последний шаг workflow вызывает его `curl`. Так делают, когда нужна своя логика перед деплоем. Для этого адрес кладут в секреты репозитория, а их может менять только администратор. Нам хватает After CI Checks Pass.

## Part C. Versions: CHANGELOG and tags (15 min)

A version number says which code is online, in words people understand: `1.0.0`, `1.1.0`. A tag is a name on one commit, so you can always find the code of `v1.0.0`.

- [ ] `git switch -c v1.1`
- [ ] In `app/main.py`, a constant before `app = FastAPI(...)`, and use it there and in `/health`:

```python
VERSION = "1.1.0"                    # the same as the newest version in CHANGELOG.md

app = FastAPI(title=settings.app_name, version=VERSION, ...)
```

```python
    return {"status": "ok", "version": VERSION, "commit": ...}   # keep your other fields
```

- [ ] A new route in `app/main.py`: the bare address opens the docs. Now `https://<name>.onrender.com` on a phone is not a 404.

```python
from fastapi.responses import RedirectResponse


@app.get("/", include_in_schema=False)
def root():
    """The bare address opens the docs, so a phone never sees a 404."""
    return RedirectResponse("/docs")
```

- [ ] Make `CHANGELOG.md`. The newest version on top, one line per change, in words a user understands:

```markdown
# Changelog

## v1.1.0 (2026-12-08)

- Added: the bare address `/` opens `/docs`.
- Added: `/health` shows the version.

## v1.0.0 (2026-12-08)

- The API on Render with Postgres: sign up, log in, items, actions, live actions over WebSocket.
- Tests run on GitHub for every push and pull request; Render deploys only after they pass.
```

Write your own service in the v1.0.0 lines.

- [ ] `pytest tests/test_18_ci.py -k "changelog or newest_version or bare"`: 3 passed
- [ ] Tag the code that is online now as v1.0.0. It is the last commit on `main`:

```bash
git tag -a v1.0.0 main -m "First version on Render"
git push origin v1.0.0
```

- [ ] Commit, push, PR from `v1.1`, wait for green, merge. When Render is live: `/` opens the docs, `/health` says `"version": "1.1.0"`.
- [ ] `git switch main`, `git pull`, then tag it:

```bash
git tag -a v1.1.0 -m "The bare address opens /docs"
git push origin v1.1.0
```

- [ ] On GitHub: **Releases**, **Draft a new release**, choose the tag `v1.1.0`, paste its CHANGELOG lines, **Publish release**.
- [ ] `pytest`: everything passes.

> **Три числа.** `1.1.0` это MAJOR.MINOR.PATCH. PATCH (1.1.**1**): исправили ошибку. MINOR (1.**2**.0): добавили новое, старые клиенты работают как раньше. MAJOR (**2**.0.0): сломали старых клиентов, например убрали поле. Помните `/api/v1` из lab 31: с MAJOR 2 появляется `/api/v2`.
>
> **CHANGELOG пишут для людей.** Не «fix», не «update main.py», а что изменилось для того, кто пользуется API.

## Part D. Roll back (10 min)

Version 1.1.0 is online. Pretend it has a bad bug and must go away now, faster than you can fix the code.

- [ ] Render, your web service, **Events** (or **Deploys**): find the deploy before the newest one, **Rollback**, confirm.
- [ ] When it is live: `/health` says `"version": "1.0.0"` and the old commit; `/` gives 404 again. Your users and items are still there: a rollback changes the code, not the database.
- [ ] Rollback turns auto-deploy off. **Settings**, **Auto-Deploy**: **After CI Checks Pass** again.
- [ ] Go forward: **Manual Deploy**, **Deploy latest commit**. `/health` says `1.1.0` again.

> **Почему откат, а не исправление.** Исправить, проверить и задеплоить занимает полчаса, откат занимает минуту. Сначала откатили, пользователи снова работают, потом спокойно чините.
>
> **Чего откат не возвращает.** Базу данных. Если новая версия добавила миграцию, старый код работает с уже изменённой таблицей. Поэтому миграции делают так, чтобы старый код их пережил: новые столбцы с значением по умолчанию, ничего не удалять сразу. На бесплатном Render можно откатиться только на два последних деплоя.

## Hand in by Thu 10.12, 23:59

- [ ] `REPORT.md` filled in
- [ ] `pytest`: everything passes, and the last check on `main` on GitHub is green
- [ ] Tags `v1.0.0` and `v1.1.0` pushed, release v1.1.0 published
- [ ] Render: Auto-Deploy is After CI Checks Pass, `/health` says `1.1.0`
