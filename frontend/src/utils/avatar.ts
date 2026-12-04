export const AVATAR_ALLOWED_TYPES = ['image/jpeg', 'image/png', 'image/webp'] as const
export const AVATAR_ALLOWED_TYPES_LABEL = 'JPG, PNG или WebP'
export const AVATAR_ACCEPT = [...AVATAR_ALLOWED_TYPES, '.jpg', '.jpeg', '.png', '.webp'].join(',')

export const AVATAR_MAX_SOURCE_BYTES = 5 * 1024 * 1024
export const AVATAR_MIN_SOURCE_SIZE = 200
export const AVATAR_OUTPUT_SIZE = 512
export const AVATAR_MAX_RESULT_BYTES = 2 * 1024 * 1024
export const AVATAR_WEBP_QUALITY = 0.9

export interface AvatarFileLike {
  type: string
  size: number
}

function megabytes(bytes: number): string {
  const value = bytes / (1024 * 1024)
  return Number.isInteger(value) ? String(value) : value.toFixed(1).replace('.', ',')
}

export function validateAvatarFile(file: AvatarFileLike): string | null {
  const type = file.type.trim().toLowerCase()
  if (!type) {
    return `Не удалось определить тип файла. Выберите ${AVATAR_ALLOWED_TYPES_LABEL}`
  }
  if (!(AVATAR_ALLOWED_TYPES as readonly string[]).includes(type)) {
    return `Поддерживаются только ${AVATAR_ALLOWED_TYPES_LABEL}`
  }
  if (file.size <= 0) return 'Файл пустой. Выберите другое изображение'
  if (file.size > AVATAR_MAX_SOURCE_BYTES) {
    return `Файл больше ${megabytes(AVATAR_MAX_SOURCE_BYTES)} МБ`
  }
  return null
}

export function validateAvatarDimensions(width: number, height: number): string | null {
  if (!Number.isFinite(width) || !Number.isFinite(height) || width <= 0 || height <= 0) {
    return 'Не удалось прочитать изображение. Попробуйте другой файл'
  }
  if (width < AVATAR_MIN_SOURCE_SIZE || height < AVATAR_MIN_SOURCE_SIZE) {
    return `Фото слишком маленькое — нужно минимум ${AVATAR_MIN_SOURCE_SIZE}×${AVATAR_MIN_SOURCE_SIZE}`
  }
  return null
}

export function readImageSize(src: string): Promise<{ width: number; height: number }> {
  return new Promise((resolve, reject) => {
    const image = new Image()
    image.onload = () => resolve({ width: image.naturalWidth, height: image.naturalHeight })
    image.onerror = () => reject(new Error('Не удалось открыть изображение'))
    image.src = src
  })
}

/** Уменьшает холст кроппера до 512×512 и отдаёт WebP (PNG, если браузер не умеет WebP). */
export async function canvasToAvatarBlob(canvas: HTMLCanvasElement): Promise<Blob> {
  const output = document.createElement('canvas')
  output.width = AVATAR_OUTPUT_SIZE
  output.height = AVATAR_OUTPUT_SIZE

  const context = output.getContext('2d')
  if (!context) throw new Error('Не удалось подготовить фото')

  context.imageSmoothingEnabled = true
  context.imageSmoothingQuality = 'high'
  context.drawImage(canvas, 0, 0, AVATAR_OUTPUT_SIZE, AVATAR_OUTPUT_SIZE)

  const blob = await new Promise<Blob | null>((resolve) => {
    output.toBlob(resolve, 'image/webp', AVATAR_WEBP_QUALITY)
  })

  if (!blob) throw new Error('Не удалось подготовить фото. Попробуйте другой файл')
  if (blob.size > AVATAR_MAX_RESULT_BYTES) {
    throw new Error('Фото получилось слишком тяжёлым. Выберите изображение проще')
  }
  return blob
}
