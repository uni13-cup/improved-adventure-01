<template>
  <div class="app-root">
    <!-- 侧边栏导航（已登录） -->
    <aside v-if="isLoggedIn" class="sidebar" :class="{ 'sidebar-open': sidebarOpen }">
      <!-- 品牌Logo -->
      <div class="sidebar-brand">
        <div class="brand-icon">☯</div>
        <div class="brand-text">
          <span class="brand-name">太极健康</span>
          <span class="brand-tagline">智能健康管理</span>
        </div>
      </div>

      <!-- 用户信息 -->
      <div class="sidebar-user">
        <div class="user-avatar">{{ userInitial }}</div>
        <div class="user-info">
          <span class="user-name">{{ username }}</span>
          <span class="user-role">健康用户</span>
        </div>
      </div>

      <!-- 导航菜单 -->
      <nav class="sidebar-nav">
        <router-link
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          class="nav-link"
          active-class="nav-link-active"
          @click="sidebarOpen = false"
        >
          <span class="nav-icon">{{ item.icon }}</span>
          <span class="nav-label">{{ item.label }}</span>
          <span v-if="item.badge" class="nav-badge">{{ item.badge }}</span>
        </router-link>
      </nav>

      <!-- 退出按钮 -->
      <div class="sidebar-footer">
        <button @click="logout" class="logout-btn">
          <span>🚪</span>
          <span>退出登录</span>
        </button>
      </div>
    </aside>

    <!-- 移动端遮罩 -->
    <div
      v-if="isLoggedIn && sidebarOpen"
      class="sidebar-overlay"
      @click="sidebarOpen = false"
    ></div>

    <!-- 主内容区 -->
    <div class="main-wrapper" :class="{ 'has-sidebar': isLoggedIn }">
      <!-- 顶部栏（移动端） -->
      <header v-if="isLoggedIn" class="topbar">
        <button class="menu-toggle" @click="sidebarOpen = !sidebarOpen">
          <span></span><span></span><span></span>
        </button>
        <span class="topbar-title">太极健康系统</span>
        <div class="topbar-avatar">{{ userInitial }}</div>
      </header>

      <!-- 路由视图 -->
      <main class="page-content">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from './store/index.js'

export default {
  name: 'App',
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()
    const sidebarOpen = ref(false)

    const isLoggedIn = computed(() => authStore.isLoggedIn)
    const username = computed(() => authStore.currentUser?.username || '用户')
    const userInitial = computed(() => (authStore.currentUser?.username || 'U').charAt(0).toUpperCase())

    const navItems = [
      { path: '/dashboard', icon: '🏠', label: '健康首页' },
      { path: '/health',    icon: '📊', label: '体态分析' },
      { path: '/symptoms',  icon: '🔍', label: '症状查询' },
      { path: '/mental',    icon: '🧠', label: '心理健康' },
      { path: '/ai-chat',   icon: '🤖', label: 'AI 助手' },
      { path: '/user',      icon: '👤', label: '个人中心' },
    ]

    const logout = () => {
      authStore.logout()
      sidebarOpen.value = false
      router.push('/')
    }

    return { isLoggedIn, username, userInitial, navItems, sidebarOpen, logout }
  }
}
</script>

<style>
/* ================================================
   应用整体布局
   ================================================ */
.app-root {
  display: flex;
  min-height: 100vh;
  position: relative;
}

/* ================================================
   侧边栏
   ================================================ */
.sidebar {
  width: 260px;
  min-height: 100vh;
  background: var(--bg-nav);
  display: flex;
  flex-direction: column;
  position: fixed;
  left: 0;
  top: 0;
  bottom: 0;
  z-index: 100;
  transition: transform var(--transition-base);
  overflow-y: auto;
}

/* 品牌 */
.sidebar-brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 28px 20px 20px;
  border-bottom: 1px solid rgba(255,255,255,0.1);
}

.brand-icon {
  font-size: 32px;
  line-height: 1;
  filter: drop-shadow(0 2px 8px rgba(52, 211, 153, 0.5));
}

.brand-text {
  display: flex;
  flex-direction: column;
}

.brand-name {
  color: white;
  font-size: 18px;
  font-weight: 700;
  letter-spacing: 0.05em;
}

.brand-tagline {
  color: rgba(255,255,255,0.55);
  font-size: 11px;
  margin-top: 2px;
}

/* 用户信息 */
.sidebar-user {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 20px;
  margin: 8px 12px;
  background: rgba(255,255,255,0.08);
  border-radius: 12px;
}

.user-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--color-primary-400), var(--color-primary-600));
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 700;
  font-size: 16px;
  flex-shrink: 0;
}

.user-info {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.user-name {
  color: white;
  font-size: 14px;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.user-role {
  color: rgba(255,255,255,0.5);
  font-size: 11px;
  margin-top: 1px;
}

/* 导航菜单 */
.sidebar-nav {
  flex: 1;
  padding: 8px 12px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 11px 14px;
  border-radius: 10px;
  color: rgba(255,255,255,0.7);
  text-decoration: none;
  font-size: 14px;
  font-weight: 500;
  transition: all var(--transition-fast);
  position: relative;
}

.nav-link:hover {
  background: rgba(255,255,255,0.1);
  color: white;
}

.nav-link-active {
  background: rgba(52, 211, 153, 0.2) !important;
  color: var(--color-primary-300) !important;
  border-left: 3px solid var(--color-primary-400);
}

.nav-icon {
  font-size: 18px;
  line-height: 1;
  flex-shrink: 0;
}

.nav-label {
  flex: 1;
}

.nav-badge {
  background: var(--color-primary-400);
  color: white;
  font-size: 10px;
  padding: 2px 7px;
  border-radius: 999px;
  font-weight: 600;
}

/* 侧边栏底部 */
.sidebar-footer {
  padding: 16px 12px 24px;
  border-top: 1px solid rgba(255,255,255,0.1);
}

.logout-btn {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 11px 14px;
  background: rgba(239, 68, 68, 0.15);
  color: #fca5a5;
  border: 1px solid rgba(239, 68, 68, 0.2);
  border-radius: 10px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);
  font-family: var(--font-sans);
}

.logout-btn:hover {
  background: rgba(239, 68, 68, 0.25);
  color: #fecaca;
}

/* 移动端遮罩 */
.sidebar-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.5);
  z-index: 99;
  backdrop-filter: blur(2px);
}

/* ================================================
   主内容区
   ================================================ */
.main-wrapper {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.main-wrapper.has-sidebar {
  margin-left: 260px;
}

/* 顶部栏（移动端） */
.topbar {
  display: none;
  align-items: center;
  padding: 0 16px;
  height: 56px;
  background: white;
  border-bottom: 1px solid var(--border-color);
  box-shadow: var(--shadow-sm);
  position: sticky;
  top: 0;
  z-index: 50;
  gap: 12px;
}

.menu-toggle {
  display: flex;
  flex-direction: column;
  gap: 5px;
  background: none;
  border: none;
  cursor: pointer;
  padding: 6px;
  border-radius: 6px;
}

.menu-toggle span {
  display: block;
  width: 20px;
  height: 2px;
  background: var(--text-primary);
  border-radius: 2px;
  transition: all var(--transition-fast);
}

.topbar-title {
  flex: 1;
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
}

.topbar-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--color-primary-400), var(--color-primary-600));
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 700;
  font-size: 13px;
}

/* 页面内容区 */
.page-content {
  flex: 1;
  padding: 32px;
  max-width: 1200px;
  width: 100%;
}

/* ================================================
   响应式
   ================================================ */
@media (max-width: 1024px) {
  .sidebar {
    transform: translateX(-100%);
    width: 280px;
  }

  .sidebar.sidebar-open {
    transform: translateX(0);
  }

  .main-wrapper.has-sidebar {
    margin-left: 0;
  }

  .topbar {
    display: flex;
  }

  .page-content {
    padding: 20px 16px;
  }
}

@media (max-width: 640px) {
  .page-content {
    padding: 16px 12px;
  }
}
</style>
