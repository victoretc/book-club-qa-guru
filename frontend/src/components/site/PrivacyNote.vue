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
    <p class="privacy-note-text">Мы не собираем ваши данные</p>
    <button type="button" class="base-btn base-btn--brand-outline privacy-note-ok" data-testid="privacy-ok-button" @click="accept">
      Ок
    </button>
  </div>
</template>
