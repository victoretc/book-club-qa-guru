<script setup lang="ts">
import { computed, onMounted, onUnmounted, shallowRef, useTemplateRef } from 'vue'

import { useToast } from '@/composables/useToast'

const props = defineProps<{ url: string; title: string }>()

const open = shallowRef(false)
const root = useTemplateRef<HTMLElement>('root')
const button = useTemplateRef<HTMLButtonElement>('button')
const { show } = useToast()

const telegramHref = computed(
  () =>
    `https://t.me/share/url?url=${encodeURIComponent(props.url)}&text=${encodeURIComponent(props.title)}`,
)

function toggle(): void {
  open.value = !open.value
}

async function copyLink(): Promise<void> {
  try {
    if (navigator.clipboard?.writeText) {
      await navigator.clipboard.writeText(props.url)
      show('Ссылка скопирована', 2000)
      open.value = false
      return
    }
    window.prompt('Скопируйте ссылку вручную:', props.url)
  } catch {
    window.prompt('Скопируйте ссылку вручную:', props.url)
  }
}

function onMainClick(): void {
  const isTouch = 'ontouchstart' in window || navigator.maxTouchPoints > 0
  if (isTouch && navigator.share) {
    navigator.share({ title: props.title, url: props.url }).catch(() => undefined)
    return
  }
  toggle()
}

function onDocumentClick(event: MouseEvent): void {
  if (!open.value) return
  if (root.value?.contains(event.target as Node)) return
  open.value = false
}

function onKeydown(event: KeyboardEvent): void {
  if (event.key !== 'Escape' || !open.value) return
  open.value = false
  button.value?.focus()
}

onMounted(() => {
  document.addEventListener('click', onDocumentClick)
  document.addEventListener('keydown', onKeydown)
})

onUnmounted(() => {
  document.removeEventListener('click', onDocumentClick)
  document.removeEventListener('keydown', onKeydown)
})
</script>

<template>
  <div ref="root" class="share">
    <button
      ref="button"
      type="button"
      class="share-link"
      :aria-expanded="open ? 'true' : 'false'"
      aria-haspopup="true"
      aria-label="Поделиться клубом"
      data-testid="share-button"
      @click.stop="onMainClick"
    >
      <svg
        width="16"
        height="16"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
        stroke-linecap="round"
        stroke-linejoin="round"
        aria-hidden="true"
      >
        <circle cx="18" cy="5" r="3" />
        <circle cx="6" cy="12" r="3" />
        <circle cx="18" cy="19" r="3" />
        <line x1="8.59" y1="13.51" x2="15.42" y2="17.49" />
        <line x1="15.41" y1="6.51" x2="8.59" y2="10.49" />
      </svg>
      Поделиться
    </button>

    <div class="share-panel" :class="{ 'is-open': open }" role="menu" data-testid="share-menu">
      <a
        class="share-item"
        :href="telegramHref"
        role="menuitem"
        target="_blank"
        rel="noopener"
        data-testid="share-telegram-link"
      >
        <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
          <path
            d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z"
          />
        </svg>
        Telegram
      </a>
      <button
        type="button"
        class="share-item"
        role="menuitem"
        data-testid="share-copy-button"
        @click="copyLink"
      >
        <svg
          width="16"
          height="16"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <rect x="9" y="9" width="13" height="13" rx="2" />
          <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1" />
        </svg>
        Скопировать ссылку
      </button>
    </div>
  </div>
</template>
