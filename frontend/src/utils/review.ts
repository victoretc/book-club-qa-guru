import { ApiError } from '@/api/client'

const REVIEW_DATE_FORMAT = new Intl.DateTimeFormat('ru-RU', {
  day: 'numeric',
  month: 'long',
  year: 'numeric',
})

export function formatReviewDate(value: string): string {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return ''
  return REVIEW_DATE_FORMAT.format(date)
}

export function reviewerInitial(name: string): string {
  return name.trim().charAt(0).toUpperCase() || '?'
}

export function ratingLabel(rating: number): string {
  return rating.toFixed(1).replace('.', ',')
}

export function reviewErrorMessage(reason: unknown): string {
  if (reason instanceof ApiError) return reason.message
  if (reason instanceof Error) return reason.message
  return 'Не удалось сохранить отзыв'
}
