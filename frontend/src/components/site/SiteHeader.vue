<script setup lang="ts">
import { computed, onMounted, onUnmounted, shallowRef, useTemplateRef } from 'vue'
import { useRoute } from 'vue-router'

import { useAuthModal } from '@/composables/useAuthModal'
import { useClubFormModal } from '@/composables/useClubFormModal'
import { SITE_NAME } from '@/constants'
import UserAvatar from '@/components/profile/UserAvatar.vue'
import { useAuthStore } from '@/stores/auth'

const props = withDefaults(defineProps<{ suffix?: string }>(), { suffix: '' })

const route = useRoute()
const { open } = useClubFormModal()
const { open: openAuthModal } = useAuthModal()
const auth = useAuthStore()
const menuOpen = shallowRef(false)
const menu = useTemplateRef<HTMLElement>('menu')
const button = useTemplateRef<HTMLButtonElement>('button')

const panelId = computed(() => `header-menu-panel${props.suffix}`)
const testPrefix = computed(() => (props.suffix ? 'header-second' : 'header'))

const catalogActive = computed(() =>
  ['home', 'category', 'categories', 'club'].includes(String(route.name)),
)

function toggle(): void {
  menuOpen.value = !menuOpen.value
}

function close(): void {
  menuOpen.value = false
}

function openForm(): void {
  close()
  open()
}

function openLogin(): void {
  close()
  openAuthModal('login')
}

async function logout(): Promise<void> {
  close()
  await auth.logout()
}

function onDocumentClick(event: MouseEvent): void {
  if (!menuOpen.value) return
  if (menu.value?.contains(event.target as Node)) return
  close()
}

function onKeydown(event: KeyboardEvent): void {
  if (event.key !== 'Escape' || !menuOpen.value) return
  close()
  button.value?.focus()
}

onMounted(() => {
  document.addEventListener('click', onDocumentClick)
  document.addEventListener('keydown', onKeydown)
})

onUnmounted(() => {
  document.removeEventListener('click', onDocumentClick)
  document.removeEventListener('keydown', onKeydown)
})
</script>

<template>
  <header class="header">
    <div class="header-inner">
      <RouterLink
        :to="{ path: '/' }"
        class="header-brand"
        :data-testid="`${testPrefix}-brand-link`"
        >{{ SITE_NAME }}</RouterLink
      >

      <nav class="header-nav">
        <RouterLink
          :to="{ path: '/', hash: '#catalog' }"
          class="header-nav-link"
          :class="{ active: catalogActive }"
          :data-testid="`${testPrefix}-catalog-nav-link`"
        >
          <svg
            class="header-icon"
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
            <path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20" />
          </svg>
          Клубы
        </RouterLink>
        <button
          type="button"
          class="header-nav-link"
          :data-testid="`${testPrefix}-add-book-button`"
          @click="openForm"
        >
          <svg
            class="header-icon"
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
            <path d="M5 12h14" />
            <path d="M12 5v14" />
          </svg>
          Добавить книгу
        </button>
        <button
          v-if="auth.loaded && !auth.isAuthenticated"
          type="button"
          class="header-nav-link"
          :data-testid="`${testPrefix}-login-link`"
          @click="openLogin"
        >
          <svg
            class="header-icon"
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
            <path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2" />
            <circle cx="12" cy="7" r="4" />
          </svg>
          Войти
        </button>
      </nav>

      <div v-if="auth.loaded && auth.isAuthenticated" class="header-account">
        <RouterLink
          :to="{ name: 'profile' }"
          class="header-user"
          :title="auth.displayName"
          :data-testid="`${testPrefix}-profile-link`"
        >
          <UserAvatar
            :src="auth.user?.avatar_url"
            :initials="auth.initials"
            size="sm"
            class="header-avatar"
          />
          <span class="header-user-name" :data-testid="`${testPrefix}-user-name-text`">
            {{ auth.displayName }}
          </span>
        </RouterLink>
        <button
          type="button"
          class="header-logout"
          aria-label="Выйти"
          :data-testid="`${testPrefix}-logout-button`"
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
        </button>
      </div>

      <div ref="menu" class="header-menu">
        <button
          ref="button"
          type="button"
          class="header-burger"
          :aria-expanded="menuOpen ? 'true' : 'false'"
          :aria-controls="panelId"
          aria-label="Меню"
          :data-testid="`${testPrefix}-menu-button`"
          @click.stop="toggle"
        >
          <span></span>
          <span></span>
        </button>
        <nav
          :id="panelId"
          class="header-panel"
          :class="{ 'is-open': menuOpen }"
          :data-testid="`${testPrefix}-menu-panel`"
        >
          <RouterLink
            :to="{ path: '/', hash: '#catalog' }"
            :class="{ active: catalogActive }"
            :data-testid="`${testPrefix}-menu-catalog-link`"
            @click="close"
          >
            Клубы
          </RouterLink>
          <button
            type="button"
            :data-testid="`${testPrefix}-menu-add-book-button`"
            @click="openForm"
          >
            Добавить книгу
          </button>

          <template v-if="auth.loaded">
            <span class="header-panel-sep" aria-hidden="true"></span>
            <template v-if="auth.isAuthenticated">
              <span class="header-panel-user" :data-testid="`${testPrefix}-menu-user-text`">
                Вы вошли как {{ auth.displayName }}
              </span>
              <RouterLink
                :to="{ name: 'profile' }"
                :data-testid="`${testPrefix}-menu-profile-link`"
                @click="close"
              >
                Профиль
              </RouterLink>
              <button
                type="button"
                :data-testid="`${testPrefix}-menu-logout-button`"
                @click="logout"
              >
                Выйти
              </button>
            </template>
            <button
              v-else
              type="button"
              :data-testid="`${testPrefix}-menu-login-link`"
              @click="openLogin"
            >
              Войти
            </button>
          </template>
        </nav>
      </div>
    </div>
  </header>
</template>
