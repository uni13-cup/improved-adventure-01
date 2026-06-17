import { createApp } from 'vue'
import App from './App.vue'
import router from './router/index.js'
import { createPinia } from 'pinia'
import axios from 'axios'
import './style.css'

// 创建 Pinia 实例
const pinia = createPinia()

// 配置 axios 全局默认值
// 使用相对路径，确保通过 Vite 代理访问后端
axios.defaults.baseURL = ''
axios.defaults.headers.common['Content-Type'] = 'application/json'
axios.defaults.timeout = 15000 // 15s 超时

// 请求拦截器：自动附加 JWT Token，并确保使用相对路径
axios.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    // 确保 URL 是相对路径（以 / 开头），这样 Vite 代理才能正常工作
    if (config.url && !config.url.startsWith('http') && !config.url.startsWith('/')) {
      config.url = '/' + config.url
    }
    return config
  },
  error => Promise.reject(error)
)

// 响应拦截器：统一处理 401 跳转和错误
axios.interceptors.response.use(
  response => response,
  error => {
    // 处理 401 未授权错误
    if (error.response?.status === 401) {
      console.log('[Axios] 401 未授权，清除 token 并跳转登录页')
      localStorage.removeItem('token')
      // 使用 window.location 避免循环导入
      window.location.href = '/'
    }
    return Promise.reject(error)
  }
)

// 创建并挂载 Vue 应用
const app = createApp(App)
app.use(router)
app.use(pinia)
app.mount('#app')

// 应用初始化后恢复认证状态
import { useAuthStore } from './store/index.js'
const authStore = useAuthStore()
authStore.restoreAuth()
console.log('[App] 应用初始化完成，认证状态已恢复')
