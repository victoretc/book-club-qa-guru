<script setup lang="ts">
import { computed, shallowRef, watch } from 'vue'

import AuthField from '@/components/auth/AuthField.vue'

const props = defineProps<{
  pending: boolean
  error: string | null
}>()

const emit = defineEmits<{
  submit: [payload: { name: string; email: string; password: string }]
}>()

const name = shallowRef('')
const email = shallowRef('')
const password = shallowRef('')
const passwordRepeat = shallowRef('')

const nameError = shallowRef('')
const emailError = shallowRef('')
const passwordError = shallowRef('')
const repeatError = shallowRef('')

watch(name, () => {
  nameError.value = ''
})

watch(email, () => {
  emailError.value = ''
})

watch(password, () => {
  passwordError.value = ''
})

watch(passwordRepeat, () => {
  repeatError.value = ''
})

const submitLabel = computed(() => (props.pending ? 'Создаём аккаунт…' : 'Создать аккаунт'))

function validate(): boolean {
  let valid = true

  if (!name.value.trim()) {
    nameError.value = 'Как к вам обращаться?'
    valid = false
  } else {
    nameError.value = ''
  }

  const emailValue = email.value.trim()
  if (!emailValue) {
    emailError.value = 'Введите email'
    valid = false
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(emailValue)) {
    emailError.value = 'Похоже, в email опечатка'
    valid = false
  } else {
    emailError.value = ''
  }

  if (password.value.length < 8) {
    passwordError.value = 'Минимум 8 символов'
    valid = false
  } else {
    passwordError.value = ''
  }

  if (passwordRepeat.value !== password.value) {
    repeatError.value = 'Пароли не совпадают'
    valid = false
  } else {
    repeatError.value = ''
  }

  return valid
}

function submit(): void {
  if (props.pending || !validate()) return
  emit('submit', {
    name: name.value.trim(),
    email: email.value.trim().toLowerCase(),
    password: password.value,
  })
}
</script>

<template>
  <form class="auth-form" novalidate @submit.prevent="submit">
    <p v-if="error" class="auth-alert" role="alert" data-testid="register-error">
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
        <circle cx="12" cy="12" r="10" />
        <path d="M12 8v4" />
        <path d="M12 16h.01" />
      </svg>
      <span>{{ error }}</span>
    </p>

    <AuthField
      id="register-name"
      v-model="name"
      label="Имя"
      autocomplete="name"
      placeholder="Как вас зовут"
      :error="nameError"
      :disabled="pending"
      required
      testid="register-name-input"
    />

    <AuthField
      id="register-email"
      v-model="email"
      label="Email"
      type="email"
      autocomplete="email"
      placeholder="you@example.com"
      :error="emailError"
      :disabled="pending"
      required
      testid="register-email-input"
    />

    <AuthField
      id="register-password"
      v-model="password"
      label="Пароль"
      type="password"
      autocomplete="new-password"
      placeholder="Минимум 8 символов"
      :error="passwordError"
      :disabled="pending"
      required
      testid="register-password-input"
    />

    <AuthField
      id="register-password-repeat"
      v-model="passwordRepeat"
      label="Повторите пароль"
      type="password"
      autocomplete="new-password"
      placeholder="Ещё раз"
      :error="repeatError"
      :disabled="pending"
      required
      testid="register-password-repeat-input"
    />

    <button
      type="submit"
      class="auth-submit"
      :disabled="pending"
      :aria-busy="pending ? 'true' : 'false'"
      data-testid="register-submit"
    >
      <span v-if="pending" class="auth-spinner" aria-hidden="true"></span>
      {{ submitLabel }}
    </button>
  </form>
</template>
