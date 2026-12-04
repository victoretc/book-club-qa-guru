<script setup lang="ts">
import { computed, onMounted, shallowRef } from 'vue'

import { joinClub, leaveClub } from '@/api/clubs'
import ClubReviews from '@/components/club/ClubReviews.vue'
import DescriptionExpand from '@/components/club/DescriptionExpand.vue'
import ShareMenu from '@/components/club/ShareMenu.vue'
import SiteLayout from '@/components/site/SiteLayout.vue'
import BreadcrumbsNav from '@/components/ui/BreadcrumbsNav.vue'
import NotFoundState from '@/components/ui/NotFoundState.vue'
import { useAuthModal } from '@/composables/useAuthModal'
import { useCategories } from '@/composables/useCategories'
import { useClub } from '@/composables/useClub'
import { useDocumentTitle } from '@/composables/useDocumentTitle'
import { useToast } from '@/composables/useToast'
import { SITE_NAME } from '@/constants'
import { useAuthStore } from '@/stores/auth'
import type { Crumb } from '@/types/ui'
import { membersLabel } from '@/utils/plural'

const props = defineProps<{ slug: string }>()

const auth = useAuthStore()
const { open: openAuthModal } = useAuthModal()
const { show } = useToast()
const { club, loading, error, notFound, reload } = useClub(() => props.slug)
const { categories, load: loadCategories } = useCategories()

const membershipPending = shallowRef(false)

onMounted(() => {
  void loadCategories()
})

useDocumentTitle(() => club.value?.book_title ?? 'Клуб')

const primaryCategory = computed(() => club.value?.categories[0] ?? '')

const categoryName = computed(() => {
  const slug = primaryCategory.value
  if (!slug) return ''
  return categories.value.find((category) => category.slug === slug)?.name ?? slug
})

const crumbs = computed<Crumb[]>(() => {
  const trail: Crumb[] = [{ label: 'Клубы', to: { path: '/', hash: '#catalog' } }]
  if (categoryName.value && primaryCategory.value) {
    trail.push({
      label: categoryName.value,
      to: { name: 'category', params: { slug: primaryCategory.value } },
    })
  }
  trail.push({ label: club.value?.book_title ?? 'Клуб' })
  return trail
})

const shareUrl = computed(() =>
  club.value ? new URL(`/clubs/${club.value.slug}`, window.location.origin).href : '',
)
const shareTitle = computed(() =>
  club.value ? `${club.value.book_title} — ${SITE_NAME}` : SITE_NAME,
)

async function updateMembership(
  action: (slug: string) => Promise<unknown>,
  message: string,
): Promise<void> {
  membershipPending.value = true
  try {
    await action(props.slug)
    await reload()
    show(message)
  } catch (reason) {
    show(reason instanceof Error ? reason.message : 'Не удалось обновить участие в клубе', {
      variant: 'error',
    })
  } finally {
    membershipPending.value = false
  }
}

async function onJoin(): Promise<void> {
  if (!auth.loaded) await auth.load()
  if (!auth.isAuthenticated) {
    openAuthModal('login')
    return
  }
  await updateMembership(joinClub, 'Вы присоединились к клубу')
}

async function onLeave(): Promise<void> {
  await updateMembership(leaveClub, 'Вы покинули клуб')
}
</script>

<template>
  <SiteLayout>
    <NotFoundState
      v-if="notFound"
      title="Клуб не найден"
      text="Возможно, клуб удалили или ссылка устарела."
    />

    <div v-else class="detail-page" data-testid="club-detail-page">
      <div class="detail-top">
        <BreadcrumbsNav :trail="crumbs" />
      </div>

      <div class="detail-card-wrap">
        <div class="detail-card">
          <div class="card-back-row">
            <RouterLink
              :to="{ path: '/', hash: '#catalog' }"
              class="detail-back"
              data-testid="back-to-catalog-link"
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
                <path d="m12 19-7-7 7-7" />
                <path d="M19 12H5" />
              </svg>
              <span>Назад</span>
            </RouterLink>

            <ShareMenu v-if="club" :url="shareUrl" :title="shareTitle" />
          </div>

          <template v-if="club">
            <div class="card-head">
              <h1 class="card-title" data-testid="club-title-text">
                {{ club.book_title }}
                <span v-if="club.publication_year" class="title-year">
                  &lt;{{ club.publication_year }}&gt;
                </span>
              </h1>
            </div>

            <p class="card-author" data-testid="club-authors-text">{{ club.book_authors }}</p>

            <div class="card-divider"></div>

            <DescriptionExpand v-if="club.description" :text="club.description" />

            <div class="card-stats" data-testid="club-members-text">
              <span class="stat">
                <span class="stat-num">{{ club.members_count }}</span>
                {{ membersLabel(club.members_count) }}
              </span>
            </div>

            <div class="card-divider"></div>

            <div class="card-actions">
              <button
                v-if="!club.is_member"
                type="button"
                class="base-btn join-btn"
                :disabled="membershipPending"
                :aria-busy="membershipPending ? 'true' : 'false'"
                data-testid="join-club-button"
                @click="onJoin"
              >
                Присоединиться
              </button>

              <button
                v-else
                type="button"
                class="base-btn leave-btn"
                :disabled="membershipPending"
                :aria-busy="membershipPending ? 'true' : 'false'"
                data-testid="leave-club-button"
                @click="onLeave"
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
                Покинуть
              </button>

              <a
                v-if="club.telegram_chat_link"
                class="base-btn base-btn--primary"
                :href="club.telegram_chat_link"
                target="_blank"
                rel="noopener"
                data-testid="telegram-chat-link"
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
                  <line x1="22" y1="2" x2="11" y2="13" />
                  <polygon points="22 2 15 22 11 13 2 9 22 2" />
                </svg>
                Telegram чат
              </a>
            </div>

            <div class="card-divider"></div>

            <ClubReviews :slug="club.slug" :is-member="club.is_member" />
          </template>

          <template v-else-if="error">
            <div class="card-head">
              <h1 class="card-title">Не удалось загрузить клуб</h1>
            </div>
            <p class="card-desc" role="alert" data-testid="club-error-text">{{ error }}</p>
            <button
              type="button"
              class="base-btn base-btn--brand-outline"
              data-testid="club-retry-button"
              @click="reload"
            >
              Повторить
            </button>
          </template>

          <p v-else-if="loading" class="card-desc" data-testid="club-loading-text">
            Загружаем клуб…
          </p>
        </div>
      </div>
    </div>
  </SiteLayout>
</template>
