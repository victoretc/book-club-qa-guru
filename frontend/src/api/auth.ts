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

export function uploadAvatar(blob: Blob): Promise<User> {
  const form = new FormData()
  form.append('file', blob, blob.type === 'image/png' ? 'avatar.png' : 'avatar.webp')
  // Content-Type не задаём: браузер сам добавит multipart-boundary.
  return apiRequest<User>('/auth/me/avatar', { method: 'POST', body: form })
}

export function deleteAvatar(): Promise<User> {
  return apiRequest<User>('/auth/me/avatar', { method: 'DELETE' })
}

export function requestLogout(): Promise<{ logout_url: string }> {
  return apiRequest<{ logout_url: string }>('/auth/logout', { method: 'POST' })
}

export function authLoginUrl(method: 'password' | 'email'): string {
  const path = method === 'email' ? '/auth/login/email' : '/auth/login'
  return `${API_BASE_URL}${path}`
}
