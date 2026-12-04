<script setup lang="ts">
import { computed, nextTick, onUnmounted, shallowRef, useTemplateRef, watch } from 'vue'
import { Cropper } from 'vue-advanced-cropper'
import 'vue-advanced-cropper/dist/style.css'

const props = defineProps<{
  open: boolean
  src: string
  saving: boolean
  error: string
}>()

const emit = defineEmits<{
  close: []
  save: [canvas: HTMLCanvasElement]
}>()

const panel = useTemplateRef<HTMLElement>('panel')
const closeButton = useTemplateRef<HTMLButtonElement>('closeButton')
const cropper = useTemplateRef<{ getResult: () => { canvas?: HTMLCanvasElement } }>('cropper')
const lastFocused = shallowRef<HTMLElement | null>(null)

// Мягкий фон из самого фото вместо чёрных полос по бокам, когда
// изображение уже кроп-квадрата.
const backdropStyle = computed(() => ({
  backgroundImage: props.src ? `url(${props.src})` : undefined,
}))

const FOCUSABLE = 'button:not([disabled]), input:not([disabled]), [tabindex]:not([tabindex="-1"])'

function requestClose(): void {
  if (props.saving) return
  emit('close')
}

function confirm(): void {
  if (props.saving) return
  const result = cropper.value?.getResult()
  if (!result?.canvas) return
  emit('save', result.canvas)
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
      closeButton.value?.focus()
      return
    }

    document.removeEventListener('keydown', onKeydown)
    lastFocused.value?.focus?.()
    lastFocused.value = null
  },
  { immediate: true },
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
        class="modal avatar-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="avatar-modal-title"
        data-testid="avatar-modal"
      >
        <div class="modal-backdrop" @click="requestClose"></div>
        <div ref="panel" class="modal-panel avatar-modal-panel">
          <div class="modal-head">
            <h2 id="avatar-modal-title" class="modal-title">Фото профиля</h2>
            <button
              ref="closeButton"
              type="button"
              class="modal-close"
              aria-label="Закрыть"
              :disabled="saving"
              data-testid="avatar-modal-close-button"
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

          <p class="avatar-modal-hint">
            Перетащите фото и настройте масштаб — в профиль попадёт квадрат.
          </p>

          <div class="avatar-modal-stage">
            <div class="avatar-modal-backdrop" :style="backdropStyle" aria-hidden="true"></div>
            <Cropper
              ref="cropper"
              class="avatar-cropper"
              :src="src"
              :auto-zoom="true"
              image-restriction="fill-area"
              :stencil-props="{ aspectRatio: 1, resizable: false }"
            />
          </div>

          <p
            v-if="error"
            class="auth-alert avatar-modal-error"
            role="alert"
            data-testid="avatar-modal-error-text"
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
              <circle cx="12" cy="12" r="10" />
              <line x1="12" y1="8" x2="12" y2="12" />
              <line x1="12" y1="16" x2="12.01" y2="16" />
            </svg>
            <span>{{ error }}</span>
          </p>

          <div class="avatar-modal-actions">
            <button
              type="button"
              class="avatar-modal-cancel"
              :disabled="saving"
              data-testid="avatar-modal-cancel-button"
              @click="requestClose"
            >
              Отмена
            </button>
            <button
              type="button"
              class="avatar-modal-save"
              :disabled="saving"
              :aria-busy="saving ? 'true' : 'false'"
              data-testid="avatar-modal-save-button"
              @click="confirm"
            >
              <span v-if="saving" class="auth-spinner" aria-hidden="true"></span>
              {{ saving ? 'Сохраняем…' : 'Сохранить' }}
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.avatar-modal-panel {
  max-width: 560px;
  gap: 18px;
  padding: 28px;
  max-height: calc(100svh - 40px);
  overflow-y: auto;
  overscroll-behavior: contain;
}

.avatar-modal-hint {
  margin: -4px 0 0;
  font-family: var(--font-body);
  font-size: 13px;
  line-height: 1.45;
  color: var(--color-text-secondary);
}

.avatar-modal-stage {
  position: relative;
  /* Квадрат, а не широкая сцена: фото всегда заполняет кроп целиком,
     поэтому по бокам не остаётся полос фона. */
  width: min(100%, 420px, 46vh);
  aspect-ratio: 1;
  margin-inline: auto;
  overflow: hidden;
  border-radius: 16px;
  background: var(--color-bg);
}

.avatar-modal-backdrop {
  position: absolute;
  inset: -24px;
  background-position: center;
  background-size: cover;
  filter: blur(28px) saturate(0.85);
  transform: scale(1.08);
  opacity: 0.65;
  pointer-events: none;
}

.avatar-cropper {
  position: relative;
  z-index: 1;
  width: 100%;
  height: 100%;
  background: transparent;
}

.avatar-cropper :deep(.vue-advanced-cropper__background) {
  background: transparent;
}

.avatar-cropper :deep(.vue-advanced-cropper__foreground) {
  background: oklch(0 0 0 / 0.42);
}

.avatar-cropper :deep(.vue-advanced-cropper__stencil-wrapper) {
  border-radius: 12px;
  outline: 2px solid oklch(1 0 0 / 0.92);
  outline-offset: -2px;
}

.avatar-cropper :deep(.vue-line-wrapper),
.avatar-cropper :deep(.vue-handler-wrapper) {
  display: none;
}

.avatar-modal-error {
  margin: 0;
}

.avatar-modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.avatar-modal-cancel,
.avatar-modal-save {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  height: 44px;
  padding: 0 20px;
  border-radius: 12px;
  font-family: var(--font-body);
  font-size: 14px;
  font-weight: 500;
  line-height: 1.2;
  letter-spacing: -0.01em;
  cursor: pointer;
  transition:
    background-color 150ms var(--ease-out),
    color 150ms var(--ease-out),
    scale 150ms var(--ease-out);
}

.avatar-modal-cancel {
  border: 1px solid var(--color-stroke-subtle);
  background: transparent;
  color: var(--color-text);
}

.avatar-modal-save {
  border: 0;
  background: var(--color-ink);
  color: #ffffff;
}

@media (hover: hover) and (pointer: fine) {
  .avatar-modal-cancel:hover:not(:disabled) {
    background: var(--color-bg);
  }

  .avatar-modal-save:hover:not(:disabled) {
    background: #2e2e2e;
  }
}

@media (prefers-reduced-motion: no-preference) {
  .avatar-modal-cancel:active:not(:disabled),
  .avatar-modal-save:active:not(:disabled) {
    scale: 0.96;
  }
}

.avatar-modal-cancel:focus-visible,
.avatar-modal-save:focus-visible {
  outline: 2px solid var(--color-brand);
  outline-offset: 3px;
}

.avatar-modal-cancel:disabled,
.avatar-modal-save:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.avatar-modal-save .auth-spinner {
  width: 14px;
  height: 14px;
  border-color: rgba(255, 255, 255, 0.35);
  border-top-color: #ffffff;
}

@media (max-width: 600px) {
  .avatar-modal-panel {
    padding: 20px;
    border-radius: 16px;
  }

  .avatar-modal-stage {
    width: min(100%, 320px, 42vh);
  }

  .avatar-modal-actions {
    gap: 8px;
  }

  .avatar-modal-cancel,
  .avatar-modal-save {
    flex: 1;
    padding: 0 12px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .avatar-modal-save .auth-spinner {
    animation: none;
  }
}
</style>
