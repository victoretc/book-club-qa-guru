import { API_BASE_URL } from './client'

const AUTH_API_BASE = (import.meta.env.VITE_AUTH_API_BASE_URL || '/auth-api').replace(/\/$/, '')

export const LOGIN_FLOW = 'default-authentication-flow'
export const REGISTRATION_FLOW = 'book-club-registration'
export const EMAIL_FLOW = 'book-club-email-login'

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
  name: string
  email: string
  password: string
}

export interface RegisterResult {
  authorizeUrl: string
  verificationSent: boolean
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
  if (options.query) url += `?${options.query}`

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
    throw new AuthFlowError(errorMessage(data), response.status, data)
  }
  return { challenge: data }
}

async function answerFlow(
  flow: string,
  body: Record<string, unknown>,
): Promise<FlowChallenge | null> {
  const outcome = await requestFlow(flow, { body })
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

async function hasAuthentikSession(): Promise<boolean> {
  try {
    const response = await fetch(`${AUTH_API_BASE}/api/v3/core/users/me/`, {
      credentials: 'include',
      headers: { Accept: 'application/json' },
    })
    return response.ok
  } catch {
    return false
  }
}

export async function finishLogin(authorizeUrl: string): Promise<void> {
  if (!(await hasAuthentikSession())) {
    throw new AuthFlowError(
      'Сессия authentik не создалась. Проверьте прокси /auth-api и cookie.',
      0,
    )
  }
  window.location.assign(authorizeUrl)
}

export async function beginPasswordLogin(
  email: string,
  password: string,
): Promise<PasswordLoginResult> {
  const authorizeUrl = await fetchAuthorizeUrl()
  await resetFlow()
  let challenge: FlowChallenge | null = (await requestFlow(LOGIN_FLOW)).challenge ?? null
  if (!challenge) {
    if (await hasAuthentikSession()) return { authorizeUrl, challenge: null }
    throw new AuthFlowError('Сервис входа не вернул форму', 0)
  }

  if (challenge.component !== 'ak-stage-identification') {
    if (await hasAuthentikSession()) return { authorizeUrl, challenge: null }
    throw new AuthFlowError('Неожиданный шаг входа. Попробуйте ещё раз.', 0)
  }

  challenge = await answerFlow(LOGIN_FLOW, {
    component: 'ak-stage-identification',
    uid_field: email.trim().toLowerCase(),
  })

  if (!challenge) {
    throw new AuthFlowError('Сервис входа не запросил пароль', 0)
  }

  if (challenge.component === 'ak-stage-password') {
    challenge = await answerFlow(LOGIN_FLOW, {
      component: 'ak-stage-password',
      password,
    })
  }

  return { authorizeUrl, challenge }
}

export async function submitMfaCode(
  authorizeUrl: string,
  code: string,
): Promise<PasswordLoginResult> {
  const challenge = await answerFlow(LOGIN_FLOW, {
    component: 'ak-stage-authenticator-validate',
    code,
  })
  return { authorizeUrl, challenge }
}

export async function registerAccount(input: RegisterInput): Promise<RegisterResult> {
  const authorizeUrl = await fetchAuthorizeUrl()
  await resetFlow()
  // next сохраняется в plan: после подтверждения email flow сам вернёт
  // пользователя в OIDC-authorize и затем в приложение.
  const url = new URL(authorizeUrl)
  const relativeAuthorize = `${url.pathname}${url.search}`
  const challenge = (
    await requestFlow(REGISTRATION_FLOW, {
      query: `next=${encodeURIComponent(relativeAuthorize)}`,
    })
  ).challenge

  if (!challenge || challenge.component !== 'ak-stage-prompt') {
    if (await hasAuthentikSession()) return { authorizeUrl, verificationSent: false }
    throw new AuthFlowError('Сервис регистрации не вернул форму', 0)
  }

  const fields = Array.isArray(challenge.fields) ? (challenge.fields as PromptField[]) : []
  const payload: Record<string, unknown> = { component: 'ak-stage-prompt' }

  for (const field of fields) {
    const value = input[field.field_key as keyof RegisterInput]
    if (typeof value === 'string') {
      payload[field.field_key] = field.field_key === 'email' ? value.trim().toLowerCase() : value
    }
  }

  const next = await answerFlow(REGISTRATION_FLOW, payload)
  if (next?.component === 'ak-stage-email') {
    return { authorizeUrl, verificationSent: true }
  }

  return { authorizeUrl, verificationSent: false }
}

export async function beginEmailLogin(email: string): Promise<void> {
  const authorizeUrl = await fetchAuthorizeUrl()
  await resetFlow()
  const url = new URL(authorizeUrl)
  const relativeAuthorize = `${url.pathname}${url.search}`

  const challenge = (
    await requestFlow(EMAIL_FLOW, {
      query: `next=${encodeURIComponent(relativeAuthorize)}`,
    })
  ).challenge

  if (!challenge || challenge.component !== 'ak-stage-identification') {
    throw new AuthFlowError('Сервис входа не вернул форму', 0)
  }

  const next = await answerFlow(EMAIL_FLOW, {
    component: 'ak-stage-identification',
    uid_field: email.trim().toLowerCase(),
  })

  if (next?.component !== 'ak-stage-email') {
    throw new AuthFlowError('Не удалось отправить письмо. Попробуйте ещё раз.', 0)
  }
}
