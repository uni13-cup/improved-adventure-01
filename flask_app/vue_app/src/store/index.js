import { defineStore } from 'pinia'
import axios from 'axios'

// 认证状态管理
export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    token: localStorage.getItem('token') || null,
    isLoggedIn: !!localStorage.getItem('token')
  }),
  
  getters: {
    currentUser: (state) => state.user,
    getToken: (state) => state.token
  },
  
  actions: {
    /**
     * 用户登录
     * @param {string} username - 用户名
     * @param {string} password - 密码
     * @returns {Promise<{success: boolean, message: string}>}
     */
    async login(username, password) {
      try {
        console.log('[AuthStore] 发起登录请求:', { username })
        
        const response = await axios.post('/api/auth/login', {
          username,
          password
        }, {
          headers: {
            'Content-Type': 'application/json'
          }
        })
        
        console.log('[AuthStore] 登录响应:', response.data)
        
        if (response.data.code === 200) {
          const { user_id, username: uname, email, access_token } = response.data.data
          
          // 更新状态
          this.user = { user_id, username: uname, email }
          this.token = access_token
          this.isLoggedIn = true
          
          // 存储 token 到本地存储（使用更安全的方式）
          localStorage.setItem('token', access_token)
          
          console.log('[AuthStore] 登录成功，用户信息:', this.user)
          return { success: true, message: response.data.message || '登录成功' }
        } else {
          console.warn('[AuthStore] 登录失败:', response.data.message)
          return { success: false, message: response.data.message || '登录失败' }
        }
      } catch (error) {
        const errorMsg = error.response?.data?.message || error.message || '登录失败，请稍后重试'
        console.error('[AuthStore] 登录异常:', {
          message: error.message,
          response: error.response?.data,
          status: error.response?.status
        })
        return { success: false, message: errorMsg }
      }
    },
    
    /**
     * 用户注册
     * @param {string} username - 用户名
     * @param {string} password - 密码
     * @param {string} [email] - 邮箱（可选）
     * @returns {Promise<{success: boolean, message: string}>}
     */
    async register(username, password, email = '') {
      try {
        console.log('[AuthStore] 发起注册请求:', { username, email })
        
        const payload = { username, password }
        if (email) {
          payload.email = email
        }
        
        const response = await axios.post('/api/auth/register', payload, {
          headers: {
            'Content-Type': 'application/json'
          }
        })
        
        console.log('[AuthStore] 注册响应:', response.data)
        
        if (response.data.code === 200) {
          const { user_id, username: uname, email: mail, access_token } = response.data.data
          
          // 更新状态
          this.user = { user_id, username: uname, email: mail }
          this.token = access_token
          this.isLoggedIn = true
          
          // 存储 token 到本地存储
          localStorage.setItem('token', access_token)
          
          console.log('[AuthStore] 注册成功，用户信息:', this.user)
          return { success: true, message: response.data.message || '注册成功' }
        } else {
          console.warn('[AuthStore] 注册失败:', response.data.message)
          return { success: false, message: response.data.message || '注册失败' }
        }
      } catch (error) {
        const errorMsg = error.response?.data?.message || error.message || '注册失败，请稍后重试'
        console.error('[AuthStore] 注册异常:', {
          message: error.message,
          response: error.response?.data,
          status: error.response?.status
        })
        return { success: false, message: errorMsg }
      }
    },
    
    /**
     * 用户登出
     */
    logout() {
      console.log('[AuthStore] 用户登出')
      this.user = null
      this.token = null
      this.isLoggedIn = false
      
      // 从本地存储移除 token
      localStorage.removeItem('token')
    },
    
    /**
     * 从本地存储恢复登录状态
     */
    restoreAuth() {
      const token = localStorage.getItem('token')
      if (token) {
        this.token = token
        this.isLoggedIn = true
        console.log('[AuthStore] 从本地存储恢复登录状态')
      }
    }
  }
})

// 健康记录状态管理
export const useHealthStore = defineStore('health', {
  state: () => ({
    records: [],
    latestRecord: null,
    loading: false,
    error: null
  }),
  
  actions: {
    async fetchHealthRecords() {
      this.loading = true
      this.error = null
      
      try {
        const response = await axios.get('/api/health/records')
        
        if (response.data.code === 200) {
          this.records = response.data.data.records
        }
      } catch (error) {
        console.error('获取健康记录失败:', error)
        this.error = '获取健康记录失败，请稍后重试'
      } finally {
        this.loading = false
      }
    },
    
    async fetchLatestHealthRecord() {
      this.loading = true
      this.error = null
      
      try {
        const response = await axios.get('/api/health/records/latest')
        
        if (response.data.code === 200) {
          this.latestRecord = response.data.data
        }
      } catch (error) {
        console.error('获取最新健康记录失败:', error)
        this.error = '获取最新健康记录失败，请稍后重试'
      } finally {
        this.loading = false
      }
    },
    
    async createHealthRecord(recordData) {
      this.loading = true
      this.error = null
      
      try {
        const response = await axios.post('/api/health/records', recordData)
        
        if (response.data.code === 200) {
          // 重新获取健康记录
          await this.fetchHealthRecords()
          await this.fetchLatestHealthRecord()
          return { success: true, message: response.data.message }
        } else {
          return { success: false, message: response.data.message }
        }
      } catch (error) {
        console.error('创建健康记录失败:', error)
        this.error = '创建健康记录失败，请稍后重试'
        return { success: false, message: '创建健康记录失败，请稍后重试' }
      } finally {
        this.loading = false
      }
    }
  }
})

// 症状和动作状态管理
export const useSymptomsStore = defineStore('symptoms', {
  state: () => ({
    symptoms: [],
    actions: [],
    loading: false,
    error: null
  }),
  
  actions: {
    async fetchSymptoms() {
      this.loading = true
      this.error = null
      
      try {
        const response = await axios.get('/api/symptoms')
        
        if (response.data.code === 200) {
          this.symptoms = response.data.data.symptoms
        }
      } catch (error) {
        console.error('获取症状列表失败:', error)
        this.error = '获取症状列表失败，请稍后重试'
      } finally {
        this.loading = false
      }
    },
    
    async fetchActions() {
      this.loading = true
      this.error = null
      
      try {
        const response = await axios.get('/api/actions')
        
        if (response.data.code === 200) {
          this.actions = response.data.data.actions
        }
      } catch (error) {
        console.error('获取动作列表失败:', error)
        this.error = '获取动作列表失败，请稍后重试'
      } finally {
        this.loading = false
      }
    },
    
    async fetchSymptomDetail(symptomId) {
      this.loading = true
      this.error = null
      
      try {
        const response = await axios.get(`/api/symptoms/${symptomId}`)
        
        if (response.data.code === 200) {
          return { success: true, data: response.data.data }
        } else {
          return { success: false, message: response.data.message }
        }
      } catch (error) {
        console.error('获取症状详情失败:', error)
        this.error = '获取症状详情失败，请稍后重试'
        return { success: false, message: '获取症状详情失败，请稍后重试' }
      } finally {
        this.loading = false
      }
    },
    
    async fetchActionDetail(actionId) {
      this.loading = true
      this.error = null
      
      try {
        const response = await axios.get(`/api/actions/${actionId}`)
        
        if (response.data.code === 200) {
          return { success: true, data: response.data.data }
        } else {
          return { success: false, message: response.data.message }
        }
      } catch (error) {
        console.error('获取动作详情失败:', error)
        this.error = '获取动作详情失败，请稍后重试'
        return { success: false, message: '获取动作详情失败，请稍后重试' }
      } finally {
        this.loading = false
      }
    }
  }
})

// 心理健康测评状态管理
export const useMentalStore = defineStore('mental', {
  state: () => ({
    assessments: [],
    latestAssessment: null,
    questions: [],
    loading: false,
    error: null
  }),
  
  actions: {
    async fetchQuestions() {
      this.loading = true
      this.error = null
      
      try {
        const response = await axios.get('/api/mental/questions')
        
        if (response.data.code === 200) {
          this.questions = response.data.data.questions
        }
      } catch (error) {
        console.error('获取测评问题失败:', error)
        this.error = '获取测评问题失败，请稍后重试'
      } finally {
        this.loading = false
      }
    },
    
    async submitAssessment(answers) {
      this.loading = true
      this.error = null
      
      try {
        const response = await axios.post('/api/mental/test', { answers })
        
        if (response.data.code === 200) {
          // 重新获取测评记录
          await this.fetchAssessments()
          await this.fetchLatestAssessment()
          return { success: true, data: response.data.data }
        } else {
          return { success: false, message: response.data.message }
        }
      } catch (error) {
        console.error('提交测评失败:', error)
        this.error = '提交测评失败，请稍后重试'
        return { success: false, message: '提交测评失败，请稍后重试' }
      } finally {
        this.loading = false
      }
    },
    
    async fetchAssessments() {
      this.loading = true
      this.error = null
      
      try {
        const response = await axios.get('/api/mental/tests')
        
        if (response.data.code === 200) {
          this.assessments = response.data.data.assessments
        }
      } catch (error) {
        console.error('获取测评记录失败:', error)
        this.error = '获取测评记录失败，请稍后重试'
      } finally {
        this.loading = false
      }
    },
    
    async fetchLatestAssessment() {
      this.loading = true
      this.error = null
      
      try {
        const response = await axios.get('/api/mental/tests/latest')
        
        if (response.data.code === 200) {
          this.latestAssessment = response.data.data
        }
      } catch (error) {
        console.error('获取最新测评结果失败:', error)
        this.error = '获取最新测评结果失败，请稍后重试'
      } finally {
        this.loading = false
      }
    }
  }
})

// 用户状态管理
export const useUserStore = defineStore('user', {
  state: () => ({
    profile: null,
    statistics: null,
    dashboard: null,
    loading: false,
    error: null
  }),
  
  actions: {
    async fetchProfile() {
      this.loading = true
      this.error = null
      
      try {
        const response = await axios.get('/api/user/profile')
        
        if (response.data.code === 200) {
          this.profile = response.data.data
        }
      } catch (error) {
        console.error('获取个人资料失败:', error)
        this.error = '获取个人资料失败，请稍后重试'
      } finally {
        this.loading = false
      }
    },
    
    async fetchStatistics() {
      this.loading = true
      this.error = null
      
      try {
        const response = await axios.get('/api/user/statistics')
        
        if (response.data.code === 200) {
          this.statistics = response.data.data
        }
      } catch (error) {
        console.error('获取统计数据失败:', error)
        this.error = '获取统计数据失败，请稍后重试'
      } finally {
        this.loading = false
      }
    },
    
    async fetchDashboard() {
      this.loading = true
      this.error = null
      
      try {
        const response = await axios.get('/api/user/dashboard')
        
        if (response.data.code === 200) {
          this.dashboard = response.data.data
        }
      } catch (error) {
        console.error('获取仪表盘数据失败:', error)
        this.error = '获取仪表盘数据失败，请稍后重试'
      } finally {
        this.loading = false
      }
    },
    
    async updateProfile(profileData) {
      this.loading = true
      this.error = null
      
      try {
        const response = await axios.put('/api/user/profile', profileData)
        
        if (response.data.code === 200) {
          // 重新获取个人资料
          await this.fetchProfile()
          return { success: true, message: response.data.message }
        } else {
          return { success: false, message: response.data.message }
        }
      } catch (error) {
        console.error('更新个人资料失败:', error)
        this.error = '更新个人资料失败，请稍后重试'
        return { success: false, message: '更新个人资料失败，请稍后重试' }
      } finally {
        this.loading = false
      }
    }
  }
})