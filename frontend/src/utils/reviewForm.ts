import type { Review, ReviewPayload } from '@/types/api'

export interface ReviewFormValues {
  rating: number
  read_pages: string
  text: string
}

export type ReviewFormField = keyof ReviewFormValues
export type ReviewFormErrors = Partial<Record<ReviewFormField, string>>

export const REVIEW_LIMITS = {
  text: 5_000,
  pages: 100_000,
} as const

export const REVIEW_FIELD_ORDER: ReviewFormField[] = ['read_pages', 'rating', 'text']

export function createReviewForm(review: Review | null = null): ReviewFormValues {
  return {
    rating: review?.rating ?? 5,
    read_pages: review ? String(review.read_pages) : '',
    text: review?.text ?? '',
  }
}

export function validateReviewForm(values: ReviewFormValues): ReviewFormErrors {
  const errors: ReviewFormErrors = {}

  const pages = values.read_pages.trim()
  if (!pages) {
    errors.read_pages = 'Укажите, сколько страниц прочитано'
  } else if (!/^\d+$/.test(pages)) {
    errors.read_pages = 'Только целое число страниц'
  } else if (Number(pages) < 1) {
    errors.read_pages = 'Введите число больше нуля'
  } else if (Number(pages) > REVIEW_LIMITS.pages) {
    errors.read_pages = `Не больше ${REVIEW_LIMITS.pages.toLocaleString('ru-RU')} страниц`
  }

  if (!Number.isInteger(values.rating) || values.rating < 1 || values.rating > 5) {
    errors.rating = 'Поставьте оценку от 1 до 5'
  }

  const text = values.text.trim()
  if (!text) errors.text = 'Расскажите о впечатлениях от книги'
  else if (text.length > REVIEW_LIMITS.text) {
    errors.text = `Не больше ${REVIEW_LIMITS.text.toLocaleString('ru-RU')} символов`
  }

  return errors
}

export function toReviewPayload(values: ReviewFormValues): ReviewPayload {
  return {
    rating: values.rating,
    read_pages: Number(values.read_pages.trim()),
    text: values.text.trim(),
  }
}
