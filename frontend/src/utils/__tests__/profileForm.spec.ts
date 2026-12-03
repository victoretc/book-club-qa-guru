import { describe, expect, it } from 'vitest'

import {
  PROFILE_LIMITS,
  toProfileUpdate,
  validateProfileForm,
  type ProfileFormValues,
} from '@/utils/profileForm'

function validValues(): ProfileFormValues {
  return {
    name: 'Тестировщик',
    username: 'tester',
    email: 'tester@example.com',
  }
}

describe('validateProfileForm', () => {
  it('accepts a filled form', () => {
    expect(validateProfileForm(validValues())).toEqual({})
  })

  it('allows an empty display name', () => {
    expect(validateProfileForm({ ...validValues(), name: '   ' })).toEqual({})
  })

  it('requires the username and email', () => {
    const errors = validateProfileForm({ name: '', username: '', email: '' })
    expect(errors.username).toBe('Укажите логин')
    expect(errors.email).toBe('Укажите email')
  })

  it('rejects a malformed email', () => {
    expect(validateProfileForm({ ...validValues(), email: 'не-email' }).email).toBe(
      'Похоже, в email ошибка',
    )
    expect(validateProfileForm({ ...validValues(), email: 'a@b' }).email).toBeDefined()
  })

  it('checks field limits', () => {
    const errors = validateProfileForm({
      name: 'я'.repeat(PROFILE_LIMITS.name + 1),
      username: 'u'.repeat(PROFILE_LIMITS.username + 1),
      email: `${'e'.repeat(PROFILE_LIMITS.email)}@example.com`,
    })
    expect(errors.name).toBeDefined()
    expect(errors.username).toBeDefined()
    expect(errors.email).toBeDefined()
  })
})

describe('toProfileUpdate', () => {
  it('trims every field', () => {
    expect(
      toProfileUpdate({ name: '  Имя  ', username: ' tester ', email: ' tester@example.com ' }),
    ).toEqual({ name: 'Имя', username: 'tester', email: 'tester@example.com' })
  })
})
