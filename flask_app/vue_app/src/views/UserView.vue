<template>
  <div class="user-view">
    <h2 class="page-title">个人中心</h2>

    <div class="user-layout">
      <!-- 左列 -->
      <div class="user-left">
        <!-- 个人资料卡片 -->
        <div class="card profile-card">
          <div class="profile-hero">
            <div class="profile-avatar-lg">{{ userInitial }}</div>
            <div class="profile-hero-info">
              <h3 class="profile-username">{{ userStore.profile?.username || '—' }}</h3>
              <p class="profile-email">{{ userStore.profile?.email || '未设置邮箱' }}</p>
              <span class="badge badge-success">健康用户</span>
            </div>
          </div>

          <div class="profile-meta">
            <div class="meta-item">
              <span class="meta-icon">📅</span>
              <div>
                <div class="meta-label">注册时间</div>
                <div class="meta-value">{{ formatDate(userStore.profile?.created_at) }}</div>
              </div>
            </div>
            <div class="meta-item">
              <span class="meta-icon">🕐</span>
              <div>
                <div class="meta-label">最后登录</div>
                <div class="meta-value">{{ formatDate(userStore.profile?.last_login) || '今天' }}</div>
              </div>
            </div>
          </div>

          <div class="profile-actions">
            <button @click="toggleEdit" class="btn btn-primary" style="flex:1">
              {{ isEditing ? '取消编辑' : '✏️ 编辑资料' }}
            </button>
          </div>

          <!-- 编辑表单 -->
          <transition name="slide-down">
            <div v-if="isEditing" class="edit-panel">
              <div class="divider"></div>
              <h4 class="edit-title">编辑个人资料</h4>

              <div class="form-group">
                <label class="form-label">邮箱</label>
                <input class="form-input" type="email" v-model="editForm.email" placeholder="请输入邮箱" />
              </div>

              <div class="form-group">
                <label class="form-label">新密码（留空则不修改）</label>
                <div class="input-wrap">
                  <input
                    class="form-input"
                    :type="showPwd ? 'text' : 'password'"
                    v-model="editForm.password"
                    placeholder="至少6位新密码"
                  />
                  <button type="button" class="pwd-toggle" @click="showPwd = !showPwd">
                    {{ showPwd ? '🙈' : '👁' }}
                  </button>
                </div>
              </div>

              <transition name="fade">
                <div v-if="editMsg" class="alert" :class="editSuccess ? 'alert-success' : 'alert-error'">
                  {{ editMsg }}
                </div>
              </transition>

              <div class="edit-actions">
                <button @click="updateProfile" class="btn btn-primary" :disabled="saving">
                  {{ saving ? '保存中...' : '保存' }}
                </button>
                <button @click="toggleEdit" class="btn btn-secondary">取消</button>
              </div>
            </div>
          </transition>
        </div>
      </div>

      <!-- 右列 -->
      <div class="user-right">
        <!-- 健康统计 -->
        <div class="card">
          <div class="card-header">
            <span>📈</span>
            <h3 class="section-title" style="margin-bottom:0">健康数据统计</h3>
          </div>
          <div class="card-body">
            <div v-if="userStore.loading" class="loading-container" style="padding: 24px">
              <div class="spinner"></div>
            </div>
            <div v-else-if="userStore.statistics" class="stats-cards">
              <div
                class="stat-mini"
                v-for="stat in statsDisplay"
                :key="stat.key"
                :style="{ '--c': stat.color, '--bg': stat.bg }"
              >
                <span class="stat-mini-icon">{{ stat.icon }}</span>
                <div class="stat-mini-val" :style="{ color: stat.color }">{{ stat.value }}</div>
                <div class="stat-mini-label">{{ stat.label }}</div>
              </div>
            </div>
            <div v-else class="empty-state" style="padding: 24px 0">
              <span class="empty-icon">📊</span>
              <span class="empty-title">暂无统计数据</span>
            </div>
          </div>
        </div>

        <!-- 我的收藏 -->
        <div class="card favorites-card">
          <div class="card-header">
            <span>⭐</span>
            <h3 class="section-title" style="margin-bottom:0">我的收藏动作</h3>
            <span class="badge badge-info ml-auto">共 {{ favorites.length }} 个</span>
          </div>
          <div class="card-body">
            <!-- 搜索栏 -->
            <div class="favorites-search">
              <div class="search-wrap">
                <span class="search-icon">🔍</span>
                <input
                  class="form-input search-input"
                  type="text"
                  v-model="searchQuery"
                  placeholder="搜索收藏动作..."
                />
              </div>
            </div>

            <div v-if="loadingFavorites" class="loading-container" style="padding: 24px">
              <div class="spinner"></div>
            </div>

            <div v-else-if="filteredFavorites.length > 0" class="favorites-list">
              <div
                class="fav-item"
                v-for="fav in filteredFavorites"
                :key="fav.favorite_id"
                @click="openActionDetail(fav.action_id)"
              >
                <div class="fav-icon">☯</div>
                <div class="fav-info">
                  <div class="fav-name">{{ fav.action_name }}</div>
                  <div class="fav-time">收藏于 {{ formatDate(fav.added_at) }}</div>
                </div>
                <button
                  class="fav-remove-btn"
                  @click.stop="removeFavorite(fav.favorite_id)"
                  title="取消收藏"
                >✕</button>
              </div>
            </div>

            <div v-else class="empty-state" style="padding: 24px 0">
              <span class="empty-icon">⭐</span>
              <span class="empty-title">暂无收藏动作</span>
              <p>去症状查询页面收藏感兴趣的太极动作</p>
              <router-link to="/symptoms" class="btn btn-primary btn-sm" style="margin-top:12px">
                浏览动作
              </router-link>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 动作详情弹窗 -->
    <transition name="modal-fade">
      <div v-if="showActionModal" class="modal-overlay" @click.self="closeActionDetail">
        <div class="modal-content action-detail-modal">
          <div class="modal-header">
            <h3>{{ actionDetail?.action_name }}</h3>
            <button class="modal-close" @click="closeActionDetail">✕</button>
          </div>
          <div class="modal-body">
            <!-- 基本信息 -->
            <div class="detail-section" v-if="actionDetail?.description">
              <h4>动作简介</h4>
              <p>{{ actionDetail.description }}</p>
            </div>

            <div class="detail-row" v-if="actionDetail?.difficulty">
              <span class="detail-label">难度：</span>
              <span class="detail-value difficulty-badge" :class="'diff-' + actionDetail.difficulty">{{ actionDetail.difficulty }}</span>
            </div>

            <div class="detail-section" v-if="actionDetail?.benefit">
              <h4>功效</h4>
              <p>{{ actionDetail.benefit }}</p>
            </div>

            <!-- 教学步骤 -->
            <div class="detail-section" v-if="actionDetail?.teaching_steps">
              <h4>教学步骤</h4>
              <div class="steps-list">
                <div 
                  class="step-item" 
                  v-for="(step, idx) in parseSteps(actionDetail.teaching_steps)" 
                  :key="idx"
                >
                  <div class="step-number">{{ idx + 1 }}</div>
                  <div class="step-content">
                    <div class="step-title">{{ step.title || '步骤 ' + (idx + 1) }}</div>
                    <div class="step-desc" v-if="step.description">{{ step.description }}</div>
                    <img 
                      v-if="step.image" 
                      :src="step.image" 
                      :alt="step.title" 
                      class="step-image"
                      @error="handleImageError"
                    />
                  </div>
                </div>
              </div>
            </div>

            <!-- 无教学步骤时的提示 -->
            <div v-if="!actionDetail?.teaching_steps" class="empty-detail-tip">
              <p>暂无详细步骤</p>
            </div>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useUserStore, useAuthStore } from '../store/index.js'
import axios from 'axios'

export default {
  name: 'UserView',
  setup() {
    const userStore = useUserStore()
    const authStore = useAuthStore()

    const isEditing = ref(false)
    const saving = ref(false)
    const editMsg = ref('')
    const editSuccess = ref(false)
    const showPwd = ref(false)
    const editForm = ref({ email: '', password: '' })

    const favorites = ref([])
    const loadingFavorites = ref(false)
    const searchQuery = ref('')

    const userInitial = computed(() =>
      (authStore.currentUser?.username || userStore.profile?.username || 'U').charAt(0).toUpperCase()
    )

    // 统计卡片
    const statsDisplay = computed(() => {
      const s = userStore.statistics
      if (!s) return []
      return [
        { key: 'health',  icon: '💪', label: '体态分析次数',   value: s.health?.total_records ?? 0,       color: '#10b981', bg: '#ecfdf5' },
        { key: 'mental',  icon: '🧠', label: '心理评估次数',   value: s.mental?.total_assessments ?? 0,   color: '#3b82f6', bg: '#eff6ff' },
        { key: 'best',    icon: '🏆', label: '最高健康评分',   value: s.health?.highest_score ?? '—',    color: '#f59e0b', bg: '#fffbeb' },
        { key: 'avg',     icon: '📊', label: '平均健康评分',   value: s.health?.average_score ? Math.round(s.health.average_score) : '—', color: '#8b5cf6', bg: '#f5f3ff' },
      ]
    })

    const filteredFavorites = computed(() => {
      if (!searchQuery.value) return favorites.value
      const q = searchQuery.value.toLowerCase()
      return favorites.value.filter(f => f.action_name?.toLowerCase().includes(q))
    })

    const formatDate = (dateStr) => {
      if (!dateStr) return '—'
      try {
        return new Date(dateStr).toLocaleDateString('zh-CN', {
          year: 'numeric', month: 'short', day: 'numeric'
        })
      } catch {
        return dateStr
      }
    }

    const toggleEdit = () => {
      if (!isEditing.value && userStore.profile) {
        editForm.value = { email: userStore.profile.email || '', password: '' }
      }
      isEditing.value = !isEditing.value
      editMsg.value = ''
    }

    const updateProfile = async () => {
      saving.value = true
      editMsg.value = ''
      try {
        const payload = {}
        if (editForm.value.email) payload.email = editForm.value.email
        if (editForm.value.password) {
          if (editForm.value.password.length < 6) {
            editMsg.value = '密码长度不能少于 6 位'
            editSuccess.value = false
            return
          }
          payload.password = editForm.value.password
        }
        const result = await userStore.updateProfile(payload)
        if (result.success) {
          editMsg.value = '资料更新成功！'
          editSuccess.value = true
          setTimeout(() => { isEditing.value = false; editMsg.value = '' }, 1500)
        } else {
          editMsg.value = result.message || '更新失败'
          editSuccess.value = false
        }
      } catch {
        editMsg.value = '更新失败，请稍后重试'
        editSuccess.value = false
      } finally {
        saving.value = false
      }
    }

    const loadFavorites = async () => {
      loadingFavorites.value = true
      try {
        const response = await axios.get('/api/user/favorites')
        if (response.data.code === 200) {
          favorites.value = response.data.data.favorites || []
        }
      } catch (err) {
        console.error('加载收藏失败:', err)
      } finally {
        loadingFavorites.value = false
      }
    }

    const removeFavorite = async (favoriteId) => {
      try {
        const response = await axios.delete(`/api/actions/favorite/${favoriteId}`)
        if (response.data.code === 200) {
          favorites.value = favorites.value.filter(f => f.favorite_id !== favoriteId)
        } else {
          console.error('取消收藏失败:', response.data.message)
        }
      } catch (err) {
        console.error('取消收藏请求失败:', err)
      }
    }

    // 动作详情弹窗相关
    const showActionModal = ref(false)
    const actionDetail = ref(null)
    const loadingActionDetail = ref(false)

    const openActionDetail = async (actionId) => {
      if (!actionId) return
      showActionModal.value = true
      actionDetail.value = null
      loadingActionDetail.value = true
      try {
        const response = await axios.get(`/api/actions/${actionId}`)
        if (response.data.code === 200) {
          actionDetail.value = response.data.data
        }
      } catch (err) {
        console.error('获取动作详情失败:', err)
      } finally {
        loadingActionDetail.value = false
      }
    }

    const closeActionDetail = () => {
      showActionModal.value = false
      actionDetail.value = null
    }

    const parseSteps = (stepsStr) => {
      if (!stepsStr) return []
      try {
        const parsed = JSON.parse(stepsStr)
        return Array.isArray(parsed) ? parsed : []
      } catch {
        return []
      }
    }

    const handleImageError = (e) => {
      e.target.style.display = 'none'
    }

    onMounted(async () => {
      await Promise.all([
        userStore.fetchProfile(),
        userStore.fetchStatistics(),
        loadFavorites()
      ])
    })

    return {
      userStore, isEditing, saving, editMsg, editSuccess, showPwd,
      editForm, favorites, loadingFavorites, searchQuery,
      userInitial, statsDisplay, filteredFavorites,
      formatDate, toggleEdit, updateProfile, removeFavorite,
      // 动作详情弹窗
      showActionModal, actionDetail, loadingActionDetail,
      openActionDetail, closeActionDetail, parseSteps, handleImageError
    }
  }
}
</script>

<style scoped>
.user-view {
  padding-bottom: 40px;
}

.user-layout {
  display: grid;
  grid-template-columns: 320px 1fr;
  gap: 20px;
  align-items: flex-start;
}

/* ====== 左列：个人资料 ====== */
.profile-card {
  position: sticky;
  top: 20px;
}

.profile-hero {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 24px 24px 16px;
}

.profile-avatar-lg {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--color-primary-400), var(--color-primary-700));
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 26px;
  font-weight: 800;
  color: white;
  flex-shrink: 0;
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}

.profile-username {
  font-size: 18px;
  font-weight: 700;
  margin-bottom: 4px;
}

.profile-email {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 8px;
  word-break: break-all;
}

.profile-meta {
  padding: 0 24px 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.meta-icon {
  font-size: 18px;
  width: 24px;
  text-align: center;
}

.meta-label {
  font-size: 11px;
  color: var(--text-muted);
  margin-bottom: 1px;
}

.meta-value {
  font-size: 13px;
  color: var(--text-primary);
  font-weight: 500;
}

.profile-actions {
  padding: 0 24px 20px;
  display: flex;
  gap: 10px;
}

/* 编辑面板 */
.edit-panel {
  padding: 0 24px 20px;
}

.edit-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 16px;
}

.input-wrap {
  position: relative;
}

.pwd-toggle {
  position: absolute;
  right: 10px;
  top: 50%;
  transform: translateY(-50%);
  background: none;
  border: none;
  cursor: pointer;
  font-size: 16px;
}

.edit-actions {
  display: flex;
  gap: 10px;
  margin-top: 16px;
}

/* 过渡 */
.slide-down-enter-active,
.slide-down-leave-active {
  transition: all 0.25s ease;
  overflow: hidden;
}

.slide-down-enter-from,
.slide-down-leave-to {
  opacity: 0;
  max-height: 0;
}

.slide-down-enter-to,
.slide-down-leave-from {
  max-height: 500px;
}

/* ====== 右列 ====== */
.user-right {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* 统计 */
.stats-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
}

.stat-mini {
  background: var(--bg, #f0fdf4);
  border-radius: var(--radius-lg);
  padding: 16px 12px;
  text-align: center;
  border: 1px solid rgba(0,0,0,0.05);
  transition: transform var(--transition-base);
}

.stat-mini:hover {
  transform: translateY(-2px);
}

.stat-mini-icon {
  font-size: 22px;
  display: block;
  margin-bottom: 6px;
}

.stat-mini-val {
  font-size: 22px;
  font-weight: 800;
  line-height: 1;
  margin-bottom: 4px;
}

.stat-mini-label {
  font-size: 11px;
  color: var(--text-secondary);
}

/* 收藏 */
.favorites-search {
  margin-bottom: 16px;
}

.search-wrap {
  position: relative;
}

.search-icon {
  position: absolute;
  left: 12px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 14px;
  pointer-events: none;
}

.search-input {
  padding-left: 36px !important;
}

.favorites-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: 320px;
  overflow-y: auto;
}

.fav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 14px;
  background: var(--color-gray-50);
  border-radius: var(--radius-lg);
  border: 1px solid var(--border-color);
  transition: all var(--transition-fast);
  cursor: pointer;
}

.fav-item:hover {
  background: var(--color-primary-50);
  border-color: var(--color-primary-200);
  transform: translateX(3px);
}

.fav-icon {
  font-size: 20px;
  width: 36px;
  height: 36px;
  background: var(--color-primary-100);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.fav-name {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
}

.fav-time {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 2px;
}

.fav-remove-btn {
  margin-left: auto;
  flex-shrink: 0;
  background: none;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  font-size: 12px;
  color: var(--text-muted);
  transition: all var(--transition-fast);
}

.fav-remove-btn:hover {
  background: #fee2e2;
  border-color: #fca5a5;
  color: #ef4444;
}

.ml-auto { margin-left: auto; }

/* ====== 弹窗样式 ====== */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 20px;
}

.modal-content {
  background: white;
  border-radius: var(--radius-xl);
  max-width: 600px;
  width: 100%;
  max-height: 85vh;
  overflow-y: auto;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.2);
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 24px;
  border-bottom: 1px solid var(--border-color);
}

.modal-header h3 {
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--text-primary);
}

.modal-close {
  background: none;
  border: none;
  font-size: 20px;
  color: var(--text-muted);
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 4px;
}

.modal-close:hover {
  background: var(--color-gray-100);
  color: var(--text-primary);
}

.modal-body {
  padding: 24px;
}

.detail-section {
  margin-bottom: 20px;
}

.detail-section h4 {
  font-size: 0.95rem;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 10px;
  padding-bottom: 8px;
  border-bottom: 1px solid var(--color-gray-200);
}

.detail-section p {
  color: var(--text-secondary);
  line-height: 1.6;
}

.detail-row {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
}

.detail-label {
  font-weight: 500;
  color: var(--text-secondary);
}

.difficulty-badge {
  padding: 3px 10px;
  border-radius: 12px;
  font-size: 0.8rem;
  font-weight: 500;
}

.diff-easy {
  background: #d1fae5;
  color: #059669;
}

.diff-medium {
  background: #fef3c7;
  color: #d97706;
}

.diff-hard {
  background: #fee2e2;
  color: #dc2626;
}

.video-container {
  background: #000;
  border-radius: 8px;
  overflow: hidden;
}

.action-video {
  width: 100%;
  max-height: 300px;
  display: block;
}

.steps-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.step-item {
  display: flex;
  gap: 14px;
  padding: 14px;
  background: var(--color-gray-50);
  border-radius: var(--radius-lg);
  border: 1px solid var(--border-color);
}

.step-number {
  flex-shrink: 0;
  width: 28px;
  height: 28px;
  background: var(--color-primary-500);
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  font-size: 0.85rem;
}

.step-content {
  flex: 1;
}

.step-title {
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 6px;
}

.step-desc {
  color: var(--text-secondary);
  line-height: 1.5;
}

.step-image {
  max-width: 100%;
  max-height: 200px;
  border-radius: 6px;
  margin-top: 10px;
  object-fit: contain;
}

.empty-detail-tip {
  text-align: center;
  padding: 30px;
  color: var(--text-muted);
}

.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.25s ease;
}

.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}

/* ====== 响应式 ====== */
@media (max-width: 1024px) {
  .user-layout {
    grid-template-columns: 1fr;
  }

  .profile-card {
    position: static;
  }

  .stats-cards {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 640px) {
  .stats-cards {
    grid-template-columns: repeat(2, 1fr);
  }

  .profile-hero {
    flex-direction: column;
    text-align: center;
  }
}
</style>
