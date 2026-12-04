<script setup lang="ts">
import { useTemplateRef } from 'vue'

import UserAvatar from '@/components/profile/UserAvatar.vue'
import { AVATAR_ACCEPT } from '@/utils/avatar'

defineProps<{
  src: string | null
  initials: string
  busy: boolean
  error: string
}>()

const emit = defineEmits<{
  select: [file: File]
  remove: []
}>()

const input = useTemplateRef<HTMLInputElement>('input')

function openPicker(): void {
  if (!input.value) return
  // Сбрасываем значение: повторный выбор того же файла тоже должен
  // срабатывать как change.
  input.value.value = ''
  input.value.click()
}

function onChange(event: Event): void {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  target.value = ''
  if (file) emit('select', file)
}
</script>

<template>
  <div class="avatar-uploader">
    <div class="avatar-uploader-frame" :aria-busy="busy ? 'true' : 'false'">
      <UserAvatar :src="src" :initials="initials" size="lg" />

      <div class="avatar-uploader-actions">
        <button
          type="button"
          class="avatar-action avatar-action--primary"
          aria-label="Загрузить фото профиля"
          title="Загрузить фото"
          data-testid="avatar-upload-button"
          :disabled="busy"
          @click="openPicker"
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
            <path d="M12 5v14" />
            <path d="M5 12h14" />
          </svg>
        </button>

        <button
          v-if="src"
          type="button"
          class="avatar-action avatar-action--remove"
          aria-label="Удалить фото профиля"
          title="Удалить фото"
          data-testid="avatar-remove-button"
          :disabled="busy"
          @click="emit('remove')"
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
            <path d="M6 6l12 12" />
            <path d="M18 6 6 18" />
          </svg>
        </button>
      </div>

      <span v-if="busy" class="avatar-uploader-busy" aria-hidden="true">
        <span class="auth-spinner"></span>
      </span>
    </div>

    <input
      ref="input"
      class="avatar-uploader-input"
      type="file"
      :accept="AVATAR_ACCEPT"
      tabindex="-1"
      aria-hidden="true"
      data-testid="avatar-file-input"
      @change="onChange"
    />

    <p v-if="error" class="avatar-uploader-error" role="alert" data-testid="avatar-error-text">
      {{ error }}
    </p>
  </div>
</template>

<style scoped>
.avatar-uploader {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 8px;
  flex-shrink: 0;
}

.avatar-uploader-frame {
  position: relative;
  border-radius: 20px;
}

.avatar-uploader-actions {
  position: absolute;
  inset: 0;
  pointer-events: none;
}

.avatar-action {
  position: absolute;
  display: grid;
  place-items: center;
  width: 28px;
  height: 28px;
  padding: 0;
  border: 1px solid transparent;
  border-radius: 50%;
  background: var(--color-surface);
  box-shadow:
    0 0 0 1px oklch(0 0 0 / 0.06),
    0 2px 8px oklch(0 0 0 / 0.16);
  cursor: pointer;
  pointer-events: auto;
  transition:
    background-color 150ms var(--ease-out),
    color 150ms var(--ease-out),
    scale 150ms var(--ease-out);
}

.avatar-action--primary {
  right: -6px;
  bottom: -6px;
  color: var(--color-text);
}

.avatar-action--remove {
  top: -6px;
  right: -6px;
  color: var(--color-text-secondary);
}

@media (hover: hover) and (pointer: fine) {
  .avatar-action--primary:hover:not(:disabled) {
    background:
      linear-gradient(var(--color-brand-soft), var(--color-brand-soft)), var(--color-surface);
    color: var(--color-brand);
  }

  .avatar-action--remove:hover:not(:disabled) {
    background:
      linear-gradient(var(--color-error-soft), var(--color-error-soft)), var(--color-surface);
    color: var(--color-error);
  }
}

@media (prefers-reduced-motion: no-preference) {
  .avatar-action:active:not(:disabled) {
    scale: 0.96;
  }
}

.avatar-action:focus-visible {
  outline: 2px solid var(--color-brand);
  outline-offset: 2px;
}

.avatar-action:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.avatar-uploader-busy {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
  border-radius: inherit;
  background: oklch(0.2 0 0 / 0.5);
}

.avatar-uploader-busy .auth-spinner {
  border-color: rgba(255, 255, 255, 0.35);
  border-top-color: #ffffff;
}

.avatar-uploader-input {
  position: absolute;
  width: 1px;
  height: 1px;
  margin: -1px;
  padding: 0;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
  border: 0;
}

.avatar-uploader-error {
  max-width: 230px;
  margin: 0;
  font-family: var(--font-body);
  font-size: 12px;
  line-height: 1.4;
  color: #b23a3a;
}

@media (max-width: 720px) {
  .avatar-uploader-frame {
    border-radius: 18px;
  }
}

@media (max-width: 480px) {
  .avatar-uploader-frame {
    border-radius: 16px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .avatar-uploader-busy .auth-spinner {
    animation: none;
  }
}
</style>
