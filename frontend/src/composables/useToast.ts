import { readonly, shallowRef } from 'vue'

const message = shallowRef('')
const visible = shallowRef(false)
let timer: ReturnType<typeof setTimeout> | null = null

export function useToast() {
  function hide(): void {
    if (timer) clearTimeout(timer)
    timer = null
    visible.value = false
  }

  function show(text: string, duration = 5000): void {
    message.value = text
    visible.value = true
    if (timer) clearTimeout(timer)
    timer = setTimeout(hide, duration)
  }

  return { message: readonly(message), visible: readonly(visible), show, hide }
}
