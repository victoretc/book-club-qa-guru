# frontend

This template should help get you started developing with Vue 3 in Vite.

## Recommended IDE Setup

[VS Code](https://code.visualstudio.com/) + [Vue (Official)](https://marketplace.visualstudio.com/items?itemName=Vue.volar) (and disable Vetur).

## Recommended Browser Setup

- Chromium-based browsers (Chrome, Edge, Brave, etc.):
  - [Vue.js devtools](https://chromewebstore.google.com/detail/vuejs-devtools/nhdogjmejiglipccpnnnanhbledajbpd)
  - [Turn on Custom Object Formatter in Chrome DevTools](http://bit.ly/object-formatters)
- Firefox:
  - [Vue.js devtools](https://addons.mozilla.org/en-US/firefox/addon/vue-js-devtools/)
  - [Turn on Custom Object Formatter in Firefox DevTools](https://fxdx.dev/firefox-devtools-custom-object-formatters/)

## Type Support for `.vue` Imports in TS

TypeScript cannot handle type information for `.vue` imports by default, so we replace the `tsc` CLI with `vue-tsc` for type checking. In editors, we need [Volar](https://marketplace.visualstudio.com/items?itemName=Vue.volar) to make the TypeScript language service aware of `.vue` types.

## Customize configuration

See [Vite Configuration Reference](https://vite.dev/config/).

## Project Setup

```sh
pnpm install
```

### Compile and Hot-Reload for Development

```sh
pnpm dev
```

### Type-Check, Compile and Minify for Production

```sh
pnpm build
```

### Run Unit Tests with [Vitest](https://vitest.dev/)

```sh
pnpm test:unit
```

### Lint with [ESLint](https://eslint.org/)

```sh
pnpm lint
```

## Авторизация

- Отдельной страницы входа нет: модалка открывается с любой страницы, а прямые
  ссылки `/login` и `/register` ведут на главную.
- Сессия хранится в HttpOnly-cookie, поэтому `VITE_API_BASE_URL` должен
  указывать на `localhost`, а не `127.0.0.1`: иначе SameSite-cookie не уйдёт
  на API. В dev это `http://localhost:8000/api/v1` (см. `.env.development`).
- Добавление клуба требует входа. После OIDC-редиректа приложение возвращает
  на исходную страницу и снова открывает форму добавления.
- Бэкенд после входа редиректит на `BOOK_CLUB_AUTH_SUCCESS_REDIRECT` —
  в docker-compose это `http://localhost:5173/`.
