<template>
  <div class="auth-page">
    <!-- 左侧装饰区 -->
    <div class="auth-decoration">
      <div class="deco-content">
        <div class="deco-icon">☯</div>
        <h1 class="deco-title">太极健康系统</h1>
        <p class="deco-subtitle">融合传统太极智慧与现代健康科技<br>守护您的身心健康</p>

        <div class="deco-features">
          <div class="feature-item" v-for="f in features" :key="f.title">
            <span class="feature-icon">{{ f.icon }}</span>
            <div>
              <div class="feature-title">{{ f.title }}</div>
              <div class="feature-desc">{{ f.desc }}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 装饰圆圈 -->
      <div class="deco-circle deco-circle-1"></div>
      <div class="deco-circle deco-circle-2"></div>
      <div class="deco-circle deco-circle-3"></div>
    </div>

    <!-- 右侧表单区 -->
    <div class="auth-form-area">
      <div class="auth-card">
        <!-- Logo（移动端显示） -->
        <div class="auth-logo-mobile">
          <span class="auth-logo-icon">☯</span>
          <span class="auth-logo-text">太极健康系统</span>
        </div>

        <!-- 标签切换 -->
        <div class="auth-tabs">
          <button
            class="auth-tab"
            :class="{ active: activeTab === 'login' }"
            @click="switchTab('login')"
          >
            登录账户
          </button>
          <button
            class="auth-tab"
            :class="{ active: activeTab === 'register' }"
            @click="switchTab('register')"
          >
            创建账户
          </button>
          <div class="tab-indicator" :style="tabIndicatorStyle"></div>
        </div>

        <!-- 登录表单 -->
        <transition name="slide-fade" mode="out-in">
          <form v-if="activeTab === 'login'" key="login" @submit.prevent="handleLogin" class="auth-form">
            <div class="form-welcome">
              <h2>欢迎回来 👋</h2>
              <p>请输入您的账户信息继续使用</p>
            </div>

            <div class="form-group">
              <label class="form-label" for="login-username">用户名</label>
              <div class="input-wrapper">
                <span class="input-icon">👤</span>
                <input
                  class="form-input with-icon"
                  type="text"
                  id="login-username"
                  v-model="loginForm.username"
                  required
                  placeholder="请输入用户名"
                  autocomplete="username"
                />
              </div>
            </div>

            <div class="form-group">
              <label class="form-label" for="login-password">密码</label>
              <div class="input-wrapper">
                <span class="input-icon">🔒</span>
                <input
                  class="form-input with-icon"
                  :type="showPassword ? 'text' : 'password'"
                  id="login-password"
                  v-model="loginForm.password"
                  required
                  placeholder="请输入密码"
                  autocomplete="current-password"
                />
                <button type="button" class="input-toggle" @click="showPassword = !showPassword">
                  {{ showPassword ? '🙈' : '👁' }}
                </button>
              </div>
            </div>

            <transition name="fade">
              <div v-if="error" class="alert alert-error">
                <span>⚠️</span> {{ error }}
              </div>
            </transition>

            <button type="submit" class="btn btn-primary btn-lg auth-submit" :disabled="loading">
              <span v-if="loading" class="btn-spinner"></span>
              <span>{{ loading ? '登录中...' : '立即登录' }}</span>
            </button>

            <p class="auth-switch">
              还没有账户？
              <button type="button" class="link-btn" @click="switchTab('register')">立即注册</button>
            </p>
          </form>

          <!-- 注册表单 -->
          <form v-else key="register" @submit.prevent="handleRegister" class="auth-form">
            <div class="form-welcome">
              <h2>创建账户 🌱</h2>
              <p>开启您的健康管理之旅</p>
            </div>

            <div class="form-group">
              <label class="form-label" for="register-username">用户名</label>
              <div class="input-wrapper">
                <span class="input-icon">👤</span>
                <input
                  class="form-input with-icon"
                  type="text"
                  id="register-username"
                  v-model="registerForm.username"
                  required
                  placeholder="2-20个字符"
                  autocomplete="username"
                />
              </div>
            </div>

            <div class="form-group">
              <label class="form-label" for="register-email">邮箱（可选）</label>
              <div class="input-wrapper">
                <span class="input-icon">📧</span>
                <input
                  class="form-input with-icon"
                  type="email"
                  id="register-email"
                  v-model="registerForm.email"
                  placeholder="请输入邮箱地址"
                  autocomplete="email"
                />
              </div>
            </div>

            <div class="form-group">
              <label class="form-label" for="register-password">密码</label>
              <div class="input-wrapper">
                <span class="input-icon">🔒</span>
                <input
                  class="form-input with-icon"
                  :type="showRegPassword ? 'text' : 'password'"
                  id="register-password"
                  v-model="registerForm.password"
                  required
                  placeholder="至少6位密码"
                  autocomplete="new-password"
                />
                <button type="button" class="input-toggle" @click="showRegPassword = !showRegPassword">
                  {{ showRegPassword ? '🙈' : '👁' }}
                </button>
              </div>
              <!-- 密码强度指示 -->
              <div class="password-strength" v-if="registerForm.password">
                <div class="strength-bars">
                  <span
                    v-for="i in 4"
                    :key="i"
                    class="strength-bar"
                    :class="{ active: passwordStrength >= i, [`level-${passwordStrength}`]: true }"
                  ></span>
                </div>
                <span class="strength-label">{{ passwordStrengthLabel }}</span>
              </div>
            </div>

            <transition name="fade">
              <div v-if="error" class="alert alert-error">
                <span>⚠️</span> {{ error }}
              </div>
            </transition>

            <button type="submit" class="btn btn-primary btn-lg auth-submit" :disabled="loading">
              <span v-if="loading" class="btn-spinner"></span>
              <span>{{ loading ? '注册中...' : '创建账户' }}</span>
            </button>

            <p class="auth-switch">
              已有账户？
              <button type="button" class="link-btn" @click="switchTab('login')">立即登录</button>
            </p>
          </form>
        </transition>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../store/index.js'

export default {
  name: 'AuthView',
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()

    const activeTab = ref('login')
    const loading = ref(false)
    const error = ref('')
    const showPassword = ref(false)
    const showRegPassword = ref(false)

    const loginForm = ref({ username: '', password: '' })
    const registerForm = ref({ username: '', email: '', password: '' })

    const features = [
      { icon: '📊', title: '体态分析', desc: '智能识别体态问题，精准评分' },
      { icon: '🧠', title: '心理健康', desc: 'SCL-90量表专业心理评估' },
      { icon: '🔍', title: '症状查询', desc: '快速查询症状与健康建议' },
      { icon: '☯', title: '太极指导', desc: '量身定制太极健身方案' },
    ]

    const tabIndicatorStyle = computed(() => ({
      transform: `translateX(${activeTab.value === 'login' ? '0%' : '100%'})`
    }))

    // 密码强度计算
    const passwordStrength = computed(() => {
      const pwd = registerForm.value.password
      if (!pwd) return 0
      let score = 0
      if (pwd.length >= 6) score++
      if (pwd.length >= 10) score++
      if (/[A-Z]/.test(pwd) || /[0-9]/.test(pwd)) score++
      if (/[^A-Za-z0-9]/.test(pwd)) score++
      return Math.min(score, 4)
    })

    const passwordStrengthLabel = computed(() => {
      const labels = ['', '弱', '一般', '强', '极强']
      return labels[passwordStrength.value] || ''
    })

    const switchTab = (tab) => {
      activeTab.value = tab
      error.value = ''
    }

    const handleLogin = async () => {
      loading.value = true
      error.value = ''
      try {
        const result = await authStore.login(loginForm.value.username, loginForm.value.password)
        if (result.success) {
          router.push('/dashboard')
        } else {
          error.value = result.message
        }
      } catch {
        error.value = '登录失败，请稍后重试'
      } finally {
        loading.value = false
      }
    }

    const handleRegister = async () => {
      if (registerForm.value.password.length < 6) {
        error.value = '密码长度不能少于 6 位'
        return
      }
      loading.value = true
      error.value = ''
      try {
        const result = await authStore.register(
          registerForm.value.username,
          registerForm.value.password,
          registerForm.value.email
        )
        if (result.success) {
          router.push('/dashboard')
        } else {
          error.value = result.message
        }
      } catch {
        error.value = '注册失败，请稍后重试'
      } finally {
        loading.value = false
      }
    }

    return {
      activeTab, loading, error, showPassword, showRegPassword,
      loginForm, registerForm, features, tabIndicatorStyle,
      passwordStrength, passwordStrengthLabel,
      switchTab, handleLogin, handleRegister
    }
  }
}
</script>

<style scoped>
/* ====== 整体布局 ====== */
.auth-page {
  min-height: 100vh;
  display: flex;
  background: var(--bg-page);
}

/* ====== 左侧装饰区 ====== */
.auth-decoration {
  flex: 1;
  background: var(--bg-nav);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 48px 40px;
  position: relative;
  overflow: hidden;
}

.deco-content {
  position: relative;
  z-index: 2;
  max-width: 420px;
}

.deco-icon {
  font-size: 64px;
  line-height: 1;
  margin-bottom: 20px;
  filter: drop-shadow(0 4px 16px rgba(52, 211, 153, 0.5));
  animation: float 4s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-8px); }
}

.deco-title {
  font-size: 32px;
  font-weight: 800;
  color: white;
  margin-bottom: 12px;
  letter-spacing: 0.02em;
}

.deco-subtitle {
  font-size: 15px;
  color: rgba(255,255,255,0.65);
  line-height: 1.7;
  margin-bottom: 40px;
}

.deco-features {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.feature-item {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  padding: 16px;
  background: rgba(255,255,255,0.07);
  border-radius: 12px;
  border: 1px solid rgba(255,255,255,0.1);
  transition: background var(--transition-fast);
}

.feature-item:hover {
  background: rgba(255,255,255,0.12);
}

.feature-icon {
  font-size: 24px;
  line-height: 1;
  flex-shrink: 0;
}

.feature-title {
  font-size: 14px;
  font-weight: 600;
  color: white;
  margin-bottom: 3px;
}

.feature-desc {
  font-size: 12px;
  color: rgba(255,255,255,0.55);
}

/* 装饰圆圈 */
.deco-circle {
  position: absolute;
  border-radius: 50%;
  background: rgba(255,255,255,0.04);
  pointer-events: none;
}

.deco-circle-1 {
  width: 320px;
  height: 320px;
  top: -80px;
  right: -80px;
  border: 1px solid rgba(255,255,255,0.08);
}

.deco-circle-2 {
  width: 200px;
  height: 200px;
  bottom: 80px;
  left: -60px;
  border: 1px solid rgba(255,255,255,0.06);
}

.deco-circle-3 {
  width: 120px;
  height: 120px;
  top: 40%;
  right: 30px;
  background: rgba(52, 211, 153, 0.08);
}

/* ====== 右侧表单区 ====== */
.auth-form-area {
  width: 460px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 32px;
  background: white;
}

.auth-card {
  width: 100%;
  max-width: 380px;
}

/* 移动端Logo */
.auth-logo-mobile {
  display: none;
  align-items: center;
  gap: 10px;
  margin-bottom: 28px;
  justify-content: center;
}

.auth-logo-icon {
  font-size: 28px;
}

.auth-logo-text {
  font-size: 18px;
  font-weight: 700;
  color: var(--color-primary-700);
}

/* ====== 标签切换 ====== */
.auth-tabs {
  display: flex;
  position: relative;
  background: var(--color-gray-100);
  border-radius: 10px;
  padding: 4px;
  margin-bottom: 28px;
}

.auth-tab {
  flex: 1;
  padding: 9px;
  background: none;
  border: none;
  font-size: 14px;
  font-weight: 500;
  color: var(--text-secondary);
  cursor: pointer;
  border-radius: 8px;
  position: relative;
  z-index: 1;
  transition: color var(--transition-fast);
  font-family: var(--font-sans);
}

.auth-tab.active {
  color: var(--color-primary-700);
  font-weight: 600;
}

.tab-indicator {
  position: absolute;
  top: 4px;
  left: 4px;
  width: calc(50% - 4px);
  height: calc(100% - 8px);
  background: white;
  border-radius: 7px;
  box-shadow: var(--shadow-sm);
  transition: transform var(--transition-spring);
  pointer-events: none;
}

/* ====== 表单 ====== */
.form-welcome {
  margin-bottom: 24px;
}

.form-welcome h2 {
  font-size: 22px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.form-welcome p {
  font-size: 14px;
  color: var(--text-secondary);
}

/* 带图标的输入框 */
.input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
}

.input-icon {
  position: absolute;
  left: 12px;
  font-size: 16px;
  z-index: 1;
  pointer-events: none;
}

.form-input.with-icon {
  padding-left: 40px;
}

.input-toggle {
  position: absolute;
  right: 12px;
  background: none;
  border: none;
  cursor: pointer;
  font-size: 16px;
  padding: 4px;
  border-radius: 4px;
  line-height: 1;
}

/* 密码强度 */
.password-strength {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 6px;
}

.strength-bars {
  display: flex;
  gap: 3px;
}

.strength-bar {
  width: 30px;
  height: 4px;
  background: var(--color-gray-200);
  border-radius: 2px;
  transition: background var(--transition-fast);
}

.strength-bar.active.level-1 { background: #ef4444; }
.strength-bar.active.level-2 { background: #f59e0b; }
.strength-bar.active.level-3 { background: #10b981; }
.strength-bar.active.level-4 { background: #059669; }

.strength-label {
  font-size: 12px;
  color: var(--text-secondary);
}

/* 提交按钮 */
.auth-submit {
  width: 100%;
  margin-top: 8px;
  position: relative;
}

.btn-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255,255,255,0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

/* 切换提示 */
.auth-switch {
  text-align: center;
  margin-top: 16px;
  font-size: 14px;
  color: var(--text-secondary);
}

.link-btn {
  background: none;
  border: none;
  color: var(--color-primary-600);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  padding: 0;
  font-family: var(--font-sans);
  transition: color var(--transition-fast);
}

.link-btn:hover {
  color: var(--color-primary-700);
  text-decoration: underline;
}

/* 表单切换动画 */
.slide-fade-enter-active,
.slide-fade-leave-active {
  transition: all 0.2s ease;
}

.slide-fade-enter-from {
  opacity: 0;
  transform: translateX(10px);
}

.slide-fade-leave-to {
  opacity: 0;
  transform: translateX(-10px);
}

/* ====== 响应式 ====== */
@media (max-width: 768px) {
  .auth-page {
    flex-direction: column;
  }

  .auth-decoration {
    display: none;
  }

  .auth-form-area {
    width: 100%;
    padding: 32px 24px;
    align-items: flex-start;
    padding-top: 60px;
  }

  .auth-logo-mobile {
    display: flex;
  }

  .auth-card {
    max-width: 100%;
  }
}
</style>
