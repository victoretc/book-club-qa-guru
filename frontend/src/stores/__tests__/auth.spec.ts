import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { fetchCurrentUser, updateCurrentUser } from '@/api/auth'
import { ApiError } from '@/api/client'
import { useAuthStore } from '@/stores/auth'
import type { User } from '@/types/api'

vi.mock('@/api/auth', () => ({
  fetchCurrentUser: vi.fn<() => Promise<User>>(),
  updateCurrentUser: vi.fn<() => Promise<User>>(),
  uploadAvatar: vi.fn<() => Promise<User>>(),
  deleteAvatar: vi.fn<() => Promise<User>>(),
  requestLogout: vi.fn<() => Promise<{ logout_url: string }>>(),
  authLoginUrl: (method: string) => `http://api.test/auth/${method}`,
}))

const fetchCurrentUserMock = vi.mocked(fetchCurrentUser)
const updateCurrentUserMock = vi.mocked(updateCurrentUser)

function user(): User {
  return {
    id: 1,
    email: 'tester@example.com',
    username: 'tester',
    name: 'Тестировщик',
    avatar_url: null,
    is_active: true,
    created_at: '2026-01-01T00:00:00Z',
    last_login_at: null,
  }
}

describe('useAuthStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    sessionStorage.clear()
    vi.clearAllMocks()
  })

  it('загружает пользователя и считает сессию активной', async () => {
    fetchCurrentUserMock.mockResolvedValue(user())
    const auth = useAuthStore()

    await auth.load()

    expect(auth.isAuthenticated).toBe(true)
    expect(auth.loaded).toBe(true)
    expect(auth.displayName).toBe('Тестировщик')
    expect(auth.initials).toBe('Т')
    expect(auth.error).toBeNull()
  })

  it('на 401 остаётся анонимным без ошибки', async () => {
    fetchCurrentUserMock.mockRejectedValue(new ApiError('Нужно войти', 401))
    const auth = useAuthStore()

    await auth.load()

    expect(auth.isAuthenticated).toBe(false)
    expect(auth.loaded).toBe(true)
    expect(auth.error).toBeNull()
  })

  it('запоминает и отдаёт адрес возврата один раз', () => {
    const auth = useAuthStore()

    auth.rememberReturnTo('/clubs/chistyy-kod', 'add-club')

    expect(auth.consumeReturnTo()).toEqual({
      path: '/clubs/chistyy-kod',
      action: 'add-club',
    })
    expect(auth.consumeReturnTo()).toBeNull()
  })

  it('не запоминает небезопасный адрес возврата', () => {
    const auth = useAuthStore()

    auth.rememberReturnTo('https://evil.example/login')

    expect(auth.consumeReturnTo()).toBeNull()
  })

  it('обновляет профиль и сохраняет новые данные в сторе', async () => {
    fetchCurrentUserMock.mockResolvedValue(user())
    updateCurrentUserMock.mockResolvedValue({ ...user(), name: 'Новое имя' })
    const auth = useAuthStore()
    await auth.load()

    const updated = await auth.updateProfile({ name: 'Новое имя' })

    expect(updateCurrentUserMock).toHaveBeenCalledWith({ name: 'Новое имя' })
    expect(updated.name).toBe('Новое имя')
    expect(auth.user?.name).toBe('Новое имя')
  })

  it('сбрасывает пользователя, если профиль обновить не удалось из-за 401', async () => {
    fetchCurrentUserMock.mockResolvedValue(user())
    updateCurrentUserMock.mockRejectedValue(new ApiError('Нужно войти', 401))
    const auth = useAuthStore()
    await auth.load()

    await expect(auth.updateProfile({ name: 'Новое имя' })).rejects.toBeInstanceOf(ApiError)
    expect(auth.isAuthenticated).toBe(false)
  })
})
