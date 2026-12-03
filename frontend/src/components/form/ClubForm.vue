<script setup lang="ts">
import { computed, onMounted, reactive, shallowRef } from 'vue'

import { ApiError } from '@/api/client'
import { createClub } from '@/api/clubs'
import FormField from '@/components/form/FormField.vue'
import {
  createEmptyClubForm,
  FIELD_ORDER,
  LIMITS,
  toCreatePayload,
  validateClubForm,
  type ClubFormErrors,
  type ClubFormField,
} from '@/utils/clubForm'

const emit = defineEmits<{ success: [slug: string]; cancel: [] }>()

const values = reactive(createEmptyClubForm())
const errors = shallowRef<ClubFormErrors>({})
const submitting = shallowRef(false)
const serverError = shallowRef('')
const existingSlug = shallowRef('')

const descriptionLength = computed(() => values.description.length)
const descriptionLimit = LIMITS.description.toLocaleString('ru-RU')

onMounted(() => {
  document.getElementById('field-book_title')?.focus()
})

function describedBy(field: ClubFormField): string | undefined {
  return errors.value[field] ? `field-${field}-error` : undefined
}

function clearError(field: ClubFormField): void {
  if (!errors.value[field]) return
  const next: ClubFormErrors = { ...errors.value }
  delete next[field]
  errors.value = next
}

function validateField(field: ClubFormField): void {
  const result = validateClubForm(values)
  const next: ClubFormErrors = { ...errors.value }
  if (result[field]) next[field] = result[field]
  else delete next[field]
  errors.value = next
}

async function onSubmit(): Promise<void> {
  serverError.value = ''
  existingSlug.value = ''

  const result = validateClubForm(values)
  errors.value = result

  const firstInvalid = FIELD_ORDER.find((field) => result[field])
  if (firstInvalid) {
    document.getElementById(`field-${firstInvalid}`)?.focus()
    return
  }

  submitting.value = true
  try {
    const club = await createClub(toCreatePayload(values))
    emit('success', club.slug)
  } catch (reason) {
    if (reason instanceof ApiError) {
      serverError.value = reason.message
      const detail = (reason.payload as { detail?: { existing_slug?: string } } | null)?.detail
      if (detail?.existing_slug) existingSlug.value = detail.existing_slug
    } else {
      serverError.value = 'Не удалось создать клуб. Попробуйте ещё раз'
    }
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <form class="club-form" novalidate data-testid="add-book-form" @submit.prevent="onSubmit">
    <p class="club-form-lead">
      Расскажите о книге и клубе — карточка сразу появится в каталоге.
    </p>

    <div v-if="serverError" class="form-banner" role="alert" data-testid="form-server-error">
      <p class="form-banner-text">{{ serverError }}</p>
      <RouterLink
        v-if="existingSlug"
        :to="{ name: 'club', params: { slug: existingSlug } }"
        class="form-banner-link"
        data-testid="form-existing-club-link"
      >
        Открыть существующий клуб
      </RouterLink>
    </div>

    <div class="club-form-body">
      <FormField
        id="field-book_title"
        label="Название"
        testid="book-title"
        required
        :error="errors.book_title"
        hint="Как на обложке — по нему книгу ищут в каталоге."
      >
        <input
          id="field-book_title"
          v-model="values.book_title"
          class="form-input"
          type="text"
          name="book_title"
          data-testid="book-title-input"
          autocomplete="off"
          :maxlength="LIMITS.title"
          placeholder="Например, «Чистый код»"
          required
          :aria-invalid="errors.book_title ? 'true' : 'false'"
          :aria-describedby="describedBy('book_title')"
          @input="clearError('book_title')"
          @blur="validateField('book_title')"
        >
      </FormField>

      <div class="club-form-row">
        <FormField
          id="field-book_authors"
          label="Авторы"
          testid="book-authors"
          required
          :error="errors.book_authors"
          hint="Через запятую, если авторов несколько."
        >
          <input
            id="field-book_authors"
            v-model="values.book_authors"
            class="form-input"
            type="text"
            name="book_authors"
            data-testid="book-authors-input"
            autocomplete="off"
            :maxlength="LIMITS.authors"
            placeholder="Роберт Мартин"
            required
            :aria-invalid="errors.book_authors ? 'true' : 'false'"
            :aria-describedby="describedBy('book_authors')"
            @input="clearError('book_authors')"
            @blur="validateField('book_authors')"
          >
        </FormField>

        <FormField
          id="field-publication_year"
          label="Год"
          testid="publication-year"
          required
          :error="errors.publication_year"
        >
          <input
            id="field-publication_year"
            v-model="values.publication_year"
            class="form-input"
            type="text"
            name="publication_year"
            data-testid="publication-year-input"
            inputmode="numeric"
            autocomplete="off"
            maxlength="4"
            placeholder="2008"
            required
            :aria-invalid="errors.publication_year ? 'true' : 'false'"
            :aria-describedby="describedBy('publication_year')"
            @input="clearError('publication_year')"
            @blur="validateField('publication_year')"
          >
        </FormField>
      </div>

      <FormField
        id="field-description"
        label="Описание книги"
        testid="description"
        required
        :error="errors.description"
        :counter="`${descriptionLength.toLocaleString('ru-RU')} / ${descriptionLimit}`"
      >
        <textarea
          id="field-description"
          v-model="values.description"
          class="form-textarea"
          name="description"
          data-testid="description-textarea"
          rows="4"
          :maxlength="LIMITS.description"
          placeholder="О чём книга, что читаем и как часто встречаемся."
          required
          :aria-invalid="errors.description ? 'true' : 'false'"
          :aria-describedby="describedBy('description')"
          @input="clearError('description')"
          @blur="validateField('description')"
        ></textarea>
      </FormField>

      <FormField
        id="field-telegram_chat_link"
        label="Ссылка на Telegram чат"
        testid="telegram-link"
        required
        :error="errors.telegram_chat_link"
        hint="Появится кнопкой на странице клуба."
      >
        <input
          id="field-telegram_chat_link"
          v-model="values.telegram_chat_link"
          class="form-input"
          type="url"
          name="telegram_chat_link"
          data-testid="telegram-link-input"
          autocomplete="off"
          placeholder="https://t.me/your_chat"
          required
          :aria-invalid="errors.telegram_chat_link ? 'true' : 'false'"
          :aria-describedby="describedBy('telegram_chat_link')"
          @input="clearError('telegram_chat_link')"
          @blur="validateField('telegram_chat_link')"
        >
      </FormField>
    </div>

    <div class="club-form-actions">
      <button
        type="submit"
        class="submit-btn"
        data-testid="submit-book-button"
        :disabled="submitting"
        :aria-busy="submitting ? 'true' : 'false'"
      >
        {{ submitting ? 'Добавляем…' : 'Добавить книгу' }}
      </button>
      <button type="button" class="cancel-btn" data-testid="cancel-book-button" @click="emit('cancel')">Отмена</button>
    </div>
  </form>
</template>

<style scoped>
.club-form {
  display: flex;
  flex-direction: column;
  gap: 18px;
  padding: 20px 24px 24px;
}

.club-form-lead {
  margin: -4px 0 0;
  font-family: var(--font-body);
  font-size: 14px;
  line-height: 1.5;
  color: var(--color-text-secondary);
}

.form-banner {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 12px 14px;
  border-radius: var(--radius-md);
  background: var(--color-error-soft);
  border: 1px solid rgba(224, 83, 83, 0.28);
}

.form-banner-text {
  margin: 0;
  font-family: var(--font-body);
  font-size: 14px;
  line-height: 1.4;
  color: #b23a3a;
}

.form-banner-link {
  align-self: flex-start;
  font-family: var(--font-body);
  font-size: 14px;
  font-weight: 500;
  color: #b23a3a;
  text-decoration: underline;
}

.club-form-body {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.club-form-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 160px;
  gap: 16px;
}

@media (max-width: 520px) {
  .club-form-row {
    grid-template-columns: 1fr;
  }
}

.form-input,
.form-textarea {
  width: 100%;
  border: 1px solid rgba(26, 28, 43, 0.24);
  border-radius: var(--radius-md);
  background: var(--color-surface);
  color: var(--color-text);
  font-family: var(--font-body);
  font-size: 16px;
  line-height: 1.4;
  transition-property: border-color, box-shadow;
  transition-duration: 150ms;
  transition-timing-function: ease-out;
}

.form-input {
  height: 48px;
  padding: 0 14px;
}

.form-textarea {
  min-height: 120px;
  padding: 12px 14px;
  resize: vertical;
}

.form-input::placeholder,
.form-textarea::placeholder {
  color: var(--color-text-secondary);
  opacity: 1;
}

@media (hover: hover) and (pointer: fine) {
  .form-input:hover,
  .form-textarea:hover {
    border-color: rgba(26, 28, 43, 0.38);
  }
}

.form-input:focus,
.form-textarea:focus {
  outline: none;
  border-color: var(--color-brand);
  box-shadow: 0 0 0 4px var(--color-brand-ring);
}

.form-input[aria-invalid='true'],
.form-textarea[aria-invalid='true'] {
  border-color: var(--color-error);
}

.form-input[aria-invalid='true']:focus,
.form-textarea[aria-invalid='true']:focus {
  box-shadow: 0 0 0 4px rgba(224, 83, 83, 0.18);
}

.club-form-actions {
  position: sticky;
  bottom: 0;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 2px -24px -24px;
  padding: 16px 24px;
  background: var(--color-surface);
  border-top: 1px solid var(--color-stroke-subtle);
}

.submit-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: 48px;
  padding: 0 22px;
  border: none;
  border-radius: var(--radius-sm);
  background: #ffe266;
  color: #191919;
  font-family: var(--font-body);
  font-size: 15px;
  font-weight: 500;
  letter-spacing: -0.01em;
  cursor: pointer;
  transition-property: transform, filter, opacity;
  transition-duration: 150ms;
  transition-timing-function: ease-out;
}

@media (hover: hover) and (pointer: fine) {
  .submit-btn:hover:not(:disabled) {
    filter: brightness(0.96);
  }
}

@media (prefers-reduced-motion: no-preference) {
  .submit-btn:active:not(:disabled) {
    transform: scale(0.96);
  }
}

.submit-btn:disabled {
  cursor: progress;
  opacity: 0.65;
}

.cancel-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: 48px;
  padding: 0 16px;
  border: none;
  border-radius: var(--radius-sm);
  background: transparent;
  font-family: var(--font-body);
  font-size: 15px;
  font-weight: 500;
  color: var(--color-text-secondary);
  cursor: pointer;
  transition-property: background-color, color;
  transition-duration: 150ms;
  transition-timing-function: ease-out;
}

@media (hover: hover) and (pointer: fine) {
  .cancel-btn:hover {
    background-color: rgba(25, 25, 25, 0.06);
    color: var(--color-text);
  }
}

@media (max-width: 600px) {
  .club-form {
    padding: 16px 16px 20px;
  }

  .club-form-actions {
    flex-direction: column-reverse;
    align-items: stretch;
    margin: 0 -16px -20px;
    padding: 14px 16px;
  }

  .submit-btn,
  .cancel-btn {
    width: 100%;
  }
}
</style>
