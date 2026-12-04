<script setup lang="ts">
const ITEMS = 10
</script>

<template>
  <div class="landing-marquee" data-testid="landing-marquee-section">
    <div v-for="row in 2" :key="row" class="landing-marquee__row">
      <div class="landing-marquee__track">
        <ul
          v-for="list in 2"
          :key="list"
          class="landing-marquee__list"
          :aria-hidden="row > 1 || list > 1 ? 'true' : undefined"
        >
          <li v-for="item in ITEMS" :key="item" class="landing-marquee__item">
            Бесплатно и без регистрации
          </li>
        </ul>
      </div>
    </div>
  </div>
</template>
