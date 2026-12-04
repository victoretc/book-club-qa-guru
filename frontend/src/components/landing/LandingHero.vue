<script setup lang="ts">
import InteractiveGrid from '@/components/landing/InteractiveGrid.vue'
import LandingMarquee from '@/components/landing/LandingMarquee.vue'
</script>

<template>
  <section class="landing-hero">
    <InteractiveGrid />
    <div class="landing-copy">
      <div class="landing-heads">
        <h1 class="landing-title" data-testid="hero-title">Каталог книжных клубов</h1>
        <p class="landing-sub" data-testid="hero-subtitle">
          Читаешь книгу и не с кем обсудить? Найди клуб по названию книги. Не нашёл свою книгу —
          создай клуб по книге за несколько минут. Бесплатно и без регистрации.
        </p>
      </div>
      <div class="landing-actions">
        <a href="#catalog" class="base-btn base-btn--primary" data-testid="hero-read-button"
          >Читать</a
        >
        <a href="#catalog" class="base-btn base-btn--outline" data-testid="hero-secondary-button"
          >Кликну сюда</a
        >
      </div>
    </div>
    <LandingMarquee />
  </section>
</template>
