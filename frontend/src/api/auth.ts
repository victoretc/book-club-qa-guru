import { API_BASE_URL, apiRequest } from './client'
import type { User, UserUpdatePayload } from '@/types/api'

export function fetchCurrentUser(signal?: AbortSignal): Promise<User> {
  return apiRequest<User>('/auth/me', {}, signal)
}

export function updateCurrentUser(payload: UserUpdatePayload): Promise<User> {
  return apiRequest<User>('/auth/me', {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
}

export function requestLogout(): Promise<{ logout_url: string }> {
  return apiRequest<{ logout_url: string }>('/auth/logout', { method: 'POST' })
}

export function authLoginUrl(method: 'password' | 'email'): string {
  const path = method === 'email' ? '/auth/login/email' : '/auth/login'
  return `${API_BASE_URL}${path}`
}
