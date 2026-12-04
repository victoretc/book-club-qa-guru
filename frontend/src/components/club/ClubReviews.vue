<script setup lang="ts">
import { computed, shallowRef } from 'vue'

import ReviewCard from '@/components/club/ReviewCard.vue'
import ReviewFormModal from '@/components/club/ReviewFormModal.vue'
import StarRating from '@/components/club/StarRating.vue'
import { useAuthModal } from '@/composables/useAuthModal'
import { useClubReviews } from '@/composables/useClubReviews'
import { useToast } from '@/composables/useToast'
import { useAuthStore } from '@/stores/auth'
import type { ReviewPayload } from '@/types/api'
import { reviewsLabel } from '@/utils/plural'
import { ratingLabel, reviewErrorMessage } from '@/utils/review'

const props = defineProps<{
  slug: string
  isMember: boolean
}>()

const auth = useAuthStore()
const { open: openAuthModal } = useAuthModal()
const { show } = useToast()
const { reviews, loading, saving, error, myReview, averageRating, reload, save, remove } =
  useClubReviews(() => props.slug)

const formOpen = shallowRef(false)
const formError = shallowRef('')

const countLabel = computed(() => `${reviews.value.length} ${reviewsLabel(reviews.value.length)}`)

const addLabel = computed(() => (myReview.value ? 'Редактировать отзыв' : 'Оставить отзыв'))

async function onAdd(): Promise<void> {
  if (!auth.loaded) await auth.load()
  if (!auth.isAuthenticated) {
    openAuthModal('login')
    return
  }
  if (!myReview.value && !props.isMember) {
    show('Оставлять отзывы могут только участники клуба', { variant: 'error' })
    return
  }
  formError.value = ''
  formOpen.value = true
}

function onEdit(): void {
  formError.value = ''
  formOpen.value = true
}

async function onSubmit(payload: ReviewPayload): Promise<void> {
  const editing = Boolean(myReview.value)
  formError.value = ''
  try {
    await save(payload, myReview.value?.id)
    formOpen.value = false
    show(editing ? 'Отзыв обновлён' : 'Спасибо за отзыв!')
  } catch (reason) {
    formError.value = reviewErrorMessage(reason)
  }
}

async function onDelete(): Promise<void> {
  const review = myReview.value
  if (!review) return
  try {
    await remove(review.id)
    show('Отзыв удалён')
  } catch (reason) {
    show(reviewErrorMessage(reason), { variant: 'error' })
  }
}
</script>

<template>
  <section class="reviews" aria-labelledby="club-reviews-title" data-testid="club-reviews-section">
    <div class="reviews-head">
      <div class="reviews-heading">
        <h2 id="club-reviews-title" class="reviews-title" data-testid="reviews-title-text">
          Отзывы участников
        </h2>
        <p v-if="reviews.length" class="reviews-score" data-testid="reviews-summary">
          <span class="reviews-score-value">{{ ratingLabel(averageRating) }}</span>
          <span class="visually-hidden">из 5</span>
          <StarRating class="reviews-score-stars" :rating="averageRating" :size="14" />
          <span class="reviews-score-count">{{ countLabel }}</span>
        </p>
      </div>

      <button
        type="button"
        class="header-nav-link reviews-add"
        data-testid="add-review-button"
        @click="onAdd"
      >
        <svg
          v-if="!myReview"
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
        <svg
          v-else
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
          <path d="M12 20h9" />
          <path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4Z" />
        </svg>
        {{ addLabel }}
      </button>
    </div>

    <div v-if="loading" class="reviews-loading" role="status" data-testid="reviews-loading-state">
      <span class="visually-hidden">Загружаем отзывы…</span>
      <div v-for="index in 2" :key="index" class="review-skeleton" aria-hidden="true">
        <div class="skeleton-head">
          <span class="skeleton-avatar"></span>
          <span class="skeleton-name"></span>
          <span class="skeleton-stars"></span>
        </div>
        <span class="skeleton-line"></span>
        <span class="skeleton-line skeleton-line--short"></span>
      </div>
    </div>

    <div v-else-if="error" class="reviews-state" role="alert" data-testid="reviews-error-state">
      <span class="reviews-state-icon reviews-state-icon--error" aria-hidden="true">
        <svg
          width="20"
          height="20"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
          stroke-linejoin="round"
        >
          <circle cx="12" cy="12" r="10" />
          <line x1="12" y1="8" x2="12" y2="12" />
          <line x1="12" y1="16" x2="12.01" y2="16" />
        </svg>
      </span>
      <p class="reviews-state-title">Не удалось загрузить отзывы</p>
      <p class="reviews-state-text">{{ error }}</p>
      <button
        type="button"
        class="reviews-state-action"
        data-testid="reviews-retry-button"
        @click="reload"
      >
        Повторить
      </button>
    </div>

    <div v-else-if="!reviews.length" class="reviews-state" data-testid="reviews-empty-state">
      <span class="reviews-state-icon" aria-hidden="true">
        <svg
          width="20"
          height="20"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
          stroke-linejoin="round"
        >
          <path
            d="m12 2 3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2Z"
          />
        </svg>
      </span>
      <p class="reviews-state-title">Пока нет отзывов</p>
      <p class="reviews-state-text">Станьте первым, кто поделится впечатлениями о книге.</p>
    </div>

    <div v-else class="reviews-list" data-testid="reviews-list">
      <ReviewCard
        v-for="(review, index) in reviews"
        :key="review.id"
        :review="review"
        :index="index"
        :can-manage="review.user_id === auth.user?.id"
        @edit="onEdit"
        @delete="onDelete"
      />
    </div>

    <ReviewFormModal
      v-model:open="formOpen"
      :review="myReview"
      :submitting="saving"
      :error="formError"
      @submit="onSubmit"
    />
  </section>
</template>

<style scoped>
.visually-hidden {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
  border: 0;
}
</style>
