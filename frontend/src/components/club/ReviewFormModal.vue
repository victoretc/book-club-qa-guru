<script setup lang="ts">
import { nextTick, onUnmounted, shallowRef, useTemplateRef, watch } from 'vue'

import ReviewForm from '@/components/club/ReviewForm.vue'
import type { Review, ReviewPayload } from '@/types/api'

const props = defineProps<{
  open: boolean
  review?: Review | null
  submitting?: boolean
  error?: string
}>()

const emit = defineEmits<{
  'update:open': [open: boolean]
  submit: [payload: ReviewPayload]
}>()

const panel = useTemplateRef<HTMLElement>('panel')
const lastFocused = shallowRef<HTMLElement | null>(null)

const FOCUSABLE =
  'a[href], button:not([disabled]), input:not([disabled]), textarea:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])'

function requestClose(): void {
  if (props.submitting) return
  emit('update:open', false)
}

function restoreFocus(): void {
  lastFocused.value?.focus?.()
  lastFocused.value = null
}

function onKeydown(event: KeyboardEvent): void {
  if (!props.open) return

  if (event.key === 'Escape') {
    event.preventDefault()
    requestClose()
    return
  }

  if (event.key !== 'Tab') return

  const items = panel.value
    ? Array.from(panel.value.querySelectorAll<HTMLElement>(FOCUSABLE)).filter(
        (element) => element.offsetParent !== null,
      )
    : []
  if (!items.length) return

  const first = items[0]
  const last = items[items.length - 1]
  if (!first || !last) return

  if (event.shiftKey && document.activeElement === first) {
    event.preventDefault()
    last.focus()
  } else if (!event.shiftKey && document.activeElement === last) {
    event.preventDefault()
    first.focus()
  }
}

watch(
  () => props.open,
  async (open) => {
    document.body.classList.toggle('modal-open', open)
    if (open) {
      lastFocused.value = document.activeElement as HTMLElement | null
      document.addEventListener('keydown', onKeydown)
      await nextTick()
      panel.value?.querySelector<HTMLInputElement>('#review-pages')?.focus()
      return
    }

    document.removeEventListener('keydown', onKeydown)
    restoreFocus()
  },
)

onUnmounted(() => {
  document.body.classList.remove('modal-open')
  document.removeEventListener('keydown', onKeydown)
})
</script>

<template>
  <Teleport to="body">
    <Transition name="modal">
      <div
        v-if="open"
        class="modal review-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="review-modal-title"
        data-testid="review-modal"
      >
        <div class="modal-backdrop" @click="requestClose"></div>
        <div ref="panel" class="modal-panel review-panel">
          <div class="modal-head">
            <h2 id="review-modal-title" class="modal-title" data-testid="review-modal-title">
              {{ review ? 'Редактировать отзыв' : 'Оставить отзыв' }}
            </h2>
            <button
              type="button"
              class="modal-close"
              aria-label="Закрыть"
              data-testid="review-modal-close-button"
              @click="requestClose"
            >
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
                aria-hidden="true"
              >
                <path d="M18 6 6 18M6 6l12 12" />
              </svg>
            </button>
          </div>

          <ReviewForm
            :review="review"
            :submitting="submitting"
            :error="error"
            @submit="emit('submit', $event)"
            @cancel="requestClose"
          />
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.review-modal {
  padding: clamp(48px, 12vh, 96px) 16px 16px;
}

.review-panel {
  max-width: 520px;
  gap: 18px;
}

.modal-enter-active {
  transition: opacity 250ms var(--ease-out);
}

.modal-leave-active {
  transition: opacity 150ms var(--ease-out);
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-active .review-panel {
  transition-property: transform, opacity;
  transition-duration: 250ms;
  transition-timing-function: cubic-bezier(0.2, 0, 0, 1);
}

.modal-leave-active .review-panel {
  transition-property: transform, opacity;
  transition-duration: 150ms;
  transition-timing-function: ease-out;
}

.modal-enter-from .review-panel {
  transform: translateY(12px);
  opacity: 0;
}

.modal-leave-to .review-panel {
  transform: translateY(8px);
  opacity: 0;
}

@media (prefers-reduced-motion: reduce) {
  .modal-enter-active,
  .modal-leave-active,
  .modal-enter-active .review-panel,
  .modal-leave-active .review-panel {
    transition: opacity 150ms ease-out;
  }

  .modal-enter-from .review-panel,
  .modal-leave-to .review-panel {
    transform: none;
  }
}

@media (max-width: 480px) {
  .review-modal {
    padding: 12px 12px calc(12px + env(safe-area-inset-bottom));
  }

  .review-panel {
    max-height: calc(100svh - 24px - env(safe-area-inset-bottom));
    overflow-y: auto;
    overscroll-behavior: contain;
  }
}
</style>
