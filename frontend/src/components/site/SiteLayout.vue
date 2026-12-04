<script setup lang="ts">
import AuthModal from '@/components/auth/AuthModal.vue'
import ClubFormModal from '@/components/form/ClubFormModal.vue'
import BottomNav from '@/components/site/BottomNav.vue'
// import PrivacyNote from '@/components/site/PrivacyNote.vue'
import SiteFooter from '@/components/site/SiteFooter.vue'
import SiteHeader from '@/components/site/SiteHeader.vue'
import SplashScreen from '@/components/site/SplashScreen.vue'
import ToastNotification from '@/components/ui/ToastNotification.vue'

defineProps<{ landing?: boolean; auth?: boolean }>()
</script>

<template>
  <SplashScreen />
  <div class="app-layout">
    <SiteHeader />
    <main :class="{ 'main--landing': landing, 'main--auth': auth }">
      <slot />
    </main>
    <SiteFooter />
  </div>
  <BottomNav />
  <!-- <PrivacyNote /> -->
  <ToastNotification />
  <ClubFormModal />
  <AuthModal />
</template>
