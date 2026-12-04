<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, shallowRef, useTemplateRef, watch } from 'vue'

import StarRating from '@/components/club/StarRating.vue'
import UserAvatar from '@/components/profile/UserAvatar.vue'
import type { Review } from '@/types/api'
import { formatReviewDate, reviewerInitial } from '@/utils/review'

const props = withDefaults(
  defineProps<{
    review: Review
    canManage?: boolean
    index?: number
  }>(),
  { index: 0 },
)

const emit = defineEmits<{ edit: []; delete: [] }>()

const confirmingDelete = shallowRef(false)
const expanded = shallowRef(false)
const canExpand = shallowRef(false)
const textEl = useTemplateRef<HTMLElement>('reviewText')

let resizeObserver: ResizeObserver | null = null

const initial = computed(() => reviewerInitial(props.review.reviewer_name))
const date = computed(() => formatReviewDate(props.review.created_at))
const edited = computed(() => Boolean(props.review.updated_at))
const textId = computed(() => `review-text-${props.review.id}`)

// Свёрнутый отзыв обрезан по высоте, поэтому scrollHeight больше clientHeight.
// Меряем только в свёрнутом виде: раскрытый текст всегда влезает целиком.
function measureOverflow(): void {
  const el = textEl.value
  if (!el || expanded.value) return
  canExpand.value = el.scrollHeight > el.clientHeight + 1
}

function toggleExpanded(): void {
  expanded.value = !expanded.value
  if (!expanded.value) void nextTick(measureOverflow)
}

function startDelete(): void {
  confirmingDelete.value = true
}

function cancelDelete(): void {
  confirmingDelete.value = false
}

function confirmDelete(): void {
  confirmingDelete.value = false
  emit('delete')
}

watch(
  () => props.review.text,
  async () => {
    expanded.value = false
    await nextTick()
    measureOverflow()
  },
)

onMounted(() => {
  measureOverflow()
  if (textEl.value && typeof ResizeObserver !== 'undefined') {
    resizeObserver = new ResizeObserver(measureOverflow)
    resizeObserver.observe(textEl.value)
  }
})

onUnmounted(() => resizeObserver?.disconnect())
</script>

<template>
  <article class="review-card" :data-testid="`review-card-on-row-${index}-article`">
    <header class="review-head">
      <div class="reviewer">
        <UserAvatar :src="review.reviewer_avatar_url" :initials="initial" size="md" />
        <span class="reviewer-copy">
          <span class="reviewer-name" :data-testid="`review-author-on-row-${index}-text`">
            {{ review.reviewer_name }}
          </span>
          <span class="review-date" :data-testid="`review-date-on-row-${index}-text`">
            {{ date }}<template v-if="edited"> · изменён</template>
          </span>
        </span>
      </div>

      <div class="review-meta">
        <StarRating
          :rating="review.rating"
          :label="`Оценка ${review.rating} из 5`"
          :data-testid="`review-rating-on-row-${index}-stars`"
        />
        <span class="pages-badge" :data-testid="`review-pages-on-row-${index}-text`">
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
            <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z" />
            <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z" />
          </svg>
          {{ review.read_pages.toLocaleString('ru-RU') }} стр.
        </span>
      </div>
    </header>

    <p
      :id="textId"
      ref="reviewText"
      class="review-text"
      :class="{ 'review-text--clamped': !expanded }"
      :data-testid="`review-body-on-row-${index}-text`"
    >
      {{ review.text }}
    </p>

    <button
      v-if="canExpand || expanded"
      type="button"
      class="review-more"
      :aria-expanded="expanded ? 'true' : 'false'"
      :aria-controls="textId"
      :data-testid="`review-more-on-row-${index}-button`"
      @click="toggleExpanded"
    >
      {{ expanded ? 'Свернуть' : 'Читать ещё' }}
      <svg
        class="review-more-ico"
        :class="{ 'is-open': expanded }"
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
        <path d="m6 9 6 6 6-6" />
      </svg>
    </button>

    <footer v-if="canManage" class="review-foot">
      <div class="review-actions">
        <template v-if="confirmingDelete">
          <span class="review-confirm">Удалить отзыв?</span>
          <button
            type="button"
            class="review-action review-action--danger"
            :data-testid="`confirm-delete-review-on-row-${index}-button`"
            @click="confirmDelete"
          >
            Да
          </button>
          <button
            type="button"
            class="review-action review-action--quiet"
            :data-testid="`cancel-delete-review-on-row-${index}-button`"
            @click="cancelDelete"
          >
            Отмена
          </button>
        </template>
        <template v-else>
          <button
            type="button"
            class="review-action"
            :data-testid="`edit-review-on-row-${index}-button`"
            @click="emit('edit')"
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
              <path d="M12 20h9" />
              <path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4Z" />
            </svg>
            Редактировать
          </button>
          <button
            type="button"
            class="review-action review-action--danger"
            :data-testid="`delete-review-on-row-${index}-button`"
            @click="startDelete"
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
              <path d="M3 6h18" />
              <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6" />
              <path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" />
              <line x1="10" y1="11" x2="10" y2="17" />
              <line x1="14" y1="11" x2="14" y2="17" />
            </svg>
            Удалить
          </button>
        </template>
      </div>
    </footer>
  </article>
</template>

<style scoped>
.review-text--clamped {
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 4;
  line-clamp: 4;
  overflow: hidden;
}

.review-more {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  margin-top: 8px;
  padding: 2px 4px;
  margin-left: -4px;
  border: none;
  border-radius: 6px;
  background: transparent;
  font-family: var(--font-body);
  font-size: 13px;
  font-weight: 600;
  line-height: 1.4;
  color: var(--color-brand);
  cursor: pointer;
  transition-property: background-color, color;
  transition-duration: 150ms;
  transition-timing-function: ease;
}

.review-more-ico {
  flex-shrink: 0;
  transition-property: transform;
  transition-duration: 150ms;
  transition-timing-function: ease;
}

.review-more-ico.is-open {
  transform: rotate(180deg);
}

.review-more:focus-visible {
  outline: 2px solid var(--color-brand);
  outline-offset: 2px;
}

.review-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-left: auto;
}

.review-confirm {
  margin-right: 4px;
  font-family: var(--font-body);
  font-size: 13px;
  line-height: 1.4;
  color: var(--color-text-secondary);
}

/* Как пункты шапки (.header-nav-link): прозрачный фон, пилюля,
   серый текст и приглушённая иконка, подсветка — только на hover. */
.review-action {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  border: none;
  border-radius: var(--radius-pill);
  background: transparent;
  font-family: var(--font-body);
  font-size: 14px;
  font-weight: 500;
  line-height: inherit;
  color: var(--color-text-secondary);
  cursor: pointer;
  transition:
    color 0.2s ease,
    background 0.2s ease,
    transform 150ms ease;
}

.review-action svg {
  flex-shrink: 0;
  opacity: 0.5;
}

.review-action--danger {
  color: #b23a3a;
}

.review-action--quiet {
  color: var(--color-text-secondary);
}

.review-action:not(:disabled):active {
  transform: scale(0.96);
}

@media (hover: hover) and (pointer: fine) {
  .review-more:hover {
    background: var(--color-brand-soft);
  }

  .review-action:hover {
    color: var(--color-text);
    background: var(--color-stroke-subtle);
  }

  .review-action:hover svg {
    opacity: 0.8;
  }

  .review-action--danger:hover {
    color: #b23a3a;
  }
}

.review-action:focus-visible {
  outline: 2px solid var(--color-brand);
  outline-offset: 2px;
}

@media (prefers-reduced-motion: reduce) {
  .review-more,
  .review-more-ico,
  .review-action {
    transition: none;
  }

  .review-action:not(:disabled):active {
    transform: none;
  }
}
</style>
