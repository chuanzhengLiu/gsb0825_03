import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
  { path: '/', name: 'Home', component: () => import('../views/Home.vue') },
  { path: '/login', name: 'Login', component: () => import('../views/Login.vue'), meta: { guest: true } },
  { path: '/register', name: 'Register', component: () => import('../views/Register.vue'), meta: { guest: true } },
  { path: '/recipes', name: 'Recipes', component: () => import('../views/Recipes.vue') },
  { path: '/recipes/new', name: 'RecipeNew', component: () => import('../views/RecipeForm.vue'), meta: { requireAuth: true } },
  { path: '/recipes/:id', name: 'RecipeDetail', component: () => import('../views/RecipeDetail.vue') },
  { path: '/recipes/:id/edit', name: 'RecipeEdit', component: () => import('../views/RecipeForm.vue'), meta: { requireAuth: true } },
  { path: '/timer', name: 'Timer', component: () => import('../views/Timer.vue') },
  { path: '/brews', name: 'Brews', component: () => import('../views/Brews.vue'), meta: { requireAuth: true } },
  { path: '/brews/new', name: 'BrewNew', component: () => import('../views/BrewForm.vue'), meta: { requireAuth: true } },
  { path: '/brews/:id/edit', name: 'BrewEdit', component: () => import('../views/BrewForm.vue'), meta: { requireAuth: true } },
  { path: '/compare', name: 'Compare', component: () => import('../views/Compare.vue'), meta: { requireAuth: true } },
  { path: '/community', name: 'Community', component: () => import('../views/Community.vue') },
  { path: '/profile', name: 'Profile', component: () => import('../views/Profile.vue'), meta: { requireAuth: true } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  const auth = useAuthStore()
  if (to.meta.requireAuth && !auth.isLoggedIn) {
    next('/login')
  } else if (to.meta.guest && auth.isLoggedIn) {
    next('/')
  } else {
    next()
  }
})

export default router
