import { useRoute } from 'vue-router'

import { useAuthModal } from '@/composables/useAuthModal'
import { useAuthStore } from '@/stores/auth'

export function useAuthGate() {
  const auth = useAuthStore()
  const route = useRoute()
  const { open: openAuthModal } = useAuthModal()

  /**
   * Проверяет сессию и, если пользователь не вошёл, открывает модалку
   * входа, запоминая текущий адрес и действие: после входа App откроет
   * форму добавления клуба.
   */
  async function requireAuth(): Promise<boolean> {
    if (!auth.loaded) await auth.load()
    if (auth.isAuthenticated) return true

    auth.rememberReturnTo(route.fullPath, 'add-club')
    openAuthModal('login')
    return false
  }

  return { requireAuth }
}
