<script setup lang="ts">
import { onMounted, shallowRef } from 'vue'

const STORAGE_KEY = 'book_club_privacy_ok'
const hidden = shallowRef(true)

onMounted(() => {
  try {
    if (localStorage.getItem(STORAGE_KEY) === '1') return
  } catch {
    // localStorage недоступен — показываем плашку каждый раз.
  }
  hidden.value = false
})

function accept(): void {
  hidden.value = true
  try {
    localStorage.setItem(STORAGE_KEY, '1')
  } catch {
    // Нечего сохранять — плашка просто закроется.
  }
}
</script>

<template>
  <div v-if="!hidden" class="privacy-note" role="note" data-testid="privacy-note">
    <div class="privacy-note-head">
      <span class="privacy-note-icon" aria-hidden="true">
        <svg
          width="20"
          height="20"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="1.8"
          stroke-linecap="round"
          stroke-linejoin="round"
        >
          <rect x="4" y="11" width="16" height="10" rx="2" />
          <path d="M8 11V7a4 4 0 0 1 8 0v4" />
        </svg>
      </span>
      <div class="privacy-note-copy">
        <p class="privacy-note-title">Мы не собираем ваши данные</p>
        <p class="privacy-note-text">Ваш выбор хранится только в этом браузере.</p>
      </div>
    </div>
    <button type="button" class="privacy-note-ok" data-testid="privacy-ok-button" @click="accept">
      Ок
    </button>
  </div>
</template>
