<script setup lang="ts">
import CatalogSection from '@/components/catalog/CatalogSection.vue'
import LandingHero from '@/components/landing/LandingHero.vue'
import SiteHeader from '@/components/site/SiteHeader.vue'
import SiteLayout from '@/components/site/SiteLayout.vue'
import { useHomeScrollLock } from '@/composables/useHomeScrollLock'
import type { Crumb } from '@/types/ui'

useHomeScrollLock()

const crumbs: Crumb[] = [{ label: 'Клубы', to: { path: '/', hash: '#catalog' } }]
</script>

<template>
  <SiteLayout landing>
    <LandingHero />

    <div id="catalog">
      <SiteHeader suffix="-second" />
      <CatalogSection :crumbs="crumbs" trailing-slash hide-scroll-top />
    </div>
  </SiteLayout>
</template>
