<script setup lang="ts">
import type { Crumb } from '@/types/ui'

withDefaults(defineProps<{ trail: Crumb[]; trailingSlash?: boolean }>(), { trailingSlash: false })
</script>

<template>
  <nav class="breadcrumbs-nav" aria-label="Хлебные крошки" data-testid="breadcrumbs-nav">
    <div class="breadcrumbs-nav__trail">
      <template v-for="(crumb, index) in trail" :key="crumb.label">
        <RouterLink
          v-if="crumb.to"
          :to="crumb.to"
          class="crumb crumb--link"
          :data-testid="`breadcrumb-on-row-${index}-link`"
        >
          {{ crumb.label }}
        </RouterLink>
        <span
          v-else
          class="crumb crumb--current"
          :data-testid="`breadcrumb-on-row-${index}-text`"
          >{{ crumb.label }}</span
        >
        <span v-if="index < trail.length - 1" class="crumb-sep">/</span>
      </template>
      <span v-if="trailingSlash" class="crumb-sep">/</span>
    </div>
  </nav>
</template>
