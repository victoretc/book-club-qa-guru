import { apiRequest } from './client'
import type { Page, Review, ReviewPayload, ReviewUpdatePayload } from '@/types/api'

function clubReviewsPath(slug: string): string {
  return `/clubs/${encodeURIComponent(slug)}/reviews`
}

export function listReviews(slug: string, signal?: AbortSignal): Promise<Page<Review>> {
  return apiRequest<Page<Review>>(`${clubReviewsPath(slug)}?size=100`, {}, signal)
}

export function createReview(slug: string, payload: ReviewPayload): Promise<Review> {
  return apiRequest<Review>(clubReviewsPath(slug), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
}

export function updateReview(
  slug: string,
  reviewId: number,
  payload: ReviewUpdatePayload,
): Promise<Review> {
  return apiRequest<Review>(`${clubReviewsPath(slug)}/${reviewId}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
}

export function deleteReview(slug: string, reviewId: number): Promise<void> {
  return apiRequest<void>(`${clubReviewsPath(slug)}/${reviewId}`, { method: 'DELETE' })
}
