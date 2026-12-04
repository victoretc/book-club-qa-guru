<script setup lang="ts">
import { computed } from 'vue'

import { useToast } from '@/composables/useToast'

const { message, variant, visible, hide } = useToast()

const isError = computed(() => variant.value === 'error')
</script>

<template>
  <div
    class="fav-toast"
    :class="[{ 'is-visible': visible }, `fav-toast--${variant}`]"
    :role="isError ? 'alert' : 'status'"
    :aria-live="isError ? 'assertive' : 'polite'"
    data-testid="toast-notification"
    @click="hide"
  >
    <span class="fav-toast-icon-wrap" aria-hidden="true">
      <svg
        v-if="isError"
        class="fav-toast-ico"
        width="18"
        height="18"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
        stroke-linecap="round"
        stroke-linejoin="round"
      >
        <circle cx="12" cy="12" r="10" />
        <line x1="12" y1="7.5" x2="12" y2="13" />
        <line x1="12" y1="16.5" x2="12.01" y2="16.5" />
      </svg>
      <svg
        v-else
        class="fav-toast-ico"
        width="18"
        height="18"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
        stroke-linecap="round"
        stroke-linejoin="round"
      >
        <circle cx="12" cy="12" r="10" />
        <polyline points="8 12 11 15 16 9" />
      </svg>
    </span>
    <span class="fav-toast-text" data-testid="toast-text">{{ message }}</span>
    <button
      type="button"
      class="fav-toast-close"
      aria-label="Закрыть уведомление"
      data-testid="toast-close-button"
      @click.stop="hide"
    >
      <svg
        width="14"
        height="14"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
        stroke-linecap="round"
        stroke-linejoin="round"
        aria-hidden="true"
      >
        <line x1="5" y1="5" x2="19" y2="19" />
        <line x1="19" y1="5" x2="5" y2="19" />
      </svg>
    </button>
  </div>
</template>
