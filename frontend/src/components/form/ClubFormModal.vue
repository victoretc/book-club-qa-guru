<script setup lang="ts">
import { nextTick, onUnmounted, shallowRef, useTemplateRef, watch } from 'vue'
import { useRouter } from 'vue-router'

import ClubForm from '@/components/form/ClubForm.vue'
import { useClubFormModal } from '@/composables/useClubFormModal'
import { useToast } from '@/composables/useToast'

const { isOpen, close } = useClubFormModal()
const { show } = useToast()
const router = useRouter()

const panel = useTemplateRef<HTMLElement>('panel')
const lastFocused = shallowRef<HTMLElement | null>(null)

const FOCUSABLE =
  'a[href], button:not([disabled]), input:not([disabled]), textarea:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])'

function restoreFocus(): void {
  lastFocused.value?.focus?.()
  lastFocused.value = null
}

function requestClose(): void {
  close()
}

function onKeydown(event: KeyboardEvent): void {
  if (!isOpen.value) return

  if (event.key === 'Escape') {
    event.preventDefault()
    close()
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
  isOpen,
  async (open) => {
    document.body.classList.toggle('modal-open', open)
    if (open) {
      lastFocused.value = document.activeElement as HTMLElement | null
      document.addEventListener('keydown', onKeydown)
      await nextTick()
      return
    }

    document.removeEventListener('keydown', onKeydown)
    restoreFocus()
  },
  { immediate: true },
)

function onSuccess(slug: string): void {
  close()
  show('Клуб добавлен в каталог')
  void router.push({ name: 'club', params: { slug } })
}

onUnmounted(() => {
  document.body.classList.remove('modal-open')
  document.removeEventListener('keydown', onKeydown)
})
</script>

<template>
  <Teleport to="body">
    <Transition name="modal">
      <div
        v-if="isOpen"
        class="modal club-form-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="club-form-modal-title"
        data-testid="add-book-modal"
      >
        <div class="modal-backdrop" @click="requestClose"></div>
        <div ref="panel" class="modal-panel club-form-panel">
          <div class="modal-head">
            <h2 id="club-form-modal-title" class="modal-title" data-testid="add-book-modal-title">
              Добавить книгу
            </h2>
            <button
              type="button"
              class="modal-close"
              aria-label="Закрыть"
              data-testid="add-book-modal-close-button"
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

          <ClubForm @success="onSuccess" />
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.club-form-modal {
  padding: clamp(16px, 6vh, 56px) 16px;
}

.club-form-panel {
  width: 100%;
  max-width: 720px;
  max-height: calc(100svh - clamp(16px, 6vh, 56px) - 32px);
  padding: 0;
  gap: 0;
  overflow-y: auto;
  overscroll-behavior: contain;
  scrollbar-gutter: stable;
  border-radius: 20px;
  animation: none;
}

.club-form-panel .modal-head {
  position: sticky;
  top: 0;
  z-index: 2;
  padding: 32px 32px 20px;
  background: var(--color-surface);
}

.club-form-panel .modal-title {
  font-size: 26px;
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

.modal-enter-active .club-form-panel {
  transition-property: transform, opacity;
  transition-duration: 250ms;
  transition-timing-function: cubic-bezier(0.2, 0, 0, 1);
}

.modal-leave-active .club-form-panel {
  transition-property: transform, opacity;
  transition-duration: 150ms;
  transition-timing-function: ease-out;
}

.modal-enter-from .club-form-panel {
  transform: translateY(12px);
  opacity: 0;
}

.modal-leave-to .club-form-panel {
  transform: translateY(8px);
  opacity: 0;
}

@media (prefers-reduced-motion: reduce) {
  .modal-enter-active,
  .modal-leave-active,
  .modal-enter-active .club-form-panel,
  .modal-leave-active .club-form-panel {
    transition: opacity 150ms ease-out;
  }

  .modal-enter-from .club-form-panel,
  .modal-leave-to .club-form-panel {
    transform: none;
  }
}

@media (max-width: 600px) {
  .club-form-modal {
    padding: 16px 16px calc(16px + env(safe-area-inset-bottom));
  }

  .club-form-panel {
    max-height: calc(100svh - 32px - env(safe-area-inset-bottom));
  }

  .club-form-panel .modal-head {
    padding: 20px 20px 14px;
  }

  .club-form-panel .modal-title {
    font-size: 23px;
  }
}

@media (max-height: 640px) {
  .club-form-modal {
    padding-top: 12px;
  }

  .club-form-panel {
    max-height: calc(100svh - 44px);
  }
}
</style>
