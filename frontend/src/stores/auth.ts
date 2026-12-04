import { computed, shallowRef } from 'vue'
import { defineStore } from 'pinia'

import {
  authLoginUrl,
  deleteAvatar,
  fetchCurrentUser,
  requestLogout,
  updateCurrentUser,
  uploadAvatar,
} from '@/api/auth'
import { invalidateAuthentikSession } from '@/api/authentik'
import { ApiError } from '@/api/client'
import type { User, UserUpdatePayload } from '@/types/api'

const RETURN_TO_KEY = 'chitka:auth-return'
const RETURN_ACTION_ADD_CLUB = 'add-club'

export interface AuthReturnTo {
  path: string
  action?: typeof RETURN_ACTION_ADD_CLUB
}

function readReturnTo(): AuthReturnTo | null {
  try {
    const raw = sessionStorage.getItem(RETURN_TO_KEY)
    if (!raw) return null
    const parsed: unknown = JSON.parse(raw)
    if (!parsed || typeof parsed !== 'object' || !('path' in parsed)) return null
    const { path, action } = parsed as { path: unknown; action?: unknown }
    if (typeof path !== 'string' || !path.startsWith('/')) return null
    return {
      path,
      action: action === RETURN_ACTION_ADD_CLUB ? RETURN_ACTION_ADD_CLUB : undefined,
    }
  } catch {
    return null
  }
}

export const useAuthStore = defineStore('auth', () => {
  const user = shallowRef<User | null>(null)
  const loaded = shallowRef(false)
  const loading = shallowRef(false)
  const error = shallowRef<string | null>(null)

  let pending: Promise<void> | null = null

  const isAuthenticated = computed(() => user.value !== null)
  const displayName = computed(() => user.value?.name || user.value?.username || '')
  const initials = computed(() => displayName.value.trim().charAt(0).toUpperCase() || '?')

  async function load(): Promise<void> {
    if (pending) return pending

    loading.value = true
    error.value = null
    pending = fetchCurrentUser()
      .then((current) => {
        user.value = current
      })
      .catch((reason: unknown) => {
        user.value = null
        if (reason instanceof ApiError && reason.status === 401) return
        error.value = reason instanceof Error ? reason.message : 'Не удалось проверить сессию'
      })
      .finally(() => {
        loaded.value = true
        loading.value = false
        pending = null
      })

    return pending
  }

  function rememberReturnTo(path: string, action?: AuthReturnTo['action']): void {
    if (!path.startsWith('/') || path.startsWith('//')) return
    try {
      const payload: AuthReturnTo = { path, action }
      sessionStorage.setItem(RETURN_TO_KEY, JSON.stringify(payload))
    } catch {
      // sessionStorage может быть недоступен в приватном режиме — не критично.
    }
  }

  function consumeReturnTo(): AuthReturnTo | null {
    const target = readReturnTo()
    try {
      sessionStorage.removeItem(RETURN_TO_KEY)
    } catch {
      // ignore
    }
    return target
  }

  function startLogin(method: 'password' | 'email', returnTo?: string): void {
    if (returnTo) rememberReturnTo(returnTo)
    window.location.assign(authLoginUrl(method))
  }

  async function updateProfile(payload: UserUpdatePayload): Promise<User> {
    try {
      const updated = await updateCurrentUser(payload)
      user.value = updated
      return updated
    } catch (reason) {
      if (reason instanceof ApiError && reason.status === 401) {
        user.value = null
      }
      throw reason
    }
  }

  async function changeAvatar(blob: Blob): Promise<User> {
    try {
      const updated = await uploadAvatar(blob)
      user.value = updated
      return updated
    } catch (reason) {
      if (reason instanceof ApiError && reason.status === 401) user.value = null
      throw reason
    }
  }

  async function removeAvatar(): Promise<User> {
    try {
      const updated = await deleteAvatar()
      user.value = updated
      return updated
    } catch (reason) {
      if (reason instanceof ApiError && reason.status === 401) user.value = null
      throw reason
    }
  }

  async function logout(): Promise<void> {
    let logoutUrl: string | null = null
    try {
      logoutUrl = (await requestLogout()).logout_url
    } catch {
      // Куку всё равно сбрасываем локально — сетевые ошибки не должны
      // оставлять UI в состоянии «вошёл».
    }

    user.value = null
    loaded.value = true
    consumeReturnTo()

    // Завершаем сессию authentik через API, не уходя на его страницы:
    // RP-initiated logout показывает экран authentik на время редиректа.
    if (await invalidateAuthentikSession()) {
      window.location.assign('/')
      return
    }

    // API недоступен — остаётся стандартный end-session.
    if (logoutUrl) window.location.assign(logoutUrl)
  }

  return {
    user,
    loaded,
    loading,
    error,
    isAuthenticated,
    displayName,
    initials,
    load,
    rememberReturnTo,
    consumeReturnTo,
    startLogin,
    updateProfile,
    changeAvatar,
    removeAvatar,
    logout,
  }
})
