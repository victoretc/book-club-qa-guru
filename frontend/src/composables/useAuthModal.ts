import { shallowRef } from 'vue'

export type AuthModalMode = 'login' | 'register'

const isOpen = shallowRef(false)
const initialMode = shallowRef<AuthModalMode>('login')

export function useAuthModal() {
  return {
    isOpen,
    initialMode,
    open(mode: AuthModalMode = 'login'): void {
      initialMode.value = mode
      isOpen.value = true
    },
    close(): void {
      isOpen.value = false
    },
  }
}
