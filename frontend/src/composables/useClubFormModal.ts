import { shallowRef } from 'vue'

const isOpen = shallowRef(false)

export function useClubFormModal() {
  return {
    isOpen,
    open(): void {
      isOpen.value = true
    },
    close(): void {
      isOpen.value = false
    },
  }
}
