import type { UserUpdatePayload } from '@/types/api'

export interface ProfileFormValues {
  name: string
  username: string
  email: string
}

export type ProfileFormField = keyof ProfileFormValues
export type ProfileFormErrors = Partial<Record<ProfileFormField, string>>

export const PROFILE_LIMITS = {
  name: 255,
  username: 150,
  email: 320,
} as const

export const PROFILE_FIELD_ORDER: ProfileFormField[] = ['name', 'username', 'email']

const EMAIL_PATTERN = /^[^@\s]+@[^@\s]+\.[^@\s]+$/

export function validateProfileForm(values: ProfileFormValues): ProfileFormErrors {
  const errors: ProfileFormErrors = {}

  const name = values.name.trim()
  if (name.length > PROFILE_LIMITS.name) {
    errors.name = `Не больше ${PROFILE_LIMITS.name} символов`
  }

  const username = values.username.trim()
  if (!username) errors.username = 'Укажите логин'
  else if (username.length > PROFILE_LIMITS.username) {
    errors.username = `Не больше ${PROFILE_LIMITS.username} символов`
  }

  const email = values.email.trim()
  if (!email) errors.email = 'Укажите email'
  else if (email.length > PROFILE_LIMITS.email) {
    errors.email = `Не больше ${PROFILE_LIMITS.email} символов`
  } else if (!EMAIL_PATTERN.test(email)) {
    errors.email = 'Похоже, в email ошибка'
  }

  return errors
}

export function toProfileUpdate(values: ProfileFormValues): UserUpdatePayload {
  return {
    name: values.name.trim(),
    username: values.username.trim(),
    email: values.email.trim(),
  }
}
