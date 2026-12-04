<script setup lang="ts">
import { computed, shallowRef } from 'vue'

const props = withDefaults(
  defineProps<{
    id: string
    label: string
    modelValue: string
    type?: 'text' | 'email' | 'password'
    autocomplete?: string
    inputmode?: 'text' | 'numeric' | 'email'
    placeholder?: string
    hint?: string
    error?: string
    required?: boolean
    disabled?: boolean
    testid?: string
  }>(),
  {
    type: 'text',
    placeholder: '',
    hint: '',
    error: '',
    required: false,
    disabled: false,
  },
)

const emit = defineEmits<{
  'update:modelValue': [value: string]
}>()

const revealed = shallowRef(false)
const isPassword = computed(() => props.type === 'password')
const inputType = computed(() => (isPassword.value && revealed.value ? 'text' : props.type))
const describedBy = computed(() => {
  if (props.error) return `${props.id}-error`
  if (props.hint) return `${props.id}-hint`
  return undefined
})
</script>

<template>
  <div class="auth-field" :class="{ 'auth-field--invalid': Boolean(error) }">
    <label class="auth-field-label" :for="id">
      {{ label }}
      <span v-if="required" class="auth-field-required" aria-hidden="true">*</span>
    </label>

    <div class="auth-field-control">
      <input
        :id="id"
        class="auth-input"
        :class="{ 'auth-input--with-toggle': isPassword }"
        :type="inputType"
        :value="modelValue"
        :placeholder="placeholder"
        :autocomplete="autocomplete"
        :inputmode="inputmode"
        :required="required"
        :disabled="disabled"
        :aria-invalid="error ? 'true' : undefined"
        :aria-describedby="describedBy"
        :data-testid="testid"
        @input="emit('update:modelValue', ($event.target as HTMLInputElement).value)"
      />

      <button
        v-if="isPassword"
        type="button"
        class="auth-field-toggle"
        :aria-label="revealed ? 'Скрыть пароль' : 'Показать пароль'"
        :aria-pressed="revealed ? 'true' : 'false'"
        :data-testid="testid ? `${testid}-visibility-button` : undefined"
        :disabled="disabled"
        @click="revealed = !revealed"
      >
        <svg
          v-if="revealed"
          width="18"
          height="18"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="1.8"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <path
            d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94"
          />
          <path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19" />
          <path d="m14.12 14.12a3 3 0 1 1-4.24-4.24" />
          <path d="m1 1 22 22" />
        </svg>
        <svg
          v-else
          width="18"
          height="18"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="1.8"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12Z" />
          <circle cx="12" cy="12" r="3" />
        </svg>
      </button>
    </div>

    <p
      v-if="error"
      :id="`${id}-error`"
      class="auth-field-error"
      role="alert"
      :data-testid="testid ? `${testid}-error-text` : undefined"
    >
      {{ error }}
    </p>
    <p
      v-else-if="hint"
      :id="`${id}-hint`"
      class="auth-field-hint"
      :data-testid="testid ? `${testid}-hint-text` : undefined"
    >
      {{ hint }}
    </p>
  </div>
</template>
