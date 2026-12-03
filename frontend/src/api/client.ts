const BASE_URL = import.meta.env.VITE_API_BASE_URL

export const API_BASE_URL = BASE_URL

export class ApiError extends Error {
  readonly status: number
  readonly payload: unknown

  constructor(message: string, status: number, payload: unknown = null) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.payload = payload
  }
}

interface ErrorDetail {
  message?: string
  unknown_categories?: string[]
  existing_slug?: string
}

function messageFromBody(body: unknown, status: number): string {
  if (typeof body === 'string' && body) return body

  if (body && typeof body === 'object' && 'detail' in body) {
    const { detail } = body as { detail: unknown }
    if (typeof detail === 'string') return detail
    if (Array.isArray(detail)) return 'Проверьте заполнение полей'
    if (detail && typeof detail === 'object') {
      const parsed = detail as ErrorDetail
      if (parsed.message) return parsed.message
    }
  }

  if (status === 401) return 'Нужно войти, чтобы продолжить'
  if (status === 404) return 'Клуб не найден'
  if (status === 409) return 'Такой клуб уже существует'
  return 'Не удалось получить ответ от сервера'
}

export async function apiRequest<T>(
  path: string,
  options: RequestInit = {},
  signal?: AbortSignal,
): Promise<T> {
  let response: Response

  try {
    response = await fetch(`${BASE_URL}${path}`, {
      ...options,
      signal,
      // Сессия живёт в httpOnly-cookie: без credentials браузер её не отправит.
      credentials: 'include',
      headers: {
        Accept: 'application/json',
        ...options.headers,
      },
    })
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') throw error
    throw new ApiError(
      'Не удалось связаться с сервером. Проверьте подключение и попробуйте снова',
      0,
    )
  }

  const isJson = response.headers.get('content-type')?.includes('application/json')
  const body: unknown = isJson ? await response.json() : await response.text()

  if (!response.ok) {
    throw new ApiError(messageFromBody(body, response.status), response.status, body)
  }

  return body as T
}
