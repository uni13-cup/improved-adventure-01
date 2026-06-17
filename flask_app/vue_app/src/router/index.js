import { createRouter, createWebHistory } from 'vue-router'
import AuthView from '../views/AuthView.vue'
import DashboardView from '../views/DashboardView.vue'
import HealthView from '../views/HealthView.vue'
import SymptomsView from '../views/SymptomsView.vue'
import MentalView from '../views/MentalView.vue'
import UserView from '../views/UserView.vue'
import AIChatView from '../views/AIChatView.vue'
import { useAuthStore } from '../store/index.js'

const routes = [
  {
    path: '/',
    name: 'Auth',
    component: AuthView
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: DashboardView,
    meta: { requiresAuth: true }
  },
  {
    path: '/health',
    name: 'Health',
    component: HealthView,
    meta: { requiresAuth: true }
  },
  {
    path: '/symptoms',
    name: 'Symptoms',
    component: SymptomsView,
    meta: { requiresAuth: true }
  },
  {
    path: '/mental',
    name: 'Mental',
    component: MentalView,
    meta: { requiresAuth: true }
  },
  {
    path: '/user',
    name: 'User',
    component: UserView,
    meta: { requiresAuth: true }
  },
  {
    path: '/ai-chat',
    name: 'AIChat',
    component: AIChatView,
    meta: { requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  // 检查 localStorage 中的 token
  const token = localStorage.getItem('token')
  const requiresAuth = to.matched.some(record => record.meta.requiresAuth)
  const isAuthPage = to.path === '/'
  
  if (requiresAuth && !token) {
    // 需要认证但未登录，重定向到登录页
    console.log('路由守卫：需要认证但未登录，重定向到登录页')
    next('/')
  } else if (isAuthPage && token) {
    // 已登录但访问登录页，重定向到仪表盘
    console.log('路由守卫：已登录但访问登录页，重定向到仪表盘')
    next('/dashboard')
  } else {
    // 其他情况继续访问
    console.log('路由守卫：继续访问', to.path)
    next()
  }
})

export default router