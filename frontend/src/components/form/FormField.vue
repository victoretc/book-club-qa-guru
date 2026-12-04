<script setup lang="ts">
defineProps<{
  id: string
  label: string
  error?: string
  hint?: string
  counter?: string
  testid?: string
  required?: boolean
}>()
</script>

<template>
  <div class="field" :class="{ 'field--invalid': Boolean(error) }">
    <label class="field-label" :for="id">
      {{ label }}
      <span v-if="required" class="field-required" aria-hidden="true">*</span>
    </label>

    <slot />

    <div v-if="error || hint || counter" class="field-meta">
      <p
        v-if="error"
        :id="`${id}-error`"
        class="field-error"
        role="alert"
        :data-testid="testid ? `${testid}-error-text` : undefined"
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
          <circle cx="12" cy="12" r="10" />
          <line x1="12" y1="8" x2="12" y2="12" />
          <line x1="12" y1="16" x2="12.01" y2="16" />
        </svg>
        {{ error }}
      </p>
      <p
        v-else-if="hint"
        :id="`${id}-hint`"
        class="field-hint"
        :data-testid="testid ? `${testid}-hint-text` : undefined"
      >
        {{ hint }}
      </p>
      <p
        v-if="counter"
        class="field-counter"
        aria-hidden="true"
        :data-testid="testid ? `${testid}-counter-text` : undefined"
      >
        {{ counter }}
      </p>
    </div>
  </div>
</template>

<style scoped>
.field {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
}

.field-label {
  font-family: var(--font-body);
  font-size: 13px;
  font-weight: 500;
  line-height: 1.3;
  letter-spacing: -0.01em;
  color: var(--color-text);
}

.field-required {
  color: var(--color-text-muted);
}

/* Подсказка/ошибка и счётчик делят одну строку: при появлении ошибки
   высота поля не меняется, поэтому следующее поле не «прыгает» вниз. */
.field-meta {
  display: flex;
  align-items: flex-start;
  gap: 12px;
}

.field-hint,
.field-error {
  display: flex;
  flex: 1 1 auto;
  align-items: flex-start;
  gap: 6px;
  min-width: 0;
  margin: 0;
  font-family: var(--font-body);
  font-size: 12px;
  line-height: 1.4;
}

.field-hint {
  color: var(--color-text-secondary);
}

.field-error {
  color: #b23a3a;
}

.field-error svg {
  flex-shrink: 0;
  margin-top: 1px;
}

.field-counter {
  flex: none;
  margin: 0 0 0 auto;
  font-family: var(--font-body);
  font-size: 12px;
  line-height: 1.4;
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
  color: var(--color-text-secondary);
}
</style>
