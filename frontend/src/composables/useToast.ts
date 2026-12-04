import { readonly, shallowRef } from 'vue'

export type ToastVariant = 'success' | 'error'

export interface ToastOptions {
  variant?: ToastVariant
  duration?: number
}

const message = shallowRef('')
const variant = shallowRef<ToastVariant>('success')
const visible = shallowRef(false)
let timer: ReturnType<typeof setTimeout> | null = null

export function useToast() {
  function hide(): void {
    if (timer) clearTimeout(timer)
    timer = null
    visible.value = false
  }

  function show(text: string, duration?: number): void
  function show(text: string, options?: ToastOptions): void
  function show(text: string, param: number | ToastOptions = 5000): void {
    const options: ToastOptions = typeof param === 'number' ? { duration: param } : param
    message.value = text
    variant.value = options.variant ?? 'success'
    visible.value = true
    if (timer) clearTimeout(timer)
    timer = setTimeout(hide, options.duration ?? 5000)
  }

  return {
    message: readonly(message),
    variant: readonly(variant),
    visible: readonly(visible),
    show,
    hide,
  }
}
