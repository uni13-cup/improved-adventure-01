<template>
  <div class="dashboard">
    <!-- 加载状态 -->
    <div v-if="loading" class="loading-container">
      <div class="spinner"></div>
      <p>正在加载数据...</p>
    </div>

    <!-- 错误状态 -->
    <div v-else-if="error" class="alert alert-error">
      <span>⚠️</span> {{ error }}
    </div>

    <!-- 仪表盘内容 -->
    <template v-else>
      <!-- 欢迎横幅 -->
      <div class="welcome-banner">
        <div class="welcome-main">
          <div class="welcome-avatar">{{ userInitial }}</div>
          <div class="welcome-text">
            <h2 class="welcome-title">早上好，{{ username }} 👋</h2>
            <p class="welcome-date">{{ todayDate }} · 保持健康，享受生活</p>
          </div>
        </div>
        <div class="welcome-tag">
          <span class="tag-dot"></span>
          健康状态监测中
        </div>
      </div>

      <!-- 统计概览卡片 -->
      <div class="stats-grid">
        <div
          class="stat-card"
          v-for="stat in statsData"
          :key="stat.key"
          :style="{ '--card-color': stat.color }"
        >
          <div class="stat-card-inner">
            <div class="stat-icon-wrap" :style="{ background: stat.bg }">
              <span class="stat-icon">{{ stat.icon }}</span>
            </div>
            <div class="stat-info">
              <div class="stat-value" :style="{ color: stat.color }">{{ stat.value }}</div>
              <div class="stat-label">{{ stat.label }}</div>
            </div>
          </div>
          <div class="stat-trend" v-if="stat.trend">
            <span class="trend-up">↑</span> {{ stat.trend }}
          </div>
        </div>
      </div>

      <!-- 主要内容区 -->
      <div class="dashboard-grid">
        <!-- 最新健康记录 -->
        <div class="card health-record-card" v-if="latestHealthRecord">
          <div class="card-header">
            <span class="section-icon">📊</span>
            <h3 class="section-title" style="margin-bottom:0">最新体态分析</h3>
            <span class="badge badge-success ml-auto">最新</span>
          </div>
          <div class="card-body">
            <div class="record-meta">
              <span class="record-date">🕐 {{ latestHealthRecord.analysis_time }}</span>
              <span class="record-score-badge">总分 {{ latestHealthRecord.overall_score }}</span>
            </div>

            <!-- 评分条 -->
            <div class="score-bars">
              <div class="score-bar-item" v-for="score in scoreItems" :key="score.key">
                <div class="score-bar-header">
                  <span>{{ score.label }}</span>
                  <span class="score-num" :style="{ color: getScoreColor(score.value) }">
                    {{ score.value }}
                  </span>
                </div>
                <div class="score-bar-track">
                  <div
                    class="score-bar-fill"
                    :style="{
                      width: score.value + '%',
                      background: getScoreGradient(score.value)
                    }"
                  ></div>
                </div>
              </div>
            </div>

            <div v-if="latestHealthRecord.recommendations" class="record-tip">
              <span class="tip-icon">💡</span>
              <p>{{ latestHealthRecord.recommendations }}</p>
            </div>
          </div>
        </div>

        <!-- 无健康记录时 -->
        <div class="card" v-else>
          <div class="card-body">
            <div class="empty-state">
              <span class="empty-icon">📊</span>
              <span class="empty-title">暂无体态分析记录</span>
              <p>完成一次体态分析，查看您的健康评分</p>
              <router-link to="/health" class="btn btn-primary btn-sm mt-4">开始分析</router-link>
            </div>
          </div>
        </div>

        <!-- 右侧：心理健康 + 快捷操作 -->
        <div class="dashboard-side">
          <!-- 心理健康卡片 -->
          <div class="card mental-card" v-if="latestMentalAssessment">
            <div class="card-header">
              <span class="section-icon">🧠</span>
              <h3 class="section-title" style="margin-bottom:0">心理健康状态</h3>
            </div>
            <div class="card-body">
              <div class="mental-score-display">
                <div class="mental-ring">
                  <svg viewBox="0 0 80 80" width="80" height="80">
                    <circle cx="40" cy="40" r="34" fill="none" stroke="#e5e7eb" stroke-width="8"/>
                    <circle
                      cx="40" cy="40" r="34"
                      fill="none"
                      :stroke="getMentalColor(latestMentalAssessment.total_score)"
                      stroke-width="8"
                      stroke-linecap="round"
                      :stroke-dasharray="`${(latestMentalAssessment.total_score / 450) * 213.6} 213.6`"
                      transform="rotate(-90 40 40)"
                    />
                  </svg>
                  <div class="mental-score-num">{{ latestMentalAssessment.total_score }}</div>
                </div>
                <div class="mental-info">
                  <div class="mental-level" :style="{ color: getMentalColor(latestMentalAssessment.total_score) }">
                    {{ latestMentalAssessment.severity_level }}
                  </div>
                  <div class="mental-date">{{ latestMentalAssessment.assessment_date }}</div>
                  <div v-if="latestMentalAssessment.recommendation" class="mental-rec">
                    {{ latestMentalAssessment.recommendation }}
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="card" v-else>
            <div class="card-body">
              <div class="empty-state">
                <span class="empty-icon">🧠</span>
                <span class="empty-title">暂无心理评估记录</span>
                <router-link to="/mental" class="btn btn-primary btn-sm">立即评估</router-link>
              </div>
            </div>
          </div>

          <!-- 快捷操作 -->
          <div class="quick-actions-panel">
            <h3 class="section-title">快捷入口</h3>
            <div class="quick-grid">
              <router-link
                v-for="action in quickActions"
                :key="action.path"
                :to="action.path"
                class="quick-item"
                :style="{ '--item-color': action.color, '--item-bg': action.bg }"
              >
                <span class="quick-icon">{{ action.icon }}</span>
                <span class="quick-label">{{ action.label }}</span>
              </router-link>
            </div>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useUserStore, useHealthStore, useMentalStore, useAuthStore } from '../store/index.js'

export default {
  name: 'DashboardView',
  setup() {
    const userStore = useUserStore()
    const healthStore = useHealthStore()
    const mentalStore = useMentalStore()
    const authStore = useAuthStore()

    const loading = ref(true)
    const error = ref('')
    const todayDate = ref('')

    const username = computed(() => authStore.currentUser?.username || '用户')
    const userInitial = computed(() => username.value.charAt(0).toUpperCase())

    const latestHealthRecord = computed(() => healthStore.latestRecord)
    const latestMentalAssessment = computed(() => mentalStore.latestAssessment)
    const favoriteCount = computed(() => userStore.dashboard?.favorite_count || 0)
    const latestHealthScore = computed(() => healthStore.latestRecord?.overall_score ?? '—')
    const latestMentalScore = computed(() => mentalStore.latestAssessment?.total_score ?? '—')

    // 统计卡片数据
    const statsData = computed(() => [
      {
        key: 'health',
        icon: '💪', label: '最新健康评分', value: latestHealthScore.value,
        color: '#10b981', bg: '#ecfdf5', trend: '体态分析'
      },
      {
        key: 'mental',
        icon: '🧠', label: '心理健康评分', value: latestMentalScore.value,
        color: '#3b82f6', bg: '#eff6ff', trend: 'SCL-90量表'
      },
      {
        key: 'favorites',
        icon: '⭐', label: '收藏动作', value: favoriteCount.value,
        color: '#f59e0b', bg: '#fffbeb', trend: '个动作'
      },
    ])

    // 健康评分详细
    const scoreItems = computed(() => {
      const r = latestHealthRecord.value
      if (!r) return []
      return [
        { key: 'spine',     label: '脊柱评分',   value: r.spine_score ?? 0 },
        { key: 'joint',     label: '关节评分',   value: r.joint_score ?? 0 },
        { key: 'alignment', label: '对齐评分',   value: r.alignment_score ?? 0 },
        { key: 'balance',   label: '平衡评分',   value: r.balance_score ?? 0 },
      ]
    })

    const quickActions = [
      { path: '/health',   icon: '📊', label: '体态分析', color: '#10b981', bg: '#ecfdf5' },
      { path: '/symptoms', icon: '🔍', label: '症状查询', color: '#3b82f6', bg: '#eff6ff' },
      { path: '/mental',   icon: '🧠', label: '心理健康', color: '#8b5cf6', bg: '#f5f3ff' },
      { path: '/user',     icon: '👤', label: '个人中心', color: '#f59e0b', bg: '#fffbeb' },
    ]

    const getScoreColor = (val) => {
      if (val >= 80) return '#10b981'
      if (val >= 60) return '#f59e0b'
      return '#ef4444'
    }

    const getScoreGradient = (val) => {
      if (val >= 80) return 'linear-gradient(90deg, #6ee7b7, #10b981)'
      if (val >= 60) return 'linear-gradient(90deg, #fcd34d, #f59e0b)'
      return 'linear-gradient(90deg, #fca5a5, #ef4444)'
    }

    const getMentalColor = (score) => {
      if (!score) return '#6b7280'
      if (score < 160) return '#10b981'
      if (score < 200) return '#f59e0b'
      return '#ef4444'
    }

    const initDashboard = async () => {
      loading.value = true
      error.value = ''
      try {
        const now = new Date()
        todayDate.value = now.toLocaleDateString('zh-CN', {
          year: 'numeric', month: 'long', day: 'numeric', weekday: 'long'
        })
        await Promise.all([
          userStore.fetchDashboard(),
          healthStore.fetchLatestHealthRecord(),
          mentalStore.fetchLatestAssessment()
        ])
      } catch (err) {
        error.value = '数据加载失败，请刷新重试'
      } finally {
        loading.value = false
      }
    }

    onMounted(initDashboard)

    return {
      loading, error, todayDate, username, userInitial,
      latestHealthRecord, latestMentalAssessment,
      statsData, scoreItems, quickActions,
      getScoreColor, getScoreGradient, getMentalColor
    }
  }
}
</script>

<style scoped>
.dashboard {
  padding-bottom: 40px;
}

/* 欢迎横幅 */
.welcome-banner {
  background: var(--bg-nav);
  border-radius: var(--radius-2xl);
  padding: 28px 32px;
  margin-bottom: 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  box-shadow: var(--shadow-glow);
  position: relative;
  overflow: hidden;
}

.welcome-banner::after {
  content: '☯';
  position: absolute;
  right: 32px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 120px;
  opacity: 0.05;
  line-height: 1;
  pointer-events: none;
}

.welcome-main {
  display: flex;
  align-items: center;
  gap: 16px;
  z-index: 1;
}

.welcome-avatar {
  width: 52px;
  height: 52px;
  border-radius: 50%;
  background: rgba(255,255,255,0.2);
  border: 2px solid rgba(255,255,255,0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
  font-weight: 700;
  color: white;
  flex-shrink: 0;
}

.welcome-title {
  font-size: 20px;
  font-weight: 700;
  color: white;
  margin-bottom: 4px;
}

.welcome-date {
  font-size: 13px;
  color: rgba(255,255,255,0.65);
}

.welcome-tag {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  background: rgba(255,255,255,0.12);
  border: 1px solid rgba(255,255,255,0.2);
  border-radius: 999px;
  font-size: 13px;
  color: rgba(255,255,255,0.85);
  white-space: nowrap;
  z-index: 1;
}

.tag-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #6ee7b7;
  box-shadow: 0 0 6px #6ee7b7;
  animation: pulse-dot 2s infinite;
}

@keyframes pulse-dot {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

/* 统计网格 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  background: white;
  border-radius: var(--radius-xl);
  padding: 20px;
  box-shadow: var(--shadow-md);
  border: 1px solid var(--border-color);
  transition: transform var(--transition-base), box-shadow var(--transition-base);
}

.stat-card:hover {
  transform: translateY(-3px);
  box-shadow: var(--shadow-lg);
}

.stat-card-inner {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 8px;
}

.stat-icon-wrap {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-icon {
  font-size: 22px;
  line-height: 1;
}

.stat-value {
  font-size: 26px;
  font-weight: 800;
  line-height: 1;
  margin-bottom: 3px;
}

.stat-label {
  font-size: 12px;
  color: var(--text-secondary);
}

.stat-trend {
  font-size: 11px;
  color: var(--text-muted);
  border-top: 1px solid var(--border-color);
  padding-top: 8px;
}

.trend-up {
  color: var(--color-success);
}

/* 主网格 */
.dashboard-grid {
  display: grid;
  grid-template-columns: 1fr 420px;
  gap: 20px;
}

/* 健康记录卡片 */
.record-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid var(--border-color);
}

.record-date {
  font-size: 13px;
  color: var(--text-secondary);
}

.record-score-badge {
  font-size: 13px;
  font-weight: 700;
  color: var(--color-primary-700);
  background: var(--color-primary-50);
  padding: 4px 12px;
  border-radius: 999px;
}

/* 评分条 */
.score-bars {
  display: flex;
  flex-direction: column;
  gap: 14px;
  margin-bottom: 16px;
}

.score-bar-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 6px;
  font-size: 13px;
  color: var(--text-secondary);
}

.score-num {
  font-weight: 700;
  font-size: 14px;
}

.score-bar-track {
  height: 8px;
  background: var(--color-gray-100);
  border-radius: 999px;
  overflow: hidden;
}

.score-bar-fill {
  height: 100%;
  border-radius: 999px;
  transition: width 1s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.record-tip {
  display: flex;
  gap: 10px;
  padding: 12px 14px;
  background: var(--color-primary-50);
  border-radius: var(--radius-lg);
  border-left: 3px solid var(--color-primary-400);
}

.tip-icon {
  font-size: 16px;
  flex-shrink: 0;
}

.record-tip p {
  font-size: 13px;
  color: var(--color-primary-800);
  line-height: 1.5;
}

/* 右侧 */
.dashboard-side {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* 心理健康卡片 */
.mental-score-display {
  display: flex;
  align-items: center;
  gap: 20px;
}

.mental-ring {
  position: relative;
  width: 80px;
  height: 80px;
  flex-shrink: 0;
}

.mental-score-num {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  font-weight: 800;
  color: var(--text-primary);
}

.mental-level {
  font-size: 16px;
  font-weight: 700;
  margin-bottom: 4px;
}

.mental-date {
  font-size: 12px;
  color: var(--text-muted);
  margin-bottom: 6px;
}

.mental-rec {
  font-size: 12px;
  color: var(--text-secondary);
  line-height: 1.5;
}

/* 快捷操作 */
.quick-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 10px;
}

.quick-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 16px 12px;
  background: var(--item-bg, #f0fdf4);
  border-radius: var(--radius-xl);
  text-decoration: none;
  color: var(--item-color, #10b981);
  font-size: 13px;
  font-weight: 600;
  border: 1px solid transparent;
  transition: all var(--transition-base);
}

.quick-item:hover {
  transform: translateY(-3px);
  box-shadow: var(--shadow-md);
  border-color: var(--item-color);
}

.quick-icon {
  font-size: 24px;
  line-height: 1;
}

/* 工具类 */
.ml-auto { margin-left: auto; }
.mt-4 { margin-top: 16px; }

/* 响应式 */
@media (max-width: 1200px) {
  .dashboard-grid {
    grid-template-columns: 1fr;
  }

  .dashboard-side {
    display: grid;
    grid-template-columns: 1fr 1fr;
  }
}

@media (max-width: 768px) {
  .welcome-banner {
    padding: 20px;
    flex-direction: column;
    align-items: flex-start;
  }

  .welcome-banner::after { display: none; }

  .stats-grid {
    grid-template-columns: 1fr;
  }

  .dashboard-side {
    grid-template-columns: 1fr;
  }

  .quick-grid {
    grid-template-columns: repeat(4, 1fr);
  }

  .quick-item {
    padding: 12px 8px;
    font-size: 11px;
  }
}
</style>
