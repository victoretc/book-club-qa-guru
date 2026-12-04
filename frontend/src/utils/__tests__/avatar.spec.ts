import { describe, expect, it } from 'vitest'

import {
  AVATAR_MAX_SOURCE_BYTES,
  validateAvatarDimensions,
  validateAvatarFile,
} from '@/utils/avatar'

describe('validateAvatarFile', () => {
  it('пропускает JPG, PNG и WebP в пределах лимита', () => {
    for (const type of ['image/jpeg', 'image/png', 'image/webp']) {
      expect(validateAvatarFile({ type, size: 1024 })).toBeNull()
    }
  })

  it('отклоняет неподдерживаемый формат', () => {
    expect(validateAvatarFile({ type: 'image/gif', size: 1024 })).toContain('JPG, PNG или WebP')
    expect(validateAvatarFile({ type: 'image/heic', size: 1024 })).toContain('JPG, PNG или WebP')
  })

  it('просит выбрать файл, если браузер не определил тип', () => {
    expect(validateAvatarFile({ type: '', size: 1024 })).toContain('Не удалось определить тип')
  })

  it('отклоняет пустой и слишком большой файл', () => {
    expect(validateAvatarFile({ type: 'image/png', size: 0 })).toContain('пустой')
    expect(validateAvatarFile({ type: 'image/png', size: AVATAR_MAX_SOURCE_BYTES + 1 })).toContain(
      'больше 5 МБ',
    )
  })

  it('сравнивает тип без учёта регистра', () => {
    expect(validateAvatarFile({ type: 'IMAGE/WEBP', size: 1024 })).toBeNull()
  })
})

describe('validateAvatarDimensions', () => {
  it('пропускает изображение от 200×200', () => {
    expect(validateAvatarDimensions(200, 200)).toBeNull()
    expect(validateAvatarDimensions(4000, 3000)).toBeNull()
  })

  it('отклоняет слишком маленькое изображение', () => {
    expect(validateAvatarDimensions(199, 400)).toContain('минимум 200×200')
    expect(validateAvatarDimensions(400, 100)).toContain('минимум 200×200')
  })

  it('отклоняет битые размеры', () => {
    expect(validateAvatarDimensions(0, 0)).toContain('Не удалось прочитать')
    expect(validateAvatarDimensions(Number.NaN, 300)).toContain('Не удалось прочитать')
  })
})
