import type { ClubCreatePayload } from '@/types/api'

export interface ClubFormValues {
  book_title: string
  book_authors: string
  publication_year: string
  description: string
  telegram_chat_link: string
}

export type ClubFormField = keyof ClubFormValues
export type ClubFormErrors = Partial<Record<ClubFormField, string>>

export const LIMITS = {
  title: 200,
  authors: 300,
  description: 10_000,
  yearMin: 1000,
  yearMax: 2100,
} as const

export const FIELD_ORDER: ClubFormField[] = [
  'book_title',
  'book_authors',
  'publication_year',
  'description',
  'telegram_chat_link',
]

export function normalizeUrl(input: string): string {
  const value = input.trim()
  if (!value) return ''
  if (/^[a-z][a-z0-9+.-]*:\/\//i.test(value)) return value
  return `https://${value}`
}

export function isHttpUrl(value: string): boolean {
  try {
    const url = new URL(normalizeUrl(value))
    return (url.protocol === 'http:' || url.protocol === 'https:') && url.hostname.includes('.')
  } catch {
    return false
  }
}

export function validateClubForm(values: ClubFormValues): ClubFormErrors {
  const errors: ClubFormErrors = {}

  const title = values.book_title.trim()
  if (!title) errors.book_title = 'Укажите название книги'
  else if (title.length > LIMITS.title) {
    errors.book_title = `Не больше ${LIMITS.title} символов`
  }

  const authors = values.book_authors.trim()
  if (!authors) errors.book_authors = 'Укажите авторов книги'
  else if (authors.length > LIMITS.authors) {
    errors.book_authors = `Не больше ${LIMITS.authors} символов`
  }

  const year = values.publication_year.trim()
  if (!year) errors.publication_year = 'Укажите год'
  else if (!/^\d{4}$/.test(year)) errors.publication_year = 'Год — четыре цифры, например 2024'
  else {
    const parsed = Number(year)
    if (parsed < LIMITS.yearMin || parsed > LIMITS.yearMax) {
      errors.publication_year = `Год должен быть от ${LIMITS.yearMin} до ${LIMITS.yearMax}`
    }
  }

  const description = values.description.trim()
  if (!description) errors.description = 'Расскажите о книге и клубе'
  else if (description.length > LIMITS.description) {
    errors.description = `Не больше ${LIMITS.description} символов`
  }

  const link = values.telegram_chat_link.trim()
  if (!link) errors.telegram_chat_link = 'Укажите ссылку на Telegram чат'
  else if (!isHttpUrl(link)) {
    errors.telegram_chat_link = 'Ссылка должна начинаться с https://'
  }

  return errors
}

export function toCreatePayload(values: ClubFormValues): ClubCreatePayload {
  const bookTitle = values.book_title.trim()
  const link = values.telegram_chat_link.trim()

  return {
    title: bookTitle,
    club_type: 'book',
    categories: [],
    book_title: bookTitle,
    book_authors: values.book_authors.trim(),
    publication_year: Number(values.publication_year.trim()),
    description: values.description.trim(),
    telegram_chat_link: normalizeUrl(link),
  }
}

export function createEmptyClubForm(): ClubFormValues {
  return {
    book_title: '',
    book_authors: '',
    publication_year: '',
    description: '',
    telegram_chat_link: '',
  }
}
