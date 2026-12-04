<script setup lang="ts">
import { computed, reactive, shallowRef, watch } from 'vue'

import FormField from '@/components/form/FormField.vue'
import StarIcon from '@/components/club/StarIcon.vue'
import type { Review, ReviewPayload } from '@/types/api'
import {
  createReviewForm,
  REVIEW_FIELD_ORDER,
  REVIEW_LIMITS,
  toReviewPayload,
  validateReviewForm,
  type ReviewFormErrors,
  type ReviewFormField,
} from '@/utils/reviewForm'

const props = defineProps<{
  review?: Review | null
  submitting?: boolean
  error?: string
}>()

const emit = defineEmits<{ submit: [payload: ReviewPayload]; cancel: [] }>()

const values = reactive(createReviewForm(props.review))
const errors = shallowRef<ReviewFormErrors>({})

const textLength = computed(() => values.text.length)
const textLimit = REVIEW_LIMITS.text.toLocaleString('ru-RU')

watch(
  () => props.review,
  (review) => Object.assign(values, createReviewForm(review)),
)

function setRating(rating: number): void {
  values.rating = rating
  clearError('rating')
}

function clearError(field: ReviewFormField): void {
  if (!errors.value[field]) return
  const next: ReviewFormErrors = { ...errors.value }
  delete next[field]
  errors.value = next
}

function validateField(field: ReviewFormField): void {
  const result = validateReviewForm(values)
  const next: ReviewFormErrors = { ...errors.value }
  if (result[field]) next[field] = result[field]
  else delete next[field]
  errors.value = next
}

function onSubmit(): void {
  const result = validateReviewForm(values)
  errors.value = result

  const firstInvalid = REVIEW_FIELD_ORDER.find((field) => result[field])
  if (firstInvalid === 'text') document.getElementById('review-text')?.focus()
  if (firstInvalid === 'read_pages') document.getElementById('review-pages')?.focus()
  if (firstInvalid) return

  emit('submit', toReviewPayload(values))
}
</script>

<template>
  <form class="review-form" novalidate data-testid="review-form" @submit.prevent="onSubmit">
    <div v-if="error" class="review-form-banner" role="alert" data-testid="review-form-error-text">
      {{ error }}
    </div>

    <div class="rating-field">
      <span class="rating-label">Оценка</span>
      <div class="rating-row">
        <div class="rating-stars" role="group" aria-label="Оценка книги">
          <button
            v-for="star in 5"
            :key="star"
            type="button"
            class="rating-star"
            :class="{ 'is-active': star <= values.rating }"
            :aria-label="`${star} из 5`"
            :aria-pressed="values.rating === star ? 'true' : 'false'"
            :data-testid="`rating-star-on-row-${star - 1}-button`"
            @click="setRating(star)"
          >
            <StarIcon :size="22" :filled="star <= values.rating" />
          </button>
        </div>
        <span class="rating-value">{{ values.rating }} из 5</span>
      </div>
      <p v-if="errors.rating" class="rating-error" role="alert">{{ errors.rating }}</p>
    </div>

    <FormField
      id="review-pages"
      label="Прочитано страниц"
      testid="review-pages"
      required
      :error="errors.read_pages"
    >
      <input
        id="review-pages"
        v-model="values.read_pages"
        class="form-input"
        type="text"
        name="read_pages"
        data-testid="review-pages-input"
        inputmode="numeric"
        autocomplete="off"
        maxlength="6"
        placeholder="Например, 320"
        required
        :aria-invalid="errors.read_pages ? 'true' : 'false'"
        :aria-describedby="errors.read_pages ? 'review-pages-error' : undefined"
        @input="clearError('read_pages')"
        @blur="validateField('read_pages')"
      />
    </FormField>

    <FormField
      id="review-text"
      label="Впечатления"
      testid="review-text"
      required
      :error="errors.text"
      :counter="`${textLength.toLocaleString('ru-RU')} / ${textLimit}`"
    >
      <textarea
        id="review-text"
        v-model="values.text"
        class="form-textarea"
        name="text"
        data-testid="review-text-textarea"
        rows="5"
        :maxlength="REVIEW_LIMITS.text"
        placeholder="Что понравилось, что зацепило, кому стоит читать."
        :aria-invalid="errors.text ? 'true' : 'false'"
        :aria-describedby="errors.text ? 'review-text-error' : undefined"
        @input="clearError('text')"
        @blur="validateField('text')"
      ></textarea>
    </FormField>

    <div class="review-form-actions">
      <button
        type="button"
        class="review-form-cancel"
        :disabled="submitting"
        data-testid="cancel-review-button"
        @click="emit('cancel')"
      >
        Отмена
      </button>
      <button
        type="submit"
        class="review-submit"
        :disabled="submitting"
        :aria-busy="submitting ? 'true' : 'false'"
        data-testid="submit-review-button"
      >
        {{ submitting ? 'Сохраняем…' : review ? 'Сохранить' : 'Опубликовать' }}
      </button>
    </div>
  </form>
</template>

<style scoped>
.review-form {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.review-form :deep(.field) {
  gap: 8px;
}

.review-form-banner {
  padding: 12px 14px;
  border-radius: 12px;
  background: var(--color-error-soft);
  font-family: var(--font-body);
  font-size: 13px;
  line-height: 1.45;
  color: #b23a3a;
}

.rating-field {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.rating-label {
  font-family: var(--font-body);
  font-size: 13px;
  font-weight: 500;
  line-height: 1.3;
  letter-spacing: -0.01em;
  color: var(--color-text);
}

.rating-row {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.rating-stars {
  display: flex;
  align-items: center;
  gap: 2px;
}

.rating-star {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  padding: 0;
  border: none;
  border-radius: 8px;
  background: transparent;
  color: var(--color-text-muted);
  line-height: 0;
  cursor: pointer;
  transition:
    color 0.15s ease,
    background-color 0.15s ease;
}

.rating-star.is-active {
  color: var(--color-brand);
}

.rating-star:focus-visible {
  outline: 2px solid var(--color-brand);
  outline-offset: 2px;
}

@media (hover: hover) and (pointer: fine) {
  .rating-star:hover {
    background: var(--color-brand-soft);
    color: var(--color-brand);
  }
}

.rating-value {
  font-family: var(--font-body);
  font-size: 13px;
  color: var(--color-text-secondary);
}

.rating-error {
  margin: 0;
  font-family: var(--font-body);
  font-size: 12px;
  line-height: 1.4;
  color: #b23a3a;
}

.form-input,
.form-textarea {
  width: 100%;
  border: 1px solid transparent;
  border-radius: 12px;
  background: var(--color-bg);
  color: var(--color-text);
  font-family: var(--font-body);
  font-size: 16px;
  line-height: 1.4;
  transition-property: background-color, box-shadow;
  transition-duration: 150ms;
  transition-timing-function: ease-out;
}

.form-input {
  height: 52px;
  padding: 0 16px;
}

.form-textarea {
  min-height: 132px;
  padding: 14px 16px;
  resize: vertical;
}

.form-input::placeholder,
.form-textarea::placeholder {
  color: #6e6e78;
  opacity: 1;
}

.form-input:focus,
.form-textarea:focus {
  outline: none;
  background: var(--color-surface);
  box-shadow: 0 0 0 1.5px var(--color-ink);
}

.form-input[aria-invalid='true'],
.form-textarea[aria-invalid='true'] {
  background: var(--color-surface);
  box-shadow: 0 0 0 1.5px var(--color-error);
}

.review-form-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 4px;
}

/* Кнопка 1-в-1 с «Читать» на главной: жёлтая #FFE266, ink-текст,
   height 48, radius 8, 14/500, cursor: pointer. */
.review-submit {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  min-width: 180px;
  height: 48px;
  padding: 12px 24px;
  border: none;
  border-radius: 8px;
  background: #ffe266;
  color: #191919;
  font-family: var(--font-body);
  font-size: 14px;
  font-weight: 500;
  line-height: 24px;
  letter-spacing: -0.02em;
  cursor: pointer;
  transition-property: background-color, filter, transform;
  transition-duration: 180ms;
  transition-timing-function: ease;
}

@media (hover: hover) and (pointer: fine) {
  .review-submit:hover:not(:disabled) {
    filter: brightness(0.96);
    transform: translateY(-1px);
  }
}

.review-submit:active:not(:disabled) {
  filter: none;
  transform: none;
}

.review-submit:focus-visible {
  outline: 2px solid var(--color-ink);
  outline-offset: 2px;
}

.review-submit:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.review-form-cancel {
  padding: 8px 12px;
  border: none;
  background: none;
  font-family: var(--font-body);
  font-size: 14px;
  font-weight: 500;
  color: var(--color-text-secondary);
  cursor: pointer;
}

.review-form-cancel:focus-visible {
  outline: 2px solid var(--color-brand);
  outline-offset: 2px;
  border-radius: 6px;
}

@media (hover: hover) and (pointer: fine) {
  .review-form-cancel:hover:not(:disabled) {
    color: var(--color-text);
  }
}

.review-form-cancel:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

@media (max-width: 480px) {
  .review-form-actions {
    flex-direction: column-reverse;
    align-items: stretch;
  }

  .review-form-actions .review-submit {
    width: 100%;
  }
}
</style>
