import { shallowRef } from 'vue'

import { listCategories } from '@/api/categories'
import type { Category } from '@/types/api'

const categories = shallowRef<Category[]>([])
const loading = shallowRef(false)
const error = shallowRef<string | null>(null)
let pending: Promise<void> | null = null

async function load(): Promise<void> {
  if (pending) return pending

  loading.value = true
  error.value = null
  pending = listCategories()
    .then((items) => {
      categories.value = items
    })
    .catch((reason: unknown) => {
      error.value = reason instanceof Error ? reason.message : 'Не удалось загрузить категории'
    })
    .finally(() => {
      loading.value = false
      pending = null
    })

  return pending
}

export function useCategories() {
  return {
    categories,
    loading,
    error,
    load,
  }
}
