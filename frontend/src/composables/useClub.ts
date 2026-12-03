import { readonly, shallowRef, watch } from 'vue'

import { getClub } from '@/api/clubs'
import { ApiError } from '@/api/client'
import type { Club } from '@/types/api'

export function useClub(slug: () => string) {
  const club = shallowRef<Club | null>(null)
  const loading = shallowRef(true)
  const error = shallowRef<string | null>(null)
  const notFound = shallowRef(false)

  let controller: AbortController | null = null

  async function load(): Promise<void> {
    controller?.abort()
    const current = new AbortController()
    controller = current
    loading.value = true
    error.value = null
    notFound.value = false

    try {
      club.value = await getClub(slug(), current.signal)
    } catch (reason) {
      if (reason instanceof DOMException && reason.name === 'AbortError') return
      club.value = null
      if (reason instanceof ApiError && reason.status === 404) {
        notFound.value = true
      } else {
        error.value = reason instanceof Error ? reason.message : 'Не удалось загрузить клуб'
      }
    } finally {
      if (controller === current) {
        controller = null
        loading.value = false
      }
    }
  }

  watch(slug, load, { immediate: true })

  return {
    club: readonly(club),
    loading: readonly(loading),
    error: readonly(error),
    notFound: readonly(notFound),
    reload: load,
  }
}
