<script setup lang="ts">
import { computed, nextTick, reactive, shallowRef, watch } from 'vue'

import { ApiError } from '@/api/client'
import AuthField from '@/components/auth/AuthField.vue'
import InteractiveGrid from '@/components/landing/InteractiveGrid.vue'
import SiteLayout from '@/components/site/SiteLayout.vue'
import { useDocumentTitle } from '@/composables/useDocumentTitle'
import { useToast } from '@/composables/useToast'
import { useAuthStore } from '@/stores/auth'
import {
  PROFILE_FIELD_ORDER,
  toProfileUpdate,
  validateProfileForm,
  type ProfileFormErrors,
  type ProfileFormValues,
} from '@/utils/profileForm'

const auth = useAuthStore()
const { show: showToast } = useToast()

useDocumentTitle(() => 'Профиль')

const editing = shallowRef(false)
const submitting = shallowRef(false)
const serverError = shallowRef('')
const errors = shallowRef<ProfileFormErrors>({})
const values = reactive<ProfileFormValues>({ name: '', username: '', email: '' })

const memberSince = computed(() => {
  if (!auth.user) return ''
  const date = new Date(auth.user.created_at)
  if (Number.isNaN(date.getTime())) return ''
  return new Intl.DateTimeFormat('ru-RU', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  }).format(date)
})

const dirty = computed(() => {
  if (!auth.user) return false
  return (
    values.name.trim() !== auth.user.name ||
    values.username.trim() !== auth.user.username ||
    values.email.trim() !== auth.user.email
  )
})

function fillForm(): void {
  if (!auth.user) return
  values.name = auth.user.name
  values.username = auth.user.username
  values.email = auth.user.email
}

watch(() => auth.user, fillForm, { immediate: true })

function clearError(field: keyof ProfileFormValues): void {
  if (!errors.value[field]) return
  const next = { ...errors.value }
  delete next[field]
  errors.value = next
}

async function startEditing(): Promise<void> {
  fillForm()
  errors.value = {}
  serverError.value = ''
  editing.value = true
  await nextTick()
  document.getElementById('profile-name')?.focus()
}

function cancelEditing(): void {
  fillForm()
  errors.value = {}
  serverError.value = ''
  editing.value = false
}

async function save(): Promise<void> {
  if (!auth.user || submitting.value) return

  serverError.value = ''
  const result = validateProfileForm(values)
  errors.value = result

  const firstInvalid = PROFILE_FIELD_ORDER.find((field) => result[field])
  if (firstInvalid) {
    document.getElementById(`profile-${firstInvalid}`)?.focus()
    return
  }

  submitting.value = true
  try {
    await auth.updateProfile(toProfileUpdate(values))
    editing.value = false
    showToast('Профиль обновлён')
  } catch (reason) {
    serverError.value =
      reason instanceof ApiError
        ? reason.message
        : 'Не удалось сохранить профиль. Попробуйте ещё раз'
  } finally {
    submitting.value = false
  }
}

async function logout(): Promise<void> {
  await auth.logout()
}
</script>

<template>
  <SiteLayout auth>
    <section class="auth-page profile-page" data-testid="profile-page">
      <div class="auth-shell profile-shell">
        <aside class="auth-visual">
          <InteractiveGrid />

          <div class="profile-visual">
            <span class="profile-avatar" aria-hidden="true">{{ auth.initials }}</span>
            <div class="auth-visual-copy">
              <p class="profile-visual-kicker">Профиль читателя</p>
              <h1 class="auth-visual-title" data-testid="profile-visual-name">
                {{ auth.displayName || 'Гость' }}
              </h1>
              <p class="auth-visual-sub">
                Имя, логин и почта — всё, что видят другие читатели рядом с вашими клубами.
              </p>
            </div>
          </div>
        </aside>

        <div class="auth-card profile-card">
          <div v-if="!auth.user" class="profile-loading" role="status">
            <span class="auth-spinner" aria-hidden="true"></span>
            <span>Загружаем профиль…</span>
          </div>

          <template v-else>
            <div class="auth-card-head">
              <h2 class="auth-title">
                {{ editing ? 'Редактировать профиль' : 'Профиль' }}
              </h2>
              <p class="profile-lead">
                {{
                  editing
                    ? 'Изменения сохранятся в аккаунте и будут видны после следующего входа.'
                    : 'Данные аккаунта можно изменить в любой момент.'
                }}
              </p>
            </div>

            <template v-if="editing">
              <div v-if="serverError" class="auth-alert" role="alert" data-testid="profile-error">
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
                <span>{{ serverError }}</span>
              </div>

              <form
                class="profile-form"
                novalidate
                data-testid="profile-form"
                @submit.prevent="save"
              >
                <AuthField
                  id="profile-name"
                  v-model="values.name"
                  label="Имя"
                  autocomplete="name"
                  placeholder="Как к вам обращаться"
                  hint="Можно оставить пустым — тогда покажем логин."
                  :error="errors.name"
                  testid="profile-name-input"
                  @update:model-value="clearError('name')"
                />

                <AuthField
                  id="profile-username"
                  v-model="values.username"
                  label="Логин"
                  autocomplete="username"
                  placeholder="tester"
                  required
                  :error="errors.username"
                  testid="profile-username-input"
                  @update:model-value="clearError('username')"
                />

                <AuthField
                  id="profile-email"
                  v-model="values.email"
                  label="Email"
                  type="email"
                  autocomplete="email"
                  inputmode="email"
                  placeholder="you@example.com"
                  required
                  :error="errors.email"
                  testid="profile-email-input"
                  @update:model-value="clearError('email')"
                />

                <div class="profile-form-actions">
                  <button
                    type="submit"
                    class="auth-submit profile-save"
                    data-testid="profile-save-button"
                    :disabled="submitting || !dirty"
                    :aria-busy="submitting ? 'true' : 'false'"
                  >
                    <span v-if="submitting" class="auth-spinner" aria-hidden="true"></span>
                    {{ submitting ? 'Сохраняем…' : 'Сохранить' }}
                  </button>
                  <button
                    type="button"
                    class="profile-cancel"
                    data-testid="profile-cancel-button"
                    :disabled="submitting"
                    @click="cancelEditing"
                  >
                    Отмена
                  </button>
                </div>
              </form>
            </template>

            <template v-else>
              <dl class="profile-facts">
                <div class="profile-fact">
                  <dt>Имя</dt>
                  <dd data-testid="profile-name-value">{{ auth.user.name || '—' }}</dd>
                </div>
                <div class="profile-fact">
                  <dt>Логин</dt>
                  <dd data-testid="profile-username-value">{{ auth.user.username }}</dd>
                </div>
                <div class="profile-fact">
                  <dt>Email</dt>
                  <dd data-testid="profile-email-value">{{ auth.user.email }}</dd>
                </div>
                <div v-if="memberSince" class="profile-fact">
                  <dt>В клубе с</dt>
                  <dd data-testid="profile-created-value">{{ memberSince }}</dd>
                </div>
              </dl>

              <div class="profile-actions">
                <button
                  type="button"
                  class="auth-submit"
                  data-testid="profile-edit-button"
                  @click="startEditing"
                >
                  Редактировать профиль
                </button>
                <button
                  type="button"
                  class="profile-logout"
                  data-testid="profile-logout-button"
                  @click="logout"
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
                    <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
                    <path d="m16 17 5-5-5-5" />
                    <path d="M21 12H9" />
                  </svg>
                  Выйти из аккаунта
                </button>
              </div>
            </template>
          </template>
        </div>
      </div>
    </section>
  </SiteLayout>
</template>
