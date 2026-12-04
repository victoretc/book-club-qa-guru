# Book Club QA Guru API

FastAPI + PostgreSQL + SQLModel + Alembic.

## Локальный запуск

```bash
# из корня репозитория: поднять только PostgreSQL
docker compose up -d db

cd backend
cp .env.example .env
poetry install
task migrate   # alembic upgrade head
task run       # миграции + uvicorn на :8000
```

`BOOK_CLUB_SEED_ON_STARTUP=true` наполняет базу демо-данными из `app/data/*.json`.
В проде выставь `false` и запускай `task seed` отдельно.

## Тесты

Тесты идут только против PostgreSQL, SQLite не используется. Задача сама
поднимает контейнер с базой и создаёт `bookclub_test`:

```bash
task test
```

Прямой запуск pytest требует поднятой базы и переменной окружения:

```bash
docker compose up -d --wait db
docker compose exec db createdb -U bookclub bookclub_test
BOOK_CLUB_TEST_DATABASE_URL=postgresql+psycopg://bookclub:bookclub@localhost:5432/bookclub_test poetry run pytest
```

## Миграции

```bash
task migration -- "add members table"
task migrate
```

Alembic читает `BOOK_CLUB_DATABASE_URL` через `app.config.settings`.
Схему в проде меняем только миграциями, `create_all()` не используется.

## Docker

```bash
docker compose up -d db      # только база
docker compose up -d --build # база + приложение
docker compose down          # остановить, данные остаются в volume
```

При старте контейнер применяет `alembic upgrade head`, затем запускает uvicorn.

## Авторизация через authentik

В `docker-compose.yml` уже подняты authentik, отдельная PostgreSQL для него и
Mailpit для писем. Blueprint `backend/docker/authentik/blueprints/book-club.yaml`
сам создаёт OIDC-приложение `book-club-api`, flow для входа по ссылке из письма
и flow регистрации `book-club-registration`.

```bash
cp .env.example .env          # из корня репозитория
docker compose up -d --build
```

- authentik: http://localhost:9000
- Mailpit (письма): http://localhost:8025
- администратор: `admin@bookclub.local` / `admin` (меняется в `.env`)

Первый запуск authentik занимает около минуты. Blueprint можно проверить в
**Admin interface → Blueprints**. Если blueprint меняли вручную, подождите
автоматическую проверку (до 60 минут) или перезапустите worker.

### Как проверить вход

1. Запустите фронтенд (`cd frontend && npm run dev`) и откройте
   http://localhost:5173 — модалка входа откроется по кнопке «Войти».
2. **Пароль:** форма на странице входа → `admin@bookclub.local` / `admin`.
   Fallback без кастомного UI: `GET /api/v1/auth/login`.
3. **Ссылка на почту:** вкладка «Ссылка на почту» → введите email → откройте
   письмо в Mailpit → перейдите по ссылке.
4. **Регистрация:** вкладка «Регистрация» → имя, email, пароль. Flow
   `book-club-registration` создаёт пользователя в authentik и сразу логинит.
5. После callback FastAPI ставит HttpOnly-cookie и возвращает на
   `BOOK_CLUB_AUTH_SUCCESS_REDIRECT` (в docker-compose — на фронтенд,
   `http://localhost:5173/`; без переменной — на `/`).
6. `GET /api/v1/auth/me` возвращает текущего пользователя.

Токен можно передавать и через `Authorization: Bearer <token>` — тот же JWT,
что лежит в cookie. `POST/PATCH/DELETE /api/v1/clubs` требуют авторизации,
чтение остаётся публичным.

### Кастомный UI входа и регистрации

Фронтенд не редиректит на страницу authentik для пароля. Он сам рисует формы
и общается с flow executor API через Vite-прокси `/auth-api`:

```ts
// vite.config.ts
server: {
  proxy: {
    '/auth-api': {
      target: 'http://localhost:9000',
      changeOrigin: true,
      rewrite: (path) => path.replace(/^\/auth-api/, ''),
    },
    // authentik после каждого шага flow отвечает 302 на /api/v3/...
    '/api/v3': {
      target: 'http://localhost:9000',
      changeOrigin: true,
    },
  },
}
```

`/api/v3` нужен потому, что браузерный `fetch` должен пройти redirect
authentik. С `redirect: 'manual'` браузер отдаёт opaque response без
`Location`, поэтому используется `redirect: 'follow'`.

Сценарии:

1. `GET /api/v1/auth/authorize-url` — FastAPI создаёт `state`, `nonce`, PKCE
   и возвращает URL OIDC-авторизации.
2. Вход по паролю: фронтенд проходит `default-authentication-flow` через
   `/auth-api/api/v3/flows/executor/default-authentication-flow/`.
   Если у пользователя включён TOTP, появляется шаг
   `ak-stage-authenticator-validate`.
3. Регистрация: фронтенд проходит `book-club-registration` через
   `/auth-api/api/v3/flows/executor/book-club-registration/`. Это enrollment
   flow с `ak-stage-prompt`, `user_write` и `user_login`.
4. Вход по ссылке: фронтенд отправляет email в flow
   `book-club-email-login`, письмо приходит в Mailpit. Ссылка из письма
   дооткрывает flow уже на стороне authentik.
5. После успешного flow фронтенд проверяет сессию запросом
   `/auth-api/api/v3/core/users/me/` и уходит на `authorization_url`.

Для локальной разработки cookie работает потому, что `localhost:5173` и
`localhost:9000` — один хост. В проде, если SPA и authentik на разных
поддоменах, выставьте `AUTHENTIK_COOKIE_DOMAIN=.example.com` и проксируйте
`/auth-api` и `/api/v3` с домена приложения на authentik.

### Настройки

| Переменная | По умолчанию | Назначение |
| --- | --- | --- |
| `BOOK_CLUB_AUTHENTIK_URL` | `http://localhost:9000` | публичный адрес authentik для браузера |
| `BOOK_CLUB_AUTHENTIK_INTERNAL_URL` | `http://localhost:9000` | адрес для discovery/token/JWKS из контейнера |
| `BOOK_CLUB_AUTHENTIK_CLIENT_ID` | `book-club-api` | client_id OIDC |
| `BOOK_CLUB_AUTHENTIK_CLIENT_SECRET` | `book-club-dev-secret` | client_secret OIDC |
| `BOOK_CLUB_AUTH_REDIRECT_URI` | `http://localhost:8000/api/v1/auth/callback` | callback, должен совпадать с blueprint |
| `BOOK_CLUB_AUTH_SUCCESS_REDIRECT` | `/` | куда вернуть браузер после входа (dev: `http://localhost:5173/`) |
| `BOOK_CLUB_AUTH_LOGOUT_REDIRECT` | `http://localhost:5173/` | куда вернуть после logout; должен совпадать с logout redirect URI в blueprint |
| `BOOK_CLUB_AUTH_SECRET` | dev-значение | подпись JWT приложения |
| `BOOK_CLUB_AUTH_SESSION_SECRET` | dev-значение | подпись сессионной cookie OIDC |

Для локального запуска FastAPI без контейнера оставьте оба адреса authentik
равными `http://localhost:9000`, а `BOOK_CLUB_AUTH_REDIRECT_URI` —
`http://localhost:8000/api/v1/auth/callback`.
