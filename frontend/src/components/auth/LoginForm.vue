<script setup lang="ts">
import { computed, shallowRef, watch } from 'vue'

import AuthField from '@/components/auth/AuthField.vue'
import type { AuthMethod, AuthStep } from '@/composables/useAuthFlow'

const props = defineProps<{
  pending: boolean
  error: string | null
  method: AuthMethod
  step: AuthStep
}>()

const emit = defineEmits<{
  login: [payload: { email: string; password: string }]
  sendEmail: [email: string]
  mfa: [code: string]
  back: []
  fallback: []
  'update:method': [method: AuthMethod]
}>()

const email = shallowRef('')
const password = shallowRef('')
const code = shallowRef('')
const emailError = shallowRef('')
const passwordError = shallowRef('')
const codeError = shallowRef('')

const isEmailMethod = computed(() => props.method === 'email')
const isMfa = computed(() => props.step === 'mfa')
const isEmailSent = computed(() => props.step === 'email-sent')

watch(email, () => {
  emailError.value = ''
})

watch(password, () => {
  passwordError.value = ''
})

watch(code, () => {
  codeError.value = ''
})

const submitLabel = computed(() => {
  if (props.pending) return isMfa.value ? 'Проверяем…' : isEmailMethod.value ? 'Отправляем…' : 'Входим…'
  if (isMfa.value) return 'Подтвердить код'
  return isEmailMethod.value ? 'Отправить ссылку' : 'Войти'
})

function validateEmail(): boolean {
  const value = email.value.trim()
  if (!value) {
    emailError.value = 'Введите email'
    return false
  }
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) {
    emailError.value = 'Похоже, в email опечатка'
    return false
  }
  emailError.value = ''
  return true
}

function submit(): void {
  if (props.pending) return

  if (isMfa.value) {
    if (code.value.trim().length < 6) {
      codeError.value = 'Введите код из приложения'
      return
    }
    codeError.value = ''
    emit('mfa', code.value.trim())
    return
  }

  if (!validateEmail()) return

  const normalizedEmail = email.value.trim().toLowerCase()

  if (isEmailMethod.value) {
    emit('sendEmail', normalizedEmail)
    return
  }

  if (password.value.length < 1) {
    passwordError.value = 'Введите пароль'
    return
  }
  passwordError.value = ''
  emit('login', { email: normalizedEmail, password: password.value })
}

function changeMethod(method: AuthMethod): void {
  if (props.pending) return
  emailError.value = ''
  passwordError.value = ''
  codeError.value = ''
  emit('update:method', method)
}
</script>

<template>
  <div v-if="isEmailSent" class="auth-success" data-testid="login-email-sent">
    <span class="auth-success-icon" aria-hidden="true">
      <svg
        width="24"
        height="24"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="1.8"
        stroke-linecap="round"
        stroke-linejoin="round"
      >
        <rect x="3" y="5" width="18" height="14" rx="2" />
        <path d="m3 7 9 6 9-6" />
      </svg>
    </span>
    <div>
      <h2 class="auth-success-title">Проверьте почту</h2>
      <p class="auth-success-text">
        Отправили ссылку для входа на <strong>{{ email }}</strong>. Она живёт 30 минут.
      </p>
      <button type="button" class="auth-link-button" @click="emit('back')">
        Отправить ещё раз
      </button>
    </div>
  </div>

  <template v-else>
    <div v-if="!isMfa" class="auth-method-switch" role="group" aria-label="Способ входа">
      <button
        type="button"
        class="auth-method"
        :class="{ 'is-active': !isEmailMethod }"
        :disabled="pending"
        data-testid="login-password-button"
        @click="changeMethod('password')"
      >
        Пароль
      </button>
      <button
        type="button"
        class="auth-method"
        :class="{ 'is-active': isEmailMethod }"
        :disabled="pending"
        data-testid="login-email-button"
        @click="changeMethod('email')"
      >
        Ссылка на почту
      </button>
    </div>

    <div v-if="isMfa" class="auth-mfa-head">
      <span class="auth-mfa-icon" aria-hidden="true">
        <svg
          width="20"
          height="20"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="1.8"
          stroke-linecap="round"
          stroke-linejoin="round"
        >
          <rect x="4" y="11" width="16" height="10" rx="2" />
          <path d="M8 11V7a4 4 0 0 1 8 0v4" />
        </svg>
      </span>
      <div>
        <h2 class="auth-mfa-title">Второй фактор</h2>
        <p class="auth-mfa-text">Введите код из приложения-аутентификатора.</p>
      </div>
    </div>

    <p v-if="error" class="auth-alert" role="alert" data-testid="login-error">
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

    <form class="auth-form" novalidate @submit.prevent="submit">
      <AuthField
        v-if="isMfa"
        id="auth-mfa-code"
        v-model="code"
        label="Код"
        type="text"
        autocomplete="one-time-code"
        inputmode="numeric"
        placeholder="123456"
        :error="codeError"
        :disabled="pending"
        testid="login-mfa-code"
      />

      <template v-else>
        <AuthField
          id="auth-email"
          v-model="email"
          label="Email"
          type="email"
          autocomplete="email"
          placeholder="you@example.com"
          :error="emailError"
          :disabled="pending"
          required
          testid="login-email-input"
        />

        <AuthField
          v-if="!isEmailMethod"
          id="auth-password"
          v-model="password"
          label="Пароль"
          type="password"
          autocomplete="current-password"
          placeholder="Ваш пароль"
          :error="passwordError"
          :disabled="pending"
          required
          testid="login-password-input"
        />
      </template>

      <button
        type="submit"
        class="auth-submit"
        :class="{ 'auth-submit--secondary': isEmailMethod && !isMfa }"
        :disabled="pending"
        :aria-busy="pending ? 'true' : 'false'"
        data-testid="login-submit"
      >
        <span v-if="pending" class="auth-spinner" aria-hidden="true"></span>
        {{ submitLabel }}
      </button>

      <button v-if="isMfa" type="button" class="auth-link-button" @click="emit('fallback')">
        Другой способ входа
      </button>
    </form>
  </template>
</template>
