<script setup lang="ts">
import { onMounted, onUnmounted, shallowRef } from 'vue'

const hidden = shallowRef(true)

function onScroll(): void {
  hidden.value = window.scrollY <= window.innerHeight * 0.6
}

function toTop(): void {
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

onMounted(() => {
  window.addEventListener('scroll', onScroll, { passive: true })
  onScroll()
})

onUnmounted(() => window.removeEventListener('scroll', onScroll))
</script>

<template>
  <button
    v-if="!hidden"
    type="button"
    class="scroll-top"
    aria-label="Наверх"
    data-testid="scroll-top-button"
    @click="toTop"
  >
    <svg
      width="20"
      height="20"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      stroke-width="2.5"
      stroke-linecap="round"
      stroke-linejoin="round"
      aria-hidden="true"
    >
      <path d="M12 19V5M5 12l7-7 7 7" />
    </svg>
  </button>
</template>
