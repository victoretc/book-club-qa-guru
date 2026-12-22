import { describe, expect, it } from 'vitest'

import {
  createReviewForm,
  toReviewPayload,
  validateReviewForm,
  type ReviewFormValues,
} from '@/utils/reviewForm'

function validValues(): ReviewFormValues {
  return {
    rating: 5,
    read_pages: '320',
    text: 'Сильная книга, обсуждение в клубе было полезным.',
  }
}

describe('validateReviewForm', () => {
  it('accepts a filled form', () => {
    expect(validateReviewForm(validValues())).toEqual({})
  })

  it('requires the number of pages read', () => {
    expect(validateReviewForm({ ...validValues(), read_pages: '' }).read_pages).toBe(
      'Укажите, сколько страниц прочитано',
    )
    expect(validateReviewForm({ ...validValues(), read_pages: '0' }).read_pages).toBe(
      'Введите число больше нуля',
    )
  })

  it('rejects a rating from 1 to 5', () => {
    expect(validateReviewForm({ ...validValues(), rating: 0 }).rating).toBeDefined()
    expect(validateReviewForm({ ...validValues(), rating: 6 }).rating).toBeDefined()
  })

  it('requires review text', () => {
    expect(validateReviewForm({ ...validValues(), text: '   ' }).text).toBe(
      'Расскажите о впечатлениях от книги',
    )
  })

  it('rejects non-numeric and too large read_pages', () => {
    expect(validateReviewForm({ ...validValues(), read_pages: 'много' }).read_pages).toBeDefined()
    expect(validateReviewForm({ ...validValues(), read_pages: '100001' }).read_pages).toBeDefined()
  })

  it('rejects text longer than the limit', () => {
    expect(validateReviewForm({ ...validValues(), text: 'а'.repeat(5001) }).text).toBeDefined()
  })
})

describe('createReviewForm', () => {
  it('prefills the form from an existing review', () => {
    const form = createReviewForm({
      id: 1,
      club_id: 2,
      user_id: 3,
      reviewer_name: 'Тестировщик',
      reviewer_avatar_url: null,
      rating: 4,
      read_pages: 120,
      text: 'Хорошая книга',
      created_at: '2026-01-01T00:00:00Z',
      updated_at: null,
    })

    expect(form).toEqual({
      rating: 4,
      read_pages: '120',
      text: 'Хорошая книга',
    })
  })
})

describe('toReviewPayload', () => {
  it('trims text and converts read_pages to a number', () => {
    expect(
      toReviewPayload({
        rating: 4,
        read_pages: ' 120 ',
        text: '  Хорошая книга  ',
      }),
    ).toEqual({
      rating: 4,
      read_pages: 120,
      text: 'Хорошая книга',
    })
  })
})
