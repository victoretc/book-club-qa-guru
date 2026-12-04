<script setup lang="ts">
import { computed, shallowRef, watch } from 'vue'

import AuthField from '@/components/auth/AuthField.vue'

const props = defineProps<{
  pending: boolean
  error: string | null
}>()

const emit = defineEmits<{
  submit: [payload: { username: string; password: string }]
  emailLogin: []
}>()

const username = shallowRef('')
const password = shallowRef('')
const passwordRepeat = shallowRef('')

const usernameError = shallowRef('')
const passwordError = shallowRef('')
const repeatError = shallowRef('')

watch(username, () => {
  usernameError.value = ''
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

  if (!username.value.trim()) {
    usernameError.value = 'Придумайте никнейм'
    valid = false
  } else if (username.value.trim().length < 3) {
    usernameError.value = 'Минимум 3 символа'
    valid = false
  } else {
    usernameError.value = ''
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
    username: username.value.trim(),
    password: password.value,
  })
}
</script>

<template>
  <form class="auth-form" novalidate data-testid="register-form" @submit.prevent="submit">
    <p v-if="error" class="auth-alert" role="alert" data-testid="register-error-text">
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
      id="register-username"
      v-model="username"
      label="Никнейм"
      autocomplete="username"
      placeholder="Ваш никнейм"
      :error="usernameError"
      :disabled="pending"
      required
      testid="register-username-input"
    />

    <AuthField
      id="register-password"
      v-model="password"
      label="Пароль"
      type="password"
      autocomplete="new-password"
      placeholder="Минимум 8 символов"
      hint="Минимум 8 символов. Не используйте простые пароли — добавьте слова, цифры или символы."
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
      data-testid="register-submit-button"
    >
      <span v-if="pending" class="auth-spinner" aria-hidden="true"></span>
      {{ submitLabel }}
    </button>

    <button
      type="button"
      class="auth-method-link"
      :disabled="pending"
      data-testid="register-email-login-button"
      @click="emit('emailLogin')"
    >
      Войти по ссылке на почту
    </button>
  </form>
</template>
