import { describe, expect, it } from 'vitest'

import {
  createEmptyClubForm,
  isHttpUrl,
  normalizeUrl,
  toCreatePayload,
  validateClubForm,
  type ClubFormValues,
} from '@/utils/clubForm'

function validValues(): ClubFormValues {
  return {
    book_title: 'Чистый код',
    book_authors: 'Роберт Мартин',
    publication_year: '2008',
    description: 'Читаем и обсуждаем практики написания кода.',
    telegram_chat_link: 'https://t.me/book_chat',
  }
}

describe('validateClubForm', () => {
  it('accepts a filled form', () => {
    expect(validateClubForm(validValues())).toEqual({})
  })

  it('requires the book title, authors and description', () => {
    const values = { ...createEmptyClubForm() }
    const errors = validateClubForm(values)
    expect(errors.book_title).toBeDefined()
    expect(errors.book_authors).toBeDefined()
    expect(errors.description).toBeDefined()
  })

  it('rejects a year outside 1000..2100 and non-digits', () => {
    expect(
      validateClubForm({ ...validValues(), publication_year: '999' }).publication_year,
    ).toBeDefined()
    expect(
      validateClubForm({ ...validValues(), publication_year: '2101' }).publication_year,
    ).toBeDefined()
    expect(
      validateClubForm({ ...validValues(), publication_year: '20x8' }).publication_year,
    ).toBeDefined()
  })

  it('requires the telegram link', () => {
    expect(validateClubForm({ ...validValues(), telegram_chat_link: '' }).telegram_chat_link).toBe(
      'Укажите ссылку на Telegram чат',
    )
  })

  it('rejects a malformed telegram link', () => {
    expect(
      validateClubForm({ ...validValues(), telegram_chat_link: 'просто текст' }).telegram_chat_link,
    ).toBeDefined()
  })
})

describe('isHttpUrl', () => {
  it('accepts http(s) and bare domains', () => {
    expect(isHttpUrl('https://t.me/chat')).toBe(true)
    expect(isHttpUrl('t.me/chat')).toBe(true)
  })

  it('rejects garbage', () => {
    expect(isHttpUrl('not a link')).toBe(false)
    expect(isHttpUrl('ftp://t.me/chat')).toBe(false)
  })
})

describe('normalizeUrl', () => {
  it('adds the missing scheme', () => {
    expect(normalizeUrl('t.me/chat')).toBe('https://t.me/chat')
  })

  it('keeps the existing scheme', () => {
    expect(normalizeUrl('http://t.me/chat')).toBe('http://t.me/chat')
  })
})

describe('toCreatePayload', () => {
  it('maps the form to the API payload', () => {
    const payload = toCreatePayload({ ...validValues(), telegram_chat_link: 't.me/chat' })
    expect(payload).toMatchObject({
      title: 'Чистый код',
      club_type: 'book',
      book_title: 'Чистый код',
      book_authors: 'Роберт Мартин',
      publication_year: 2008,
      telegram_chat_link: 'https://t.me/chat',
    })
  })

  it('normalizes the telegram link', () => {
    expect(
      toCreatePayload({ ...validValues(), telegram_chat_link: 't.me/chat' }).telegram_chat_link,
    ).toBe('https://t.me/chat')
  })
})
