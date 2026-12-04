import { createRouter, createWebHistory } from 'vue-router'

import { useAuthModal } from '@/composables/useAuthModal'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('@/views/HomeView.vue'),
    },
    {
      path: '/clubs/:slug',
      name: 'club',
      component: () => import('@/views/ClubView.vue'),
      props: true,
    },
    {
      path: '/categories',
      name: 'categories',
      component: () => import('@/views/CategoriesView.vue'),
    },
    {
      path: '/categories/:slug',
      name: 'category',
      component: () => import('@/views/CategoryView.vue'),
      props: true,
    },
    {
      path: '/login',
      redirect: { name: 'home' },
    },
    {
      path: '/profile',
      name: 'profile',
      component: () => import('@/views/ProfileView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/register',
      redirect: { name: 'home' },
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'not-found',
      component: () => import('@/views/NotFoundView.vue'),
    },
  ],
  scrollBehavior(to) {
    if (to.hash) {
      return new Promise((resolve) => {
        setTimeout(() => {
          resolve({ el: to.hash, top: 16, behavior: 'smooth' })
        }, 0)
      })
    }
    return { top: 0 }
  },
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()

  if (to.meta.requiresAuth) {
    if (!auth.loaded) await auth.load()
    if (!auth.isAuthenticated) {
      auth.rememberReturnTo(to.fullPath)
      useAuthModal().open('login')
      return { name: 'home' }
    }
  }

  return true
})

export default router
