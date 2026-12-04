<script setup lang="ts">
import { computed, nextTick, shallowRef, useTemplateRef, watch } from 'vue'

import AuthField from '@/components/auth/AuthField.vue'
import type { AuthMethod, AuthStep } from '@/composables/useAuthFlow'

const props = defineProps<{
  pending: boolean
  error: string | null
  method: AuthMethod
  step: AuthStep
}>()

const emit = defineEmits<{
  login: [payload: { identifier: string; password: string }]
  sendEmail: [email: string]
  mfa: [code: string]
  back: []
  fallback: []
  'update:method': [method: AuthMethod]
}>()

const identifier = shallowRef('')
const password = shallowRef('')
const code = shallowRef('')
const identifierError = shallowRef('')
const passwordError = shallowRef('')
const codeError = shallowRef('')
const successTitle = useTemplateRef<HTMLElement>('successTitle')

const isEmailMethod = computed(() => props.method === 'email')
const isMfa = computed(() => props.step === 'mfa')
const isEmailSent = computed(() => props.step === 'email-sent')

const identifierLabel = computed(() => (isEmailMethod.value ? 'Электропочта' : 'Никнейм'))
const identifierPlaceholder = computed(() =>
  isEmailMethod.value ? 'you@example.com' : 'Ваш никнейм',
)

watch(identifier, () => {
  identifierError.value = ''
})

watch(password, () => {
  passwordError.value = ''
})

watch(code, () => {
  codeError.value = ''
})

// Кнопка отправки исчезает из DOM — фокус не должен улетать в body
// (в модалке это ломало ловушку фокуса). Ведём его на заголовок состояния.
watch(isEmailSent, async (sent) => {
  if (!sent) return
  await nextTick()
  successTitle.value?.focus()
})

const submitLabel = computed(() => {
  if (props.pending)
    return isMfa.value ? 'Проверяем…' : isEmailMethod.value ? 'Отправляем…' : 'Входим…'
  if (isMfa.value) return 'Подтвердить код'
  return isEmailMethod.value ? 'Отправить ссылку' : 'Войти'
})

function validateIdentifier(): boolean {
  const value = identifier.value.trim()
  if (!value) {
    identifierError.value = isEmailMethod.value ? 'Введите email' : 'Введите никнейм'
    return false
  }
  if (isEmailMethod.value && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) {
    identifierError.value = 'Похоже, в email опечатка'
    return false
  }
  identifierError.value = ''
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

  if (!validateIdentifier()) return

  if (isEmailMethod.value) {
    emit('sendEmail', identifier.value.trim().toLowerCase())
    return
  }

  if (password.value.length < 1) {
    passwordError.value = 'Введите пароль'
    return
  }
  passwordError.value = ''
  emit('login', { identifier: identifier.value.trim(), password: password.value })
}

function resend(): void {
  if (props.pending) return
  emit('sendEmail', identifier.value.trim().toLowerCase())
}

function changeMethod(method: AuthMethod): void {
  if (props.pending) return
  identifierError.value = ''
  passwordError.value = ''
  codeError.value = ''
  emit('update:method', method)
}
</script>

<template>
  <div v-if="isEmailSent" class="auth-success" data-testid="login-email-sent-state">
    <div class="auth-success-body">
      <h2 ref="successTitle" class="auth-title" tabindex="-1">Проверьте почту</h2>

      <div class="auth-success-address">
        <p class="auth-success-mail-label">Отправили ссылку для входа на</p>
        <p class="auth-success-email">{{ identifier }}</p>

        <div class="auth-success-meta">
          <p class="auth-success-expiry">Ссылка живёт 30 минут</p>
          <button
            type="button"
            class="auth-success-edit"
            :disabled="pending"
            data-testid="login-edit-email-button"
            @click="emit('back')"
          >
            Изменить адрес
          </button>
        </div>
      </div>
    </div>

    <p v-if="error" class="auth-alert" role="alert" data-testid="login-error-text">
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

    <div class="auth-success-actions">
      <button
        type="button"
        class="auth-submit"
        :disabled="pending"
        :aria-busy="pending ? 'true' : 'false'"
        data-testid="login-resend-button"
        @click="resend"
      >
        <span v-if="pending" class="auth-spinner" aria-hidden="true"></span>
        {{ pending ? 'Отправляем…' : 'Отправить ещё раз' }}
      </button>
    </div>
  </div>

  <template v-else>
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

    <p v-if="error" class="auth-alert" role="alert" data-testid="login-error-text">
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

    <form class="auth-form" novalidate data-testid="login-form" @submit.prevent="submit">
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
          id="auth-identifier"
          v-model="identifier"
          :label="identifierLabel"
          :type="isEmailMethod ? 'email' : 'text'"
          :autocomplete="isEmailMethod ? 'email' : 'username'"
          :placeholder="identifierPlaceholder"
          :error="identifierError"
          :disabled="pending"
          required
          testid="login-identifier-input"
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
        :disabled="pending"
        :aria-busy="pending ? 'true' : 'false'"
        data-testid="login-submit-button"
      >
        <span v-if="pending" class="auth-spinner" aria-hidden="true"></span>
        {{ submitLabel }}
      </button>

      <button
        v-if="isMfa"
        type="button"
        class="auth-link-button"
        data-testid="login-mfa-fallback-button"
        @click="emit('fallback')"
      >
        Другой способ входа
      </button>

      <button
        v-else
        type="button"
        class="auth-method-link"
        :disabled="pending"
        :data-testid="isEmailMethod ? 'login-password-button' : 'login-email-button'"
        @click="changeMethod(isEmailMethod ? 'password' : 'email')"
      >
        {{ isEmailMethod ? 'Войти с паролем' : 'Войти по ссылке на почту' }}
      </button>
    </form>
  </template>
</template>
