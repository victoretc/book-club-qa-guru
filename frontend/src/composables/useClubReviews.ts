import { computed, getCurrentScope, onScopeDispose, readonly, shallowRef, watch } from 'vue'

import { createReview, deleteReview, listReviews, updateReview } from '@/api/reviews'
import { useAuthStore } from '@/stores/auth'
import type { Review, ReviewPayload } from '@/types/api'

export function useClubReviews(slug: () => string) {
  const auth = useAuthStore()

  const reviews = shallowRef<Review[]>([])
  const loading = shallowRef(true)
  const saving = shallowRef(false)
  const error = shallowRef<string | null>(null)

  let controller: AbortController | null = null

  const myReview = computed(() => {
    const userId = auth.user?.id
    if (!userId) return null
    return reviews.value.find((review) => review.user_id === userId) ?? null
  })

  const averageRating = computed(() => {
    if (!reviews.value.length) return 0
    const total = reviews.value.reduce((sum, review) => sum + review.rating, 0)
    return total / reviews.value.length
  })

  async function load(): Promise<void> {
    controller?.abort()
    const current = new AbortController()
    controller = current
    loading.value = true
    error.value = null

    try {
      const page = await listReviews(slug(), current.signal)
      reviews.value = page.items
    } catch (reason) {
      if (reason instanceof DOMException && reason.name === 'AbortError') return
      reviews.value = []
      error.value = reason instanceof Error ? reason.message : 'Не удалось загрузить отзывы'
    } finally {
      if (controller === current) {
        controller = null
        loading.value = false
      }
    }
  }

  async function save(payload: ReviewPayload, reviewId?: number): Promise<Review> {
    saving.value = true
    try {
      if (reviewId !== undefined) {
        const updated = await updateReview(slug(), reviewId, payload)
        reviews.value = reviews.value.map((review) => (review.id === updated.id ? updated : review))
        return updated
      }

      const created = await createReview(slug(), payload)
      reviews.value = [created, ...reviews.value]
      return created
    } finally {
      saving.value = false
    }
  }

  async function remove(reviewId: number): Promise<void> {
    saving.value = true
    try {
      await deleteReview(slug(), reviewId)
      reviews.value = reviews.value.filter((review) => review.id !== reviewId)
    } finally {
      saving.value = false
    }
  }

  watch(slug, load, { immediate: true })
  if (getCurrentScope()) onScopeDispose(() => controller?.abort())

  return {
    reviews: readonly(reviews),
    loading: readonly(loading),
    saving: readonly(saving),
    error: readonly(error),
    myReview,
    averageRating,
    reload: load,
    save,
    remove,
  }
}
