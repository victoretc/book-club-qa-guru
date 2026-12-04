import { API_BASE_URL } from './client'

const AUTH_API_BASE = (import.meta.env.VITE_AUTH_API_BASE_URL || '/auth-api').replace(/\/$/, '')

export const LOGIN_FLOW = 'default-authentication-flow'
export const REGISTRATION_FLOW = 'book-club-registration'
export const EMAIL_FLOW = 'book-club-email-login'
export const EMAIL_REGISTRATION_FLOW = 'book-club-email-registration'
// Стандартный invalidation flow authentik: завершает текущую сессию IdP.
export const INVALIDATION_FLOW = 'default-invalidation-flow'

export interface FlowChallenge {
  component: string
  [key: string]: unknown
}

export interface PromptField {
  field_key: string
  label: string
  type: string
  required: boolean
  placeholder: string
  initial_value: string
  order: number
  sub_text: string
}

export class AuthFlowError extends Error {
  readonly status: number
  readonly payload: unknown

  constructor(message: string, status: number, payload: unknown = null) {
    super(message)
    this.name = 'AuthFlowError'
    this.status = status
    this.payload = payload
  }
}

/**
 * Незнакомую стадию flow (consent, MFA, captcha и т.п.) отдаём браузерному
 * исполнителю authentik — так рекомендует документация flow executor.
 * Навигация уже началась, поэтому UI не должен показывать ошибку.
 */
export class AuthRedirectError extends Error {
  constructor() {
    super('Redirecting to authentik')
    this.name = 'AuthRedirectError'
  }
}

interface FlowOutcome {
  challenge?: FlowChallenge
  redirect?: string
  done?: boolean
}

export interface PasswordLoginResult {
  authorizeUrl: string
  challenge: FlowChallenge | null
}

export interface RegisterInput {
  username: string
  password: string
}

export interface RegisterResult {
  authorizeUrl: string
  verificationSent: boolean
}

// Стадии, в которых пользователь отправляет данные формы: только для них
// response_errors означает ошибку ввода. У ak-stage-email там служебный
// код "email-sent" (это не ошибка), а у consent-стадии — отсутствующий токен.
const FORM_STAGES = new Set([
  'ak-stage-prompt',
  'ak-stage-identification',
  'ak-stage-password',
  'ak-stage-authenticator-validate',
])

// OWASP: при неудачном входе не уточняем, что именно неверно (никнейм или
// пароль) — иначе это позволяет перебирать существующих пользователей.
const INVALID_CREDENTIALS = 'Неверный никнейм или пароль'
const EMAIL_NOT_FOUND = 'Аккаунт с таким email не найден'

const PASSWORD_REQUIREMENTS =
  'Пароль слишком простой. Нужно не короче 8 символов; добавьте ещё слова, цифры или символы.'

const NICKNAME_TAKEN_PATTERN = /никнейм|username|already|занят/i
// authentik отдаёт текст zxcvbn («Password is too weak», «Add another word…»)
// или свой error_message политики пароля.
const PASSWORD_WEAK_PATTERN = /password|пароль|too weak|word|capitalization|символ|слаб/i

const CREDENTIAL_STAGES = new Set(['ak-stage-identification', 'ak-stage-password'])

function responseErrorTexts(challenge: FlowChallenge): string[] {
  const errors = challenge.response_errors
  if (!errors || typeof errors !== 'object') return []

  const texts: string[] = []
  for (const value of Object.values(errors as Record<string, unknown>)) {
    if (!Array.isArray(value)) continue

    for (const item of value) {
      if (!item || typeof item !== 'object') continue

      const { string: text, code } = item as { string?: unknown; code?: unknown }
      if (typeof text !== 'string' || code === 'email-sent') continue
      texts.push(text)
    }
  }
  return texts
}

function promptErrorMessage(challenge: FlowChallenge): string | null {
  const texts = responseErrorTexts(challenge)
  if (!texts.length) return null

  if (texts.some((text) => NICKNAME_TAKEN_PATTERN.test(text))) {
    return 'Этот никнейм уже занят'
  }
  if (texts.some((text) => PASSWORD_WEAK_PATTERN.test(text))) {
    return PASSWORD_REQUIREMENTS
  }
  return texts[0] ?? null
}

function formErrorMessage(challenge: FlowChallenge, flow: string): string | null {
  if (!FORM_STAGES.has(challenge.component)) return null

  if (CREDENTIAL_STAGES.has(challenge.component)) {
    if (responseErrorTexts(challenge).length === 0) return null
    return flow === EMAIL_FLOW ? EMAIL_NOT_FOUND : INVALID_CREDENTIALS
  }
  if (challenge.component === 'ak-stage-prompt') {
    return promptErrorMessage(challenge)
  }

  return responseErrorTexts(challenge)[0] ?? null
}

function flowErrorMessage(data: unknown, flow: string): string {
  if (data && typeof data === 'object' && 'component' in data) {
    const challenge = data as FlowChallenge
    if (CREDENTIAL_STAGES.has(challenge.component) && responseErrorTexts(challenge).length > 0) {
      return flow === EMAIL_FLOW ? EMAIL_NOT_FOUND : INVALID_CREDENTIALS
    }
  }

  return errorMessage(data)
}

function errorMessage(data: unknown): string {
  if (data && typeof data === 'object' && 'response_errors' in data) {
    const errors = (data as { response_errors?: unknown }).response_errors
    if (errors && typeof errors === 'object') {
      for (const value of Object.values(errors)) {
        if (Array.isArray(value) && value.length > 0) {
          const first = value[0] as { string?: unknown } | undefined
          if (first && typeof first.string === 'string') return first.string
        }
      }
    }
  }

  if (data && typeof data === 'object' && 'detail' in data) {
    const detail = (data as { detail?: unknown }).detail
    if (typeof detail === 'string') {
      if (detail.toLowerCase().includes('failed to update user')) {
        return 'Не удалось создать аккаунт. Возможно, этот email уже занят.'
      }
      return detail
    }
  }

  return 'Не удалось выполнить вход. Попробуйте ещё раз.'
}

async function requestFlow(
  flow: string,
  options: { body?: Record<string, unknown>; query?: string } = {},
): Promise<FlowOutcome> {
  let url = `${AUTH_API_BASE}/api/v3/flows/executor/${flow}/`
  // authentik читает next из параметра `query` — в нём лежит весь query-string,
  // с которым открыли flow. Если передать `?next=...` напрямую, executor его
  // проигнорирует: next не попадёт в письмо и flow завершится на /if/user/.
  if (options.query) url += `?query=${encodeURIComponent(options.query)}`

  const body = options.body
  let response: Response

  try {
    response = await fetch(url, {
      method: body ? 'POST' : 'GET',
      credentials: 'include',
      cache: 'no-store',
      // authentik отвечает 302 после каждого шага flow. Браузерный
      // redirect: 'manual' отдаёт opaque response без Location,
      // поэтому идём через follow, а /api/v3 проксируется в vite.config.
      redirect: 'follow',
      headers: {
        Accept: 'application/json',
        ...(body ? { 'Content-Type': 'application/json' } : {}),
      },
      body: body ? JSON.stringify(body) : undefined,
    })
  } catch {
    throw new AuthFlowError('Не удалось связаться с сервисом входа', 0)
  }

  const isJson = response.headers.get('content-type')?.includes('application/json')
  if (!isJson) {
    if (response.ok) return { done: true }
    throw new AuthFlowError('Сервис входа вернул неожиданный ответ', response.status)
  }

  const data = (await response.json()) as FlowChallenge
  if (!response.ok) {
    throw new AuthFlowError(flowErrorMessage(data, flow), response.status, data)
  }

  // authentik завершает flow редиректом не HTTP-статусом, а компонентом
  // xak-flow-redirect. Если это финальный редирект — flow готов, отдаём
  // управление finishLogin (он уйдёт на authorize и вернётся в приложение).
  // Нефинальный редирект (например, на настройку MFA) обработает fallback.
  if (
    (data.component === 'xak-flow-redirect' || data.component === 'ak-stage-redirect') &&
    data.final_redirect !== false
  ) {
    return { done: true }
  }

  // authentik отвечает 200 и на ошибки валидации prompt-формы (слабый пароль,
  // занятый email). Без этой проверки пользователь увидит «форма не пришла».
  const formError = formErrorMessage(data, flow)
  if (formError) {
    throw new AuthFlowError(formError, response.status, data)
  }

  return { challenge: data }
}

async function answerFlow(
  flow: string,
  body: Record<string, unknown>,
  query?: string,
): Promise<FlowChallenge | null> {
  const outcome = await requestFlow(flow, { body, query })
  return outcome.challenge ?? null
}

async function resetFlow(): Promise<void> {
  try {
    await fetch(`${AUTH_API_BASE}/flows/-/cancel/?next=/`, {
      credentials: 'include',
      redirect: 'manual',
      cache: 'no-store',
      headers: { Accept: 'application/json' },
    })
  } catch {
    // Старый plan не критичен: ниже всё равно начнём flow заново.
  }
}

/**
 * Явный вход/регистрация должны применяться к введённым данным, а не к уже
 * существующей сессии authentik: иначе flow с require_unauthenticated просто
 * вернёт старого пользователя. Инвалидируем сессию перед стартом.
 */
export async function invalidateAuthentikSession(): Promise<boolean> {
  try {
    const response = await fetch(`${AUTH_API_BASE}/api/v3/flows/executor/${INVALIDATION_FLOW}/`, {
      credentials: 'include',
      redirect: 'follow',
      cache: 'no-store',
      headers: { Accept: 'application/json' },
    })
    return response.ok
  } catch {
    // Сеть недоступна — вызывающий решает, что делать дальше.
    return false
  }
}

async function fetchAuthorizeUrl(): Promise<string> {
  let response: Response
  try {
    response = await fetch(`${API_BASE_URL}/auth/authorize-url`, {
      credentials: 'include',
      cache: 'no-store',
      headers: { Accept: 'application/json' },
    })
  } catch {
    throw new AuthFlowError('Не удалось начать вход', 0)
  }

  if (!response.ok) {
    throw new AuthFlowError('Не удалось начать вход', response.status)
  }

  const data = (await response.json()) as { authorization_url?: unknown }
  if (typeof data.authorization_url !== 'string') {
    throw new AuthFlowError('Сервер не вернул URL авторизации', response.status)
  }
  return data.authorization_url
}

/**
 * authentik требует, чтобы query-string запроса, с которым открыли flow,
 * передавался без изменений на каждом шаге (`?query=<query-string>` для API
 * и `?next=<path>` для браузерного flow). Иначе `next` теряется и после
 * подтверждения email flow уходит на служебный /if/user/ вместо authorize.
 */
function nextQuery(authorizeUrl: string): string {
  const url = new URL(authorizeUrl)
  return `next=${encodeURIComponent(`${url.pathname}${url.search}`)}`
}

export async function finishLogin(authorizeUrl: string): Promise<void> {
  window.location.assign(authorizeUrl)
}

/**
 * Незнакомую стадию отдаём встроенному UI authentik: он умеет все компоненты
 * (consent, captcha, MFA и т.д.). Ссылку строим от публичного origin authentik,
 * чтобы статика flow грузилась с него, а не с dev-сервера SPA.
 */
function startBrowserFlow(authorizeUrl: string, flow: string, query?: string): never {
  const origin = new URL(authorizeUrl).origin
  const suffix = query ? `?${query}` : ''
  window.location.assign(`${origin}/if/flow/${flow}/${suffix}`)
  throw new AuthRedirectError()
}

export async function beginPasswordLogin(
  identifier: string,
  password: string,
): Promise<PasswordLoginResult> {
  const authorizeUrl = await fetchAuthorizeUrl()
  const query = nextQuery(authorizeUrl)
  await invalidateAuthentikSession()
  await resetFlow()
  let challenge: FlowChallenge | null = (await requestFlow(LOGIN_FLOW, { query })).challenge ?? null
  if (!challenge) {
    // Flow уже завершён (сессия authentik есть) — уходим на authorize.
    return { authorizeUrl, challenge: null }
  }

  if (challenge.component !== 'ak-stage-identification') {
    startBrowserFlow(authorizeUrl, LOGIN_FLOW, query)
  }

  challenge = await answerFlow(
    LOGIN_FLOW,
    {
      component: 'ak-stage-identification',
      uid_field: identifier.trim(),
    },
    query,
  )

  if (!challenge) {
    throw new AuthFlowError('Сервис входа не запросил пароль', 0)
  }

  if (challenge.component === 'ak-stage-password') {
    challenge = await answerFlow(
      LOGIN_FLOW,
      {
        component: 'ak-stage-password',
        password,
      },
      query,
    )
  }

  if (
    challenge &&
    challenge.component !== 'ak-stage-authenticator-validate' &&
    challenge.component !== 'ak-stage-password'
  ) {
    startBrowserFlow(authorizeUrl, LOGIN_FLOW, query)
  }

  return { authorizeUrl, challenge }
}

export async function submitMfaCode(
  authorizeUrl: string,
  code: string,
): Promise<PasswordLoginResult> {
  const challenge = await answerFlow(
    LOGIN_FLOW,
    {
      component: 'ak-stage-authenticator-validate',
      code,
    },
    nextQuery(authorizeUrl),
  )
  return { authorizeUrl, challenge }
}

export async function registerAccount(input: RegisterInput): Promise<RegisterResult> {
  const authorizeUrl = await fetchAuthorizeUrl()
  const query = nextQuery(authorizeUrl)
  await invalidateAuthentikSession()
  await resetFlow()
  // next сохраняется в plan: после подтверждения email flow сам вернёт
  // пользователя в OIDC-authorize и затем в приложение.
  const challenge = (await requestFlow(REGISTRATION_FLOW, { query })).challenge

  if (!challenge || challenge.component !== 'ak-stage-prompt') {
    // Уже авторизованы или flow не enrollment — доводим вход через authorize.
    return { authorizeUrl, verificationSent: false }
  }

  const fields = Array.isArray(challenge.fields) ? (challenge.fields as PromptField[]) : []
  const payload: Record<string, unknown> = { component: 'ak-stage-prompt' }

  for (const field of fields) {
    const value = input[field.field_key as keyof RegisterInput]
    if (typeof value === 'string') {
      payload[field.field_key] = value
    }
  }

  const next = await answerFlow(REGISTRATION_FLOW, payload, query)
  if (next?.component === 'ak-stage-email') {
    return { authorizeUrl, verificationSent: true }
  }

  // Регистрация сразу залогинила пользователя — дальше authorize и callback.
  return { authorizeUrl, verificationSent: false }
}

export async function beginEmailLogin(email: string): Promise<void> {
  const normalized = email.trim().toLowerCase()
  const authorizeUrl = await fetchAuthorizeUrl()
  const query = nextQuery(authorizeUrl)
  await invalidateAuthentikSession()
  await resetFlow()

  try {
    const challenge = (await requestFlow(EMAIL_FLOW, { query })).challenge

    if (!challenge || challenge.component !== 'ak-stage-identification') {
      startBrowserFlow(authorizeUrl, EMAIL_FLOW, query)
    }

    const next = await answerFlow(
      EMAIL_FLOW,
      {
        component: 'ak-stage-identification',
        uid_field: normalized,
      },
      query,
    )

    if (next?.component === 'ak-stage-email') return
    throw new AuthFlowError(EMAIL_NOT_FOUND, 0)
  } catch (error) {
    // Такого email нет — ниже регистрируем его через отдельный enrollment flow.
    if (!(error instanceof AuthFlowError) || error.message !== EMAIL_NOT_FOUND) {
      throw error
    }
  }

  await resetFlow()

  const prompt = (await requestFlow(EMAIL_REGISTRATION_FLOW, { query })).challenge
  if (!prompt || prompt.component !== 'ak-stage-prompt') {
    startBrowserFlow(authorizeUrl, EMAIL_REGISTRATION_FLOW, query)
  }

  const next = await answerFlow(
    EMAIL_REGISTRATION_FLOW,
    {
      component: 'ak-stage-prompt',
      email: normalized,
    },
    query,
  )

  if (next?.component !== 'ak-stage-email') {
    startBrowserFlow(authorizeUrl, EMAIL_REGISTRATION_FLOW, query)
  }
}
