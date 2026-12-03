import { shallowRef, watch } from 'vue'

import { listClubs } from '@/api/clubs'
import type { Club } from '@/types/api'

const DEBOUNCE_MS = 250

interface UseClubsOptions {
  category: () => string | null
  query: () => string
  participating?: () => boolean
}

export function useClubs(options: UseClubsOptions) {
  const clubs = shallowRef<Club[]>([])
  const total = shallowRef(0)
  const loading = shallowRef(false)
  const error = shallowRef<string | null>(null)
  const initialized = shallowRef(false)

  let controller: AbortController | null = null

  async function load(): Promise<void> {
    controller?.abort()
    const current = new AbortController()
    controller = current
    loading.value = true
    error.value = null

    try {
      const page = await listClubs(
        {
          category: options.category(),
          query: options.query().trim(),
          participating: options.participating?.() ?? false,
        },
        current.signal,
      )
      clubs.value = page.items
      total.value = page.total
      initialized.value = true
    } catch (reason) {
      if (reason instanceof DOMException && reason.name === 'AbortError') return
      error.value = reason instanceof Error ? reason.message : 'Не удалось загрузить клубы'
    } finally {
      if (controller === current) {
        controller = null
        loading.value = false
      }
    }
  }

  watch(
    [options.category, options.query, options.participating ?? (() => false)],
    (_next, _prev, onCleanup) => {
      const timer = setTimeout(load, DEBOUNCE_MS)
      onCleanup(() => {
        clearTimeout(timer)
        controller?.abort()
      })
    },
    { immediate: true },
  )

  return {
    clubs,
    total,
    loading,
    error,
    initialized,
    reload: load,
  }
}
