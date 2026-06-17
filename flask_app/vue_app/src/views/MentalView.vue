<template>
  <div class="mental-view">
    <h2 class="page-title">心理健康评估</h2>

    <!-- 测评问卷 -->
    <div class="card mental-card">
      <div class="card-header">
        <span>🧠</span>
        <h3 class="section-title" style="margin-bottom:0">SCL-90 症状自评量表</h3>
        <span class="badge badge-info ml-auto">90题</span>
      </div>

      <div class="card-body">
        <!-- 说明 -->
        <div class="mental-intro">
          <p><strong>测评说明：</strong>请根据过去一周内您的真实感受，选择最符合您情况的选项。</p>
          <p><strong>评分标准：</strong>1 = 没有，2 = 很轻，3 = 中等，4 = 偏重，5 = 严重</p>
        </div>

        <!-- 加载问题 -->
        <div v-if="loadingQuestions" class="loading-container">
          <div class="spinner"></div>
          <p>正在加载测评题目...</p>
        </div>

        <!-- 测评表单 -->
        <form v-else @submit.prevent="handleSubmit" class="assessment-form">
          <div class="questions-list">
            <div
              class="question-item"
              v-for="(question, index) in questions"
              :key="index"
            >
              <div class="question-text">
                <span class="question-num">{{ index + 1 }}.</span>
                <span>{{ question }}</span>
              </div>

              <div class="options-group">
                <label
                  class="option-item"
                  v-for="opt in options"
                  :key="opt.value"
                  :class="{ checked: answers[index] === opt.value }"
                >
                  <input
                    type="radio"
                    :name="`q${index}`"
                    v-model="answers[index]"
                    :value="opt.value"
                    required
                  />
                  <span class="option-label">{{ opt.label }}</span>
                  <span class="option-value">{{ opt.value }}</span>
                </label>
              </div>
            </div>
          </div>

          <!-- 进度条 -->
          <div class="progress-wrap">
            <div class="progress-info">
              <span class="progress-text">已完成 {{ answeredCount }}/90 题</span>
              <span class="progress-percent">{{ Math.round((answeredCount / 90) * 100) }}%</span>
            </div>
            <div class="progress-track">
              <div
                class="progress-fill"
                :style="{ width: (answeredCount / 90) * 100 + '%' }"
              ></div>
            </div>
          </div>

          <!-- 错误提示 -->
          <transition name="fade">
            <div v-if="error" class="alert alert-error">
              <span>⚠️</span> {{ error }}
            </div>
          </transition>

          <button
            type="submit"
            class="btn btn-primary btn-lg submit-btn"
            :disabled="loading || answeredCount < 90"
          >
            <span v-if="loading" class="btn-spinner"></span>
            <span>{{ loading ? '提交中...' : '提交测评' }}</span>
          </button>

          <div v-if="answeredCount < 90" class="tip">
            ⚠️ 请完成全部90道题目后才能提交测评
          </div>
        </form>
      </div>
    </div>

    <!-- 测评结果 -->
    <transition name="fade">
      <div v-if="assessmentResult" class="card result-card">
        <div class="card-header">
          <span>📊</span>
          <h3 class="section-title" style="margin-bottom:0">测评结果</h3>
        </div>
        <div class="card-body">
          <div class="result-header">
            <div class="result-score">
              <div class="score-number">{{ assessmentResult.total_score }}</div>
              <div class="score-label">总评分</div>
            </div>

            <div class="result-detail">
              <div class="result-row">
                <span>严重程度：</span>
                <span class="severity" :style="{ color: getSeverityColor(assessmentResult.total_score) }">
                  {{ assessmentResult.severity_level }}
                </span>
              </div>
              <div class="result-row">
                <span>评估时间：</span>
                <span class="datetime">{{ assessmentResult.assessment_date }}</span>
              </div>
            </div>
          </div>

          <div class="result-progress">
            <div class="progress-label">相对于总分450分：</div>
            <div class="progress-track">
              <div
                class="progress-fill"
                :style="{ width: (assessmentResult.total_score / 450) * 100 + '%' }"
              ></div>
            </div>
            <div class="progress-label" style="font-size:13px;color:var(--text-muted)">
              参考范围：正常(<160) 轻度(160-199) 中度(200-249) 重度(≥250)
            </div>
          </div>

          <div v-if="assessmentResult.recommendation" class="result-advice">
            <h4>💡 专业建议</h4>
            <p>{{ assessmentResult.recommendation }}</p>
          </div>
        </div>
      </div>
    </transition>

    <!-- 测评历史 -->
    <div class="card history-card">
      <div class="card-header">
        <span>📜</span>
        <h3 class="section-title" style="margin-bottom:0">测评历史</h3>
        <span class="badge badge-info ml-auto">共 {{ assessments.length }} 次</span>
      </div>

      <div class="card-body">
        <!-- 加载中 -->
        <div v-if="loadingHistory" class="loading-container">
          <div class="spinner"></div>
          <p>加载历史记录...</p>
        </div>

        <!-- 历史列表 -->
        <div v-else-if="assessments.length > 0" class="history-list">
          <div
            class="history-item"
            v-for="(item, idx) in assessments"
            :key="item.assessment_id"
          >
            <div class="history-main">
              <div class="history-title">
                <span class="history-icon">📝</span>
                <div class="history-info">
                  <div class="history-date">{{ item.assessment_date }}</div>
                  <div class="history-severity" :style="{ color: getSeverityColor(item.total_score) }">
                    {{ item.severity_level }}
                  </div>
                </div>
              </div>
              <div class="history-score">
                <div class="score-badge">{{ item.total_score }}分</div>
              </div>
            </div>
          </div>
        </div>

        <!-- 空状态 -->
        <div v-else class="empty-state">
          <span class="empty-icon">📜</span>
          <span class="empty-title">暂无测评记录</span>
          <p>完成一次测评，开启您的心理健康追踪</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useMentalStore } from '../store/index.js'

export default {
  name: 'MentalView',
  setup() {
    const mentalStore = useMentalStore()

    const loading = ref(false)
    const loadingQuestions = ref(false)
    const loadingHistory = ref(false)
    const error = ref('')

    const questions = ref([])
    const answers = ref([])
    const assessmentResult = ref(null)
    const assessments = ref([])

    const options = [
      { value: 1, label: '没有' },
      { value: 2, label: '很轻' },
      { value: 3, label: '中等' },
      { value: 4, label: '偏重' },
      { value: 5, label: '严重' },
    ]

    const answeredCount = computed(() => answers.value.filter(a => a !== null).length)

    const getSeverityColor = (score) => {
      if (!score) return '#6b7280'
      if (score < 160) return '#10b981'
      if (score < 200) return '#f59e0b'
      return '#ef4444'
    }

    const loadQuestions = async () => {
      loadingQuestions.value = true
      error.value = ''
      try {
        await mentalStore.fetchQuestions()
        questions.value = mentalStore.questions
        answers.value = new Array(questions.value.length).fill(null)
      } catch (err) {
        error.value = '加载测评题目失败'
      } finally {
        loadingQuestions.value = false
      }
    }

    const loadHistory = async () => {
      loadingHistory.value = true
      try {
        await mentalStore.fetchAssessments()
        assessments.value = mentalStore.assessments
      } catch (err) {
        console.error('加载历史失败:', err)
      } finally {
        loadingHistory.value = false
      }
    }

    const handleSubmit = async () => {
      if (answeredCount.value < 90) {
        error.value = `请先完成全部90道题目（当前已完成${answeredCount.value}题）`
        return
      }
      loading.value = true
      error.value = ''
      try {
        const result = await mentalStore.submitAssessment(answers.value)
        if (result.success) {
          assessmentResult.value = result.data
          await loadHistory()
          answers.value = new Array(questions.value.length).fill(null)
          window.scrollTo({ top: 0, behavior: 'smooth' })
        } else {
          error.value = result.message
        }
      } catch (err) {
        error.value = '提交测评失败'
      } finally {
        loading.value = false
      }
    }

    onMounted(() => {
      loadQuestions()
      loadHistory()
    })

    return {
      loading, loadingQuestions, loadingHistory, error,
      questions, answers, options, assessmentResult, assessments,
      answeredCount,
      getSeverityColor,
      handleSubmit
    }
  }
}
</script>

<style scoped>
.mental-view {
  padding-bottom: 40px;
}

.mental-intro {
  background: #eff6ff;
  border-left: 4px solid #3b82f6;
  padding: 12px 14px;
  border-radius: var(--radius-lg);
  margin-bottom: 24px;
  font-size: 13px;
  color: var(--color-info);
  line-height: 1.6;
}

.mental-intro p strong {
  font-weight: 600;
}

.questions-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 24px;
}

.question-item {
  padding: 16px;
  background: white;
  border-radius: var(--radius-lg);
  border: 1px solid var(--border-color);
  transition: box-shadow var(--transition-fast);
}

.question-item:hover {
  box-shadow: var(--shadow-sm);
}

.question-text {
  display: flex;
  gap: 10px;
  margin-bottom: 12px;
  line-height: 1.6;
  font-size: 14px;
}

.question-num {
  font-weight: 700;
  color: var(--color-info);
  background: #eff6ff;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  flex-shrink: 0;
}

.options-group {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 6px;
}

.option-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 10px;
  background: var(--color-gray-50);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all var(--transition-fast);
  user-select: none;
}

.option-item:hover {
  background: #f0fdf4;
  border-color: var(--color-primary-300);
}

.option-item.checked {
  background: var(--color-primary-50);
  border-color: var(--color-primary-400);
  box-shadow: 0 0 0 2px rgba(16, 185, 129, 0.1);
}

.option-item input {
  appearance: none;
  margin: 0;
}

.option-label {
  font-size: 12px;
  color: var(--text-secondary);
  font-weight: 500;
}

.option-value {
  font-size: 11px;
  background: var(--color-gray-200);
  color: var(--text-primary);
  width: 18px;
  height: 18px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
}

.option-item.checked .option-value {
  background: var(--color-primary-500);
  color: white;
}

/* 进度条 */
.progress-wrap {
  margin-bottom: 16px;
}

.progress-info {
  display: flex;
  justify-content: space-between;
  margin-bottom: 6px;
  font-size: 13px;
  color: var(--text-secondary);
}

.progress-track {
  height: 8px;
  background: var(--color-gray-200);
  border-radius: 999px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--color-primary-400), var(--color-primary-600));
  transition: width 0.3s ease;
}

.submit-btn {
  width: 100%;
  position: relative;
}

.tip {
  text-align: center;
  margin-top: 12px;
  font-size: 13px;
  color: var(--text-muted);
}

/* 结果卡片 */
.result-header {
  display: flex;
  align-items: center;
  gap: 24px;
  margin-bottom: 20px;
}

.result-score {
  text-align: center;
  background: white;
  border-radius: var(--radius-xl);
  padding: 20px 16px;
  min-width: 120px;
  box-shadow: var(--shadow-md);
}

.score-number {
  font-size: 32px;
  font-weight: 800;
  color: var(--color-primary-700);
  margin-bottom: 4px;
}

.score-label {
  font-size: 13px;
  color: var(--text-muted);
}

.result-detail {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.result-row {
  display: flex;
  justify-content: space-between;
  padding: 8px 0;
  border-bottom: 1px solid var(--border-color);
  font-size: 14px;
}

.result-row:last-child {
  border-bottom: none;
}

.severity {
  font-weight: 700;
  font-size: 15px;
}

.datetime {
  color: var(--text-secondary);
  font-size: 13px;
}

.result-progress {
  margin-bottom: 16px;
}

.result-advice {
  background: #eff6ff;
  border-radius: var(--radius-lg);
  padding: 16px;
  border-left: 4px solid var(--color-info);
}

.result-advice h4 {
  font-size: 14px;
  font-weight: 700;
  color: var(--color-info);
  margin-bottom: 8px;
}

.result-advice p {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.6;
}

/* 历史卡片 */
.history-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.history-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  background: var(--color-gray-50);
  border-radius: var(--radius-lg);
  border: 1px solid var(--border-color);
  transition: all var(--transition-fast);
}

.history-item:hover {
  background: white;
  border-color: var(--color-primary-200);
}

.history-main {
  display: flex;
  align-items: center;
  gap: 12px;
}

.history-icon {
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

.history-info {
  display: flex;
  flex-direction: column;
}

.history-date {
  font-size: 13px;
  color: var(--text-secondary);
}

.history-severity {
  font-size: 12px;
  font-weight: 600;
  margin-top: 2px;
}

.score-badge {
  font-size: 15px;
  font-weight: 800;
  color: var(--color-primary-700);
  background: var(--color-primary-50);
  padding: 6px 10px;
  border-radius: 999px;
  min-width: 60px;
  text-align: center;
}

/* 响应式 */
@media (max-width: 768px) {
  .options-group {
    grid-template-columns: repeat(2, 1fr);
  }

  .result-header {
    flex-direction: column;
    gap: 16px;
  }
}
</style>
