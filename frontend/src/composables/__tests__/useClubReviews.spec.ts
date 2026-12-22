import { flushPromises } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { createReview, deleteReview, listReviews, updateReview } from '@/api/reviews'
import { ApiError } from '@/api/client'
import { useClubReviews } from '@/composables/useClubReviews'
import { useAuthStore } from '@/stores/auth'
import type { Page, Review, User } from '@/types/api'

vi.mock('@/api/reviews', () => ({
  listReviews: vi.fn(),
  createReview: vi.fn(),
  updateReview: vi.fn(),
  deleteReview: vi.fn(),
}))

const listReviewsMock = vi.mocked(listReviews)
const createReviewMock = vi.mocked(createReview)
const updateReviewMock = vi.mocked(updateReview)
const deleteReviewMock = vi.mocked(deleteReview)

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

function review(overrides: Partial<Review> = {}): Review {
  return {
    id: 1,
    club_id: 1,
    user_id: 1,
    reviewer_name: 'Тестировщик',
    reviewer_avatar_url: null,
    rating: 5,
    read_pages: 320,
    text: 'Сильная книга',
    created_at: '2026-01-01T00:00:00Z',
    updated_at: null,
    ...overrides,
  }
}

function page(items: Review[]): Page<Review> {
  return { items, total: items.length, page: 1, size: 100, pages: 1 }
}

describe('useClubReviews', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
    useAuthStore().user = user()
  })

  it('загружает отзывы, находит свой и считает средний рейтинг', async () => {
    listReviewsMock.mockResolvedValue(
      page([review(), review({ id: 2, user_id: 2, reviewer_name: 'Другой', rating: 3 })]),
    )

    const reviews = useClubReviews(() => 'club')
    await flushPromises()

    expect(reviews.reviews.value).toHaveLength(2)
    expect(reviews.myReview.value?.id).toBe(1)
    expect(reviews.averageRating.value).toBe(4)
    expect(reviews.loading.value).toBe(false)
    expect(reviews.error.value).toBeNull()
  })

  it('создаёт отзыв и ставит его первым в списке', async () => {
    listReviewsMock.mockResolvedValue(page([]))
    const created = review({ id: 10 })
    createReviewMock.mockResolvedValue(created)

    const reviews = useClubReviews(() => 'club')
    await flushPromises()

    await reviews.save({ rating: 5, read_pages: 320, text: 'Сильная книга' })

    expect(createReviewMock).toHaveBeenCalledWith('club', {
      rating: 5,
      read_pages: 320,
      text: 'Сильная книга',
    })
    expect(reviews.reviews.value[0]).toEqual(created)
    expect(reviews.myReview.value).toEqual(created)
  })

  it('обновляет отзыв на месте', async () => {
    listReviewsMock.mockResolvedValue(page([review()]))
    const updated = review({ rating: 4, text: 'Перечитал' })
    updateReviewMock.mockResolvedValue(updated)

    const reviews = useClubReviews(() => 'club')
    await flushPromises()

    await reviews.save({ rating: 4, read_pages: 320, text: 'Перечитал' }, 1)

    expect(updateReviewMock).toHaveBeenCalledWith('club', 1, {
      rating: 4,
      read_pages: 320,
      text: 'Перечитал',
    })
    expect(reviews.reviews.value).toHaveLength(1)
    expect(reviews.reviews.value[0]).toEqual(updated)
  })

  it('удаляет отзыв из списка', async () => {
    listReviewsMock.mockResolvedValue(page([review()]))
    deleteReviewMock.mockResolvedValue()

    const reviews = useClubReviews(() => 'club')
    await flushPromises()

    await reviews.remove(1)

    expect(deleteReviewMock).toHaveBeenCalledWith('club', 1)
    expect(reviews.reviews.value).toEqual([])
  })

  it('показывает ошибку загрузки', async () => {
    listReviewsMock.mockRejectedValue(new ApiError('Клуб не найден', 404))

    const reviews = useClubReviews(() => 'club')
    await flushPromises()

    expect(reviews.reviews.value).toEqual([])
    expect(reviews.error.value).toBe('Клуб не найден')
  })
})
