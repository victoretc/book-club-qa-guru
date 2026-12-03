<script setup lang="ts">
import { computed, shallowRef } from 'vue'
import { useRoute } from 'vue-router'

import { API_BASE_URL } from '@/api/client'
import LoginForm from '@/components/auth/LoginForm.vue'
import RegisterForm from '@/components/auth/RegisterForm.vue'
import InteractiveGrid from '@/components/landing/InteractiveGrid.vue'
import { useAuthFlow, type AuthMethod } from '@/composables/useAuthFlow'

type AuthMode = 'login' | 'register'

const route = useRoute()
const flow = useAuthFlow()

const mode = shallowRef<AuthMode>(route.query.mode === 'register' ? 'register' : 'login')

const routeError = computed(() => {
  if (typeof route.query.error !== 'string') return null
  return 'Не удалось войти. Попробуйте ещё раз.'
})

const error = computed(() => routeError.value ?? flow.error.value)

const title = computed(() => (mode.value === 'login' ? 'Войти в клуб' : 'Создать аккаунт'))

function changeMode(next: AuthMode): void {
  if (mode.value === next || flow.pending.value) return
  mode.value = next
  flow.reset()
}

function changeMethod(method: AuthMethod): void {
  flow.setMethod(method)
}

function login(payload: { email: string; password: string }): void {
  void flow.login(payload.email, payload.password)
}

function sendEmail(email: string): void {
  void flow.sendEmail(email)
}

function mfa(code: string): void {
  void flow.submitMfa(code)
}

function register(payload: { name: string; email: string; password: string }): void {
  void flow.register(payload)
}

function fallback(): void {
  window.location.assign(`${API_BASE_URL}/auth/login`)
}
</script>

<template>
  <section class="auth-page">
    <div class="auth-shell">
      <aside class="auth-visual">
        <InteractiveGrid />

        <div class="auth-visual-copy">
          <h1 class="auth-visual-title">Каталог книжных клубов</h1>
          <p class="auth-visual-sub">
            Читаешь книгу и не с кем обсудить? Найди клуб по названию книги. Не нашёл свою
            книгу — создай клуб по книге за несколько минут. Бесплатно и без регистрации.
          </p>
        </div>
      </aside>

      <div class="auth-card">
        <div class="auth-card-head">
          <h2 class="auth-title" data-testid="login-title">{{ title }}</h2>
        </div>

        <div class="auth-tabs" role="tablist" aria-label="Вход или регистрация">
          <button
            type="button"
            class="auth-tab"
            :class="{ 'is-active': mode === 'login' }"
            role="tab"
            :aria-selected="mode === 'login' ? 'true' : 'false'"
            data-testid="auth-tab-login"
            @click="changeMode('login')"
          >
            Вход
          </button>
          <button
            type="button"
            class="auth-tab"
            :class="{ 'is-active': mode === 'register' }"
            role="tab"
            :aria-selected="mode === 'register' ? 'true' : 'false'"
            data-testid="auth-tab-register"
            @click="changeMode('register')"
          >
            Регистрация
          </button>
        </div>

        <LoginForm
          v-if="mode === 'login'"
          :pending="flow.pending.value"
          :error="error"
          :method="flow.method.value"
          :step="flow.step.value"
          @login="login"
          @send-email="sendEmail"
          @mfa="mfa"
          @back="flow.backToCredentials"
          @fallback="fallback"
          @update:method="changeMethod"
        />

        <div
          v-else-if="flow.verificationSent.value"
          class="auth-success"
          data-testid="register-email-sent"
        >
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
              Создали аккаунт для <strong>{{ flow.pendingEmail.value }}</strong>. Подтвердите
              email по ссылке из письма — она живёт 30 минут.
            </p>
            <button type="button" class="auth-link-button" @click="changeMode('login')">
              Перейти ко входу
            </button>
          </div>
        </div>

        <RegisterForm
          v-else
          :pending="flow.pending.value"
          :error="error"
          @submit="register"
        />
      </div>
    </div>
  </section>
</template>
