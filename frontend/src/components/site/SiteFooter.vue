<script setup lang="ts">
import { onMounted } from 'vue'

import { GITHUB_URL, SITE_NAME, SITE_TAGLINE, TELEGRAM_URL } from '@/constants'
import { useCategories } from '@/composables/useCategories'
import { useClubFormModal } from '@/composables/useClubFormModal'

const { categories, load } = useCategories()
const { open: openClubForm } = useClubFormModal()

function openForm(): void {
  openClubForm()
}

onMounted(load)

const year = new Date().getFullYear()
</script>

<template>
  <footer class="footer">
    <div class="footer-frame">
      <span class="footer-hairline footer-hairline--top" aria-hidden="true"></span>

      <div class="footer-grid" :class="{ 'footer-grid--solo': categories.length === 0 }">
        <div class="footer-brand">
          <RouterLink
            :to="{ path: '/' }"
            class="footer-logo"
            aria-label="Читка — на главную"
            data-testid="footer-brand-link"
          >
            {{ SITE_NAME }}
          </RouterLink>
          <p class="footer-tagline">{{ SITE_TAGLINE }}</p>
          <div class="footer-socials">
            <a
              :href="TELEGRAM_URL"
              class="footer-social"
              target="_blank"
              rel="noopener"
              aria-label="Читка в Telegram"
              data-testid="footer-telegram-link"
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
                <path d="m22 2-7 20-4-9-9-4Z" />
                <path d="M22 2 11 13" />
              </svg>
            </a>
            <a
              :href="GITHUB_URL"
              class="footer-social"
              target="_blank"
              rel="noopener"
              aria-label="Читка на GitHub"
              data-testid="footer-github-link"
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
                <path
                  d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.403 5.403 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4"
                />
                <path d="M9 18c-4.51 2-5-2-7-2" />
              </svg>
            </a>
          </div>
        </div>

        <nav class="footer-col" aria-label="Разделы сайта">
          <span class="footer-heading">Разделы</span>
          <div class="footer-list">
            <RouterLink
              :to="{ path: '/', hash: '#catalog' }"
              class="footer-link"
              data-testid="footer-catalog-link"
            >
              Клубы
            </RouterLink>
            <button
              type="button"
              class="footer-link"
              data-testid="footer-add-book-button"
              @click="openForm"
            >
              Добавить книгу
            </button>
          </div>
        </nav>

        <nav v-if="categories.length" class="footer-col" aria-label="Категории">
          <span class="footer-heading">Категории</span>
          <div class="footer-list">
            <RouterLink
              v-for="(category, index) in categories"
              :key="category.slug"
              :to="{ name: 'category', params: { slug: category.slug } }"
              class="footer-link"
              :data-testid="`footer-category-on-row-${index}-link`"
            >
              {{ category.name }}
            </RouterLink>
          </div>
        </nav>
      </div>

      <span class="footer-hairline" aria-hidden="true"></span>

      <div class="footer-bottom">
        <p class="footer-copy" data-testid="footer-copyright-text">© {{ year }} {{ SITE_NAME }}</p>
      </div>
    </div>
  </footer>
</template>

<style scoped>
button.footer-link {
  padding: 0;
  border: none;
  background: none;
  text-align: left;
  cursor: pointer;
}
</style>
