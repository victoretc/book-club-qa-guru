<script setup lang="ts">
import { computed, reactive, shallowRef, watch } from 'vue'

import { ApiError } from '@/api/client'
import AuthField from '@/components/auth/AuthField.vue'
import AvatarCropModal from '@/components/profile/AvatarCropModal.vue'
import AvatarUploader from '@/components/profile/AvatarUploader.vue'
import SiteLayout from '@/components/site/SiteLayout.vue'
import BreadcrumbsNav from '@/components/ui/BreadcrumbsNav.vue'
import { useAvatarUpload } from '@/composables/useAvatarUpload'
import { useDocumentTitle } from '@/composables/useDocumentTitle'
import { useToast } from '@/composables/useToast'
import { useAuthStore } from '@/stores/auth'
import type { Crumb } from '@/types/ui'
import {
  PROFILE_FIELD_ORDER,
  toProfileUpdate,
  validateProfileForm,
  type ProfileFormErrors,
  type ProfileFormValues,
} from '@/utils/profileForm'

const auth = useAuthStore()
const { show: showToast } = useToast()
const {
  avatarUrl,
  sourceUrl,
  cropOpen,
  busy: avatarBusy,
  saving: avatarSaving,
  pickError: avatarPickError,
  saveError: avatarSaveError,
  selectFile: selectAvatarFile,
  closeCrop: closeAvatarCrop,
  save: saveAvatar,
  remove: removeAvatar,
} = useAvatarUpload()

useDocumentTitle(() => 'Профиль')

const crumbs: Crumb[] = [
  { label: 'Клубы', to: { path: '/', hash: '#catalog' } },
  { label: 'Профиль' },
]

const editing = shallowRef(false)
const submitting = shallowRef(false)
const serverError = shallowRef('')
const errors = shallowRef<ProfileFormErrors>({})
const values = reactive<ProfileFormValues>({ name: '', username: '', email: '' })
const pendingFocus = shallowRef<keyof ProfileFormValues | null>(null)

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

const lastLogin = computed(() => {
  if (!auth.user?.last_login_at) return ''
  const date = new Date(auth.user.last_login_at)
  if (Number.isNaN(date.getTime())) return ''
  return new Intl.DateTimeFormat('ru-RU', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  }).format(date)
})

const hasEmail = computed(() => Boolean(auth.user?.email?.trim()))

// Если имя совпадает с логином, дублировать @логин под заголовком незачем.
const showHandle = computed(() => {
  if (!auth.user) return false
  return auth.user.username.trim().toLowerCase() !== auth.displayName.trim().toLowerCase()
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

function startEditing(focusField: keyof ProfileFormValues = 'name'): void {
  fillForm()
  errors.value = {}
  serverError.value = ''
  pendingFocus.value = focusField
  editing.value = true
}

// Поле фокусируем после enter-перехода: до него форма ещё не в DOM.
function onEditEntered(): void {
  const field = pendingFocus.value
  if (!field) return
  pendingFocus.value = null
  document.getElementById(`profile-${field}`)?.focus()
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
  <SiteLayout>
    <div class="profile-page" data-testid="profile-page">
      <BreadcrumbsNav :trail="crumbs" />

      <section class="profile-hero">
        <div
          v-if="!auth.user"
          class="profile-loading"
          role="status"
          data-testid="profile-loading-state"
        >
          <span class="auth-spinner" aria-hidden="true"></span>
          <span>Загружаем профиль…</span>
        </div>

        <div v-else class="profile-identity">
          <AvatarUploader
            :src="avatarUrl"
            :initials="auth.initials"
            :busy="avatarBusy"
            :error="avatarPickError"
            @select="selectAvatarFile"
            @remove="removeAvatar"
          />
          <div class="profile-identity-copy">
            <h1 class="profile-title" data-testid="profile-display-name-text">
              {{ auth.displayName }}
            </h1>
            <p v-if="showHandle" class="profile-handle">@{{ auth.user.username }}</p>
          </div>
        </div>

        <button
          v-if="auth.user && !editing"
          type="button"
          class="profile-edit"
          data-testid="profile-edit-button"
          @click="startEditing()"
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
            <path d="M12 20h9" />
            <path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z" />
          </svg>
          Изменить профиль
        </button>
      </section>

      <div v-if="auth.user" class="profile-body">
        <section class="profile-card profile-card--main">
          <header class="profile-card-head">
            <span class="profile-card-icon" aria-hidden="true">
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
                <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
                <circle cx="12" cy="7" r="4" />
              </svg>
            </span>
            <div class="profile-card-heading">
              <h2 class="profile-section-title">
                {{ editing ? 'Редактирование профиля' : 'Личные данные' }}
              </h2>
            </div>
          </header>

          <div v-if="serverError" class="auth-alert" role="alert" data-testid="profile-error-text">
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

          <Transition name="profile-swap" mode="out-in" @after-enter="onEditEntered">
            <form
              v-if="editing"
              key="edit"
              class="profile-form"
              novalidate
              data-testid="profile-form"
              @submit.prevent="save"
            >
              <div class="profile-form-grid">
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

                <div class="profile-form-wide">
                  <AuthField
                    id="profile-email"
                    v-model="values.email"
                    label="Email"
                    type="email"
                    autocomplete="email"
                    inputmode="email"
                    placeholder="you@example.com"
                    required
                    :hint="values.email.trim() ? '' : 'Добавьте почту, чтобы входить по ссылке.'"
                    :error="errors.email"
                    testid="profile-email-input"
                    @update:model-value="clearError('email')"
                  />
                </div>
              </div>

              <div class="profile-form-actions">
                <button
                  type="submit"
                  class="profile-save"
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

            <dl v-else key="view" class="profile-facts">
              <div class="profile-fact">
                <dt>Имя</dt>
                <dd v-if="auth.user.name" data-testid="profile-name-value">
                  {{ auth.user.name }}
                </dd>
                <dd v-else class="profile-fact-empty">
                  <span data-testid="profile-name-value" class="profile-value-missing">
                    Имя не указано
                  </span>
                  <button
                    type="button"
                    class="profile-inline-action"
                    data-testid="profile-add-name-button"
                    @click="startEditing('name')"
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
                      <path d="M12 5v14" />
                      <path d="M5 12h14" />
                    </svg>
                    Добавить
                  </button>
                </dd>
              </div>
              <div class="profile-fact">
                <dt>Логин</dt>
                <dd data-testid="profile-username-value">{{ auth.user.username }}</dd>
              </div>
              <div class="profile-fact profile-fact--wide">
                <dt>Email</dt>
                <dd v-if="hasEmail" data-testid="profile-email-value">
                  {{ auth.user.email }}
                </dd>
                <dd v-else class="profile-fact-empty">
                  <span data-testid="profile-email-value" class="profile-value-missing">
                    Email не указан
                  </span>
                  <button
                    type="button"
                    class="profile-inline-action"
                    data-testid="profile-add-email-button"
                    @click="startEditing('email')"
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
                      <path d="M12 5v14" />
                      <path d="M5 12h14" />
                    </svg>
                    Добавить
                  </button>
                </dd>
              </div>
            </dl>
          </Transition>
        </section>

        <aside class="profile-side">
          <section class="profile-card profile-account">
            <header class="profile-card-head">
              <span class="profile-card-icon" aria-hidden="true">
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
                  <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z" />
                  <path d="m9 12 2 2 4-4" />
                </svg>
              </span>
              <div class="profile-card-heading">
                <h2 class="profile-section-title">Аккаунт</h2>
              </div>
              <button
                type="button"
                class="profile-logout"
                data-testid="profile-logout-button"
                aria-label="Выйти из аккаунта"
                @click="logout"
              >
                <svg
                  width="15"
                  height="15"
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
                Выйти
              </button>
            </header>

            <dl class="profile-meta">
              <div class="profile-meta-row">
                <dt>На платформе с</dt>
                <dd data-testid="profile-created-value">{{ memberSince || '—' }}</dd>
              </div>
              <div v-if="lastLogin" class="profile-meta-row">
                <dt>Последний вход</dt>
                <dd>{{ lastLogin }}</dd>
              </div>
            </dl>
          </section>
        </aside>
      </div>
    </div>

    <AvatarCropModal
      :open="cropOpen"
      :src="sourceUrl"
      :saving="avatarSaving"
      :error="avatarSaveError"
      @close="closeAvatarCrop"
      @save="saveAvatar"
    />
  </SiteLayout>
</template>
