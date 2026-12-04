import { computed, onUnmounted, shallowRef } from 'vue'

import { ApiError } from '@/api/client'
import { useToast } from '@/composables/useToast'
import { useAuthStore } from '@/stores/auth'
import {
  canvasToAvatarBlob,
  readImageSize,
  validateAvatarDimensions,
  validateAvatarFile,
} from '@/utils/avatar'

export function useAvatarUpload() {
  const auth = useAuthStore()
  const { show: showToast } = useToast()

  const sourceUrl = shallowRef('')
  const cropOpen = shallowRef(false)
  const picking = shallowRef(false)
  const saving = shallowRef(false)
  const removing = shallowRef(false)
  const pickError = shallowRef('')
  const saveError = shallowRef('')

  const avatarUrl = computed(() => auth.user?.avatar_url ?? null)
  const busy = computed(() => picking.value || saving.value || removing.value)

  function releaseSource(): void {
    if (sourceUrl.value) URL.revokeObjectURL(sourceUrl.value)
    sourceUrl.value = ''
  }

  function closeCrop(): void {
    if (saving.value) return
    cropOpen.value = false
    saveError.value = ''
  }

  async function selectFile(file: File): Promise<void> {
    if (saving.value || removing.value) return

    pickError.value = ''
    saveError.value = ''

    const validation = validateAvatarFile(file)
    if (validation) {
      pickError.value = validation
      return
    }

    picking.value = true
    // Старый blob-URL освобождаем только после успешной загрузки нового:
    // если разбор файла упадёт, аватар в модалке останется прежним.
    let url = ''
    try {
      url = URL.createObjectURL(file)
      const { width, height } = await readImageSize(url)
      const dimensionError = validateAvatarDimensions(width, height)
      if (dimensionError) {
        URL.revokeObjectURL(url)
        pickError.value = dimensionError
        return
      }

      releaseSource()
      sourceUrl.value = url
      cropOpen.value = true
    } catch {
      if (url) URL.revokeObjectURL(url)
      pickError.value = 'Не удалось открыть изображение. Попробуйте другой файл'
    } finally {
      picking.value = false
    }
  }

  async function save(canvas: HTMLCanvasElement): Promise<void> {
    if (saving.value) return

    saving.value = true
    saveError.value = ''
    try {
      const blob = await canvasToAvatarBlob(canvas)
      await auth.changeAvatar(blob)
      cropOpen.value = false
      showToast('Фото профиля обновлено')
    } catch (reason) {
      saveError.value =
        reason instanceof ApiError
          ? reason.message
          : reason instanceof Error
            ? reason.message
            : 'Не удалось сохранить фото. Попробуйте ещё раз'
    } finally {
      saving.value = false
    }
  }

  async function remove(): Promise<void> {
    if (busy.value || !avatarUrl.value) return

    pickError.value = ''
    removing.value = true
    try {
      await auth.removeAvatar()
      showToast('Фото профиля удалено')
    } catch (reason) {
      pickError.value =
        reason instanceof ApiError ? reason.message : 'Не удалось удалить фото. Попробуйте ещё раз'
    } finally {
      removing.value = false
    }
  }

  onUnmounted(releaseSource)

  return {
    avatarUrl,
    sourceUrl,
    cropOpen,
    busy,
    saving,
    removing,
    pickError,
    saveError,
    selectFile,
    closeCrop,
    save,
    remove,
  }
}
