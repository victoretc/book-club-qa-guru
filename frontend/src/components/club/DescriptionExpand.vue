<script setup lang="ts">
import { nextTick, onMounted, onUnmounted, shallowRef, useTemplateRef } from 'vue'

const props = defineProps<{ text: string }>()

const open = shallowRef(false)
const overflowing = shallowRef(false)
const textElement = useTemplateRef<HTMLParagraphElement>('text')

function sync(): void {
  if (open.value) {
    overflowing.value = true
    return
  }
  const element = textElement.value
  if (!element) return
  overflowing.value = element.scrollHeight > element.clientHeight + 1
}

function toggle(): void {
  open.value = !open.value
  void nextTick(sync)
}

onMounted(() => {
  void nextTick(sync)
  window.addEventListener('resize', sync)
  document.fonts?.ready.then(sync).catch(() => undefined)
})

onUnmounted(() => window.removeEventListener('resize', sync))
</script>

<template>
  <div class="desc-expand" :class="{ 'is-open': open }">
    <p ref="text" class="card-desc" data-testid="club-description-text">{{ props.text }}</p>
    <button
      v-if="open || overflowing"
      type="button"
      class="desc-more"
      :aria-expanded="open ? 'true' : 'false'"
      data-testid="description-expand-button"
      @click="toggle"
    >
      {{ open ? 'Свернуть' : 'Читать ещё' }}
    </button>
  </div>
</template>
