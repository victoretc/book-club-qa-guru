<script setup lang="ts">
import { computed, nextTick, onUnmounted, shallowRef, useTemplateRef, watch } from 'vue'

import { API_BASE_URL } from '@/api/client'
import LoginForm from '@/components/auth/LoginForm.vue'
import RegisterForm from '@/components/auth/RegisterForm.vue'
import { useAuthFlow, type AuthMethod } from '@/composables/useAuthFlow'
import { useAuthModal, type AuthModalMode } from '@/composables/useAuthModal'
import { useAuthStore } from '@/stores/auth'

const { isOpen, initialMode, close } = useAuthModal()
const flow = useAuthFlow()
const auth = useAuthStore()

const mode = shallowRef<AuthModalMode>('login')
const panel = useTemplateRef<HTMLElement>('panel')
const lastFocused = shallowRef<HTMLElement | null>(null)

const FOCUSABLE =
  'a[href], button:not([disabled]), input:not([disabled]), textarea:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])'

const title = computed(() => (mode.value === 'login' ? 'Войти в клуб' : 'Создать аккаунт'))

function requestClose(): void {
  close()
  flow.reset()
  // Не оставляем отложенное действие после отмены входа.
  auth.consumeReturnTo()
}

function restoreFocus(): void {
  lastFocused.value?.focus?.()
  lastFocused.value = null
}

function onKeydown(event: KeyboardEvent): void {
  if (!isOpen.value) return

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

function changeMode(next: AuthModalMode): void {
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

watch(
  isOpen,
  async (open) => {
    document.body.classList.toggle('modal-open', open)
    if (open) {
      mode.value = initialMode.value
      flow.reset()
      lastFocused.value = document.activeElement as HTMLElement | null
      document.addEventListener('keydown', onKeydown)
      await nextTick()
      panel.value?.querySelector<HTMLElement>('input')?.focus()
      return
    }

    document.removeEventListener('keydown', onKeydown)
    restoreFocus()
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
        v-if="isOpen"
        class="modal auth-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="auth-modal-title"
        data-testid="auth-modal"
      >
        <div class="modal-backdrop" @click="requestClose"></div>
        <div ref="panel" class="modal-panel auth-modal-panel">
          <div class="modal-head">
            <h2 id="auth-modal-title" class="modal-title" data-testid="auth-modal-title">
              {{ title }}
            </h2>
            <button
              type="button"
              class="modal-close"
              aria-label="Закрыть"
              data-testid="auth-modal-close-button"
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

          <div class="auth-tabs" role="tablist" aria-label="Вход или регистрация">
            <button
              type="button"
              class="auth-tab"
              :class="{ 'is-active': mode === 'login' }"
              role="tab"
              :aria-selected="mode === 'login' ? 'true' : 'false'"
              data-testid="auth-modal-tab-login"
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
              data-testid="auth-modal-tab-register"
              @click="changeMode('register')"
            >
              Регистрация
            </button>
          </div>

          <LoginForm
            v-if="mode === 'login'"
            :pending="flow.pending.value"
            :error="flow.error.value"
            :method="flow.method.value"
            :step="flow.step.value"
            @login="login"
            @send-email="sendEmail"
            @mfa="mfa"
            @back="flow.backToCredentials"
            @fallback="fallback"
            @update:method="changeMethod"
          />

          <RegisterForm
            v-else
            :pending="flow.pending.value"
            :error="flow.error.value"
            @submit="register"
          />
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.auth-modal-panel {
  max-width: 460px;
  max-height: 88svh;
  overflow-y: auto;
  overscroll-behavior: contain;
  scrollbar-gutter: stable;
}

@media (max-width: 600px) {
  .auth-modal-panel {
    max-height: 92svh;
  }
}

@media (max-height: 640px) {
  .auth-modal {
    padding-top: 12px;
  }
}
</style>
