<script setup lang="ts">
import { onMounted, onUnmounted, shallowRef } from 'vue'

const done = shallowRef(false)
const hidden = shallowRef(false)
let hideTimer: ReturnType<typeof setTimeout> | null = null
let fallbackTimer: ReturnType<typeof setTimeout> | null = null

function hide(): void {
  if (done.value) return
  done.value = true
  hideTimer = setTimeout(() => {
    hidden.value = true
  }, 300)
}

onMounted(() => {
  const fonts = document.fonts?.ready ?? Promise.resolve()
  const page =
    document.readyState === 'complete'
      ? Promise.resolve()
      : new Promise<void>((resolve) =>
          window.addEventListener('load', () => resolve(), { once: true }),
        )

  Promise.all([fonts, page]).then(hide)
  fallbackTimer = setTimeout(hide, 5000)
})

onUnmounted(() => {
  if (hideTimer) clearTimeout(hideTimer)
  if (fallbackTimer) clearTimeout(fallbackTimer)
})
</script>

<template>
  <div
    class="splash"
    :class="{ 'is-done': done }"
    :hidden="hidden"
    aria-hidden="true"
    data-testid="splash-screen"
  >
    <span class="splash-spinner"></span>
  </div>
</template>
