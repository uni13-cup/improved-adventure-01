<template>
  <div class="health-view">
    <h2 class="page-title">健康分析</h2>
    
    <!-- P2-1: 全局免责声明 -->
    <div class="disclaimer-banner">
      <span class="disclaimer-icon">⚕️</span>
      <span>本系统为健康参考工具，<strong>不具备医学诊断能力</strong>。AI分析结果仅供参考，不能替代专业医疗评估。如有持续不适，请咨询专业医生。</span>
    </div>

    <div class="health-layout">
      <!-- 左侧：体态分析 (摄像头) -->
      <div class="health-left">
        <!-- 体态分析卡片 -->
        <div class="card posture-card">
          <div class="card-header">
            <span>📹</span>
            <h3 class="section-title" style="margin-bottom:0">摄像头体态分析</h3>
            <span class="badge badge-info">AI识别</span>
          </div>

          <div class="card-body">
            <!-- 摄像头控制 -->
            <div class="camera-controls">
              <button
                v-if="!cameraActive"
                @click="startCamera"
                class="btn btn-primary"
                :disabled="loadingCamera"
              >
                <span v-if="loadingCamera" class="btn-spinner"></span>
                <span>{{ loadingCamera ? '启动中...' : '📷 启动摄像头' }}</span>
              </button>
              <div v-else class="controls-group">
                <button @click="stopCamera" class="btn btn-danger">
                  🛑 关闭摄像头
                </button>
                <button
                  v-if="isAnalyzing"
                  @click="stopPostureAnalysis"
                  class="btn btn-warning"
                >
                  ⏹ 停止分析
                </button>
                <button
                  v-else-if="!loadingMediaPipe"
                  @click="startPostureAnalysis"
                  class="btn btn-success"
                >
                  🎬 开始分析
                </button>
                <button
                  v-if="!isAnalyzing && poseLandmarks && poseLandmarks.length > 0"
                  @click="captureAndAnalyze"
                  class="btn btn-accent"
                >
                  📸 手动拍照分析
                </button>
              </div>
            </div>

            <!-- 摄像头错误 -->
            <div v-if="cameraError" class="alert alert-error mt-4" v-html="cameraError"></div>
            <div v-if="mediaPipeError" class="alert alert-error mt-4">
              <span>⚠️</span> {{ mediaPipeError }}
            </div>

            <!-- 视频预览区域 -->
            <div class="video-preview" v-show="cameraActive">
              <video
                ref="videoRef"
                autoplay
                playsinline
                muted
                class="camera-video"
              ></video>
              <canvas
                ref="canvasRef"
                class="detection-canvas"
                v-if="cameraActive && !cameraError"
              ></canvas>

              <!-- 骨架点绘制（由Canvas统一渲染，不再使用div覆层） -->

              <!-- 状态指示器 -->
              <div v-if="cameraActive" class="camera-status">
                <div class="status-dot" :class="{ active: isAnalyzing }"></div>
                <span>{{ isAnalyzing ? '实时分析中...' : '摄像头运行中' }}</span>
              </div>
            </div>

            <!-- MediaPipe 加载状态 -->
            <div v-if="loadingMediaPipe" class="loading-container mt-4">
              <div class="spinner"></div>
              <p>正在加载AI识别引擎...</p>
            </div>

            <!-- 分析结果 -->
            <div v-if="analysisResult" class="analysis-result mt-4">
              <div class="result-header">
                <h4>📊 分析结果</h4>
                <button @click="applyToForm" class="btn btn-sm btn-secondary">
                  📥 应用到表单
                </button>
              </div>
              
              <!-- P2-2: 检测置信度指示器 -->
              <div class="confidence-bar mb-3" :class="confidenceLevelClass">
                <span class="confidence-icon-sm">{{ confidenceLevelIcon }}</span>
                <div class="confidence-info-sm">
                  <span>检测置信度：<strong>{{ confidenceLevelText }}</strong>（{{ Math.round(detectionConfidence * 100) }}%）</span>
                  <div class="confidence-track">
                    <div class="confidence-fill" :style="{ width: (detectionConfidence * 100) + '%' }"></div>
                  </div>
                </div>
              </div>
              
              <!-- 低置信度警告 -->
              <div v-if="detectionConfidence < 0.5" class="alert alert-warning mb-3">
                ⚠️ 检测置信度偏低，结果可能不准确。建议：确保身体完整入镜、增强环境光线、保持正面站立，与摄像头保持 1.5-2 米距离。
              </div>

              <div class="result-grid">
                <div
                  v-for="item in analysisDisplay"
                  :key="item.key"
                  class="result-item"
                  :style="{ '--item-color': item.color }"
                >
                  <span class="result-label">{{ item.label }}</span>
                  <span class="result-value">{{ item.value }}</span>
                  <div class="result-bar">
                    <div class="result-bar-fill" :style="{ width: item.value + '%' }"></div>
                  </div>
                </div>
              </div>

              <div class="analysis-tips" v-if="analysisResult.symptoms">
                <div class="tip-item">
                  <span class="tip-icon">🤒</span>
                  <div><strong>检测到：</strong>{{ analysisResult.symptoms }}</div>
                </div>
                <div class="tip-item">
                  <span class="tip-icon">💡</span>
                  <div><strong>建议：</strong>{{ analysisResult.recommendations }}</div>
                </div>
              </div>
            </div>

            <!-- 快速应用按钮 -->
            <div v-if="analysisResult" class="mt-4 text-center">
              <button @click="applyToForm" class="btn btn-accent btn-lg">
                📥 将AI分析结果应用到下方表单
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：手动记录表单 + 历史记录 -->
      <div class="health-right">
        <!-- 手动记录表单 -->
        <div class="card form-card">
          <div class="card-header">
            <span>📝</span>
            <h3 class="section-title" style="margin-bottom:0">手动记录健康分析</h3>
            <span class="badge badge-gray">表单</span>
          </div>

          <div class="card-body">
            <form @submit.prevent="handleSubmit" class="health-form">
              <div class="form-grid">
                <div class="form-group">
                  <label class="form-label">总体评分 (0-100)</label>
                  <input
                    type="number"
                    class="form-input"
                    v-model="healthForm.overall_score"
                    min="0"
                    max="100"
                    placeholder="0-100"
                  />
                </div>
                <div class="form-group">
                  <label class="form-label">脊柱评分 (0-100)</label>
                  <input
                    type="number"
                    class="form-input"
                    v-model="healthForm.spine_score"
                    min="0"
                    max="100"
                    placeholder="0-100"
                  />
                </div>
                <div class="form-group">
                  <label class="form-label">关节评分 (0-100)</label>
                  <input
                    type="number"
                    class="form-input"
                    v-model="healthForm.joint_score"
                    min="0"
                    max="100"
                    placeholder="0-100"
                  />
                </div>
                <div class="form-group">
                  <label class="form-label">对齐评分 (0-100)</label>
                  <input
                    type="number"
                    class="form-input"
                    v-model="healthForm.alignment_score"
                    min="0"
                    max="100"
                    placeholder="0-100"
                  />
                </div>
                <div class="form-group">
                  <label class="form-label">平衡评分 (0-100)</label>
                  <input
                    type="number"
                    class="form-input"
                    v-model="healthForm.balance_score"
                    min="0"
                    max="100"
                    placeholder="0-100"
                  />
                </div>
              </div>

              <div class="form-group">
                <label class="form-label">症状描述</label>
                <textarea
                  class="form-textarea"
                  v-model="healthForm.symptoms"
                  rows="3"
                  placeholder="描述您出现的症状，如：颈部僵硬、腰部疼痛等"
                ></textarea>
              </div>

              <div class="form-group">
                <label class="form-label">健康建议</label>
                <textarea
                  class="form-textarea"
                  v-model="healthForm.recommendations"
                  rows="3"
                  placeholder="记录针对当前状况的健康建议"
                ></textarea>
              </div>

              <button type="submit" class="btn btn-primary btn-lg submit-btn" :disabled="loading">
                <span v-if="loading" class="btn-spinner"></span>
                <span>{{ loading ? '提交中...' : '💾 保存健康记录' }}</span>
              </button>
            </form>
          </div>
        </div>

        <!-- 历史记录 -->
        <div class="card history-card">
          <div class="card-header">
            <span>📜</span>
            <h3 class="section-title" style="margin-bottom:0">健康记录历史</h3>
            <span class="badge badge-info ml-auto">共 {{ healthRecords.length }} 条</span>
          </div>

          <div class="card-body">
            <div v-if="loadingRecords" class="loading-container">
              <div class="spinner"></div>
              <p>加载历史记录...</p>
            </div>

            <div v-else-if="healthRecords.length > 0" class="history-list">
              <div
                class="history-item"
                v-for="record in healthRecords"
                :key="record.record_id"
              >
                <div class="history-main">
                  <div class="history-title">
                    <span class="history-icon">📊</span>
                    <div class="history-info">
                      <div class="history-date">{{ record.analysis_time }}</div>
                      <div class="history-scores">
                        <span>脊柱 {{ record.spine_score }}</span>
                        <span>关节 {{ record.joint_score }}</span>
                        <span>对齐 {{ record.alignment_score }}</span>
                        <span>平衡 {{ record.balance_score }}</span>
                      </div>
                    </div>
                  </div>
                  <div class="history-score">
                    <div class="score-badge">{{ record.overall_score }}分</div>
                  </div>
                </div>

                <div v-if="record.symptoms || record.recommendations" class="history-more">
                  <div v-if="record.symptoms" class="history-symptom">
                    <strong>症状：</strong>{{ record.symptoms }}
                  </div>
                  <div v-if="record.recommendations" class="history-rec">
                    <strong>建议：</strong>{{ record.recommendations }}
                  </div>
                </div>
              </div>
            </div>

            <div v-else class="empty-state">
              <span class="empty-icon">📜</span>
              <span class="empty-title">暂无健康记录</span>
              <p>填写上方表单或使用摄像头分析，开始记录您的健康数据</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useHealthStore } from '../store/index.js'

export default {
  name: 'HealthView',
  setup() {
    const healthStore = useHealthStore()

    // 基础状态
    const loading = ref(false)
    const loadingRecords = ref(false)
    const error = ref('')

    const healthForm = ref({
      overall_score: '',
      spine_score: '',
      joint_score: '',
      alignment_score: '',
      balance_score: '',
      symptoms: '',
      recommendations: ''
    })

    const healthRecords = ref([])

    // 摄像头状态
    const videoRef = ref(null)
    const canvasRef = ref(null)
    const cameraActive = ref(false)
    const loadingCamera = ref(false)
    const loadingAnalysis = ref(false)
    const cameraError = ref('')
    const analysisResult = ref(null)
    const isAnalyzing = ref(false)
    let stream = null
    let mediaPipePose = null
    const poseLandmarks = ref(null)
    const videoWidth = ref(640)
    const videoHeight = ref(480)

    // MediaPipe 加载
    const loadingMediaPipe = ref(false)
    const mediaPipeError = ref('')

    // P2-2: 检测置信度
    const detectionConfidence = ref(1.0)
    const confidenceLevelClass = computed(() => {
      const v = detectionConfidence.value
      if (v >= 0.75) return 'confidence-high'
      if (v >= 0.5)  return 'confidence-medium'
      return 'confidence-low'
    })
    const confidenceLevelText = computed(() => {
      const v = detectionConfidence.value
      if (v >= 0.75) return '高'
      if (v >= 0.5)  return '中'
      return '低'
    })
    const confidenceLevelIcon = computed(() => {
      const v = detectionConfidence.value
      if (v >= 0.75) return '✅'
      if (v >= 0.5)  return '🟡'
      return '🔴'
    })

    // ═══════════════════════════════════════════════════════════════════════
    // P0-1: 真实体态分析算法（复用自 SymptomsView 的骨骼点算法）
    // 以下三个函数为核心分析算法，取代原 simulatePostureAnalysis() 随机函数
    // ═══════════════════════════════════════════════════════════════════════

    /**
     * 计算欧氏距离（标准公式：d = sqrt((x2-x1)² + (y2-y1)²)）
     */
    const calculateDistance = (point1, point2) => {
      const dx = point1.x - point2.x
      const dy = point1.y - point2.y
      return Math.sqrt(dx * dx + dy * dy)
    }

    /**
     * 计算三点夹角（以 point2 为顶点的角度，使用 atan2 法）
     * 返回值：[0, 180]°（> 180 时做 360 - angle 折叠）
     */
    const calculateAngle = (point1, point2, point3) => {
      const radians = Math.atan2(point3.y - point2.y, point3.x - point2.x) -
                      Math.atan2(point1.y - point2.y, point1.x - point2.x)
      let angle = Math.abs(radians * 180 / Math.PI)
      if (angle > 180) angle = 360 - angle
      return angle
    }

    /**
     * P0-1 + P0-2: 从骨骼关键点计算体态参数
     * MediaPipe Pose 33个关键点索引：
     *   0=鼻子, 7=左耳耳屏, 8=右耳耳屏
     *   11=左肩峰, 12=右肩峰
     *   23=左髋, 24=右髋
     *   25=左膝, 26=右膝
     */
    const analyzePostureParameters = (landmarks) => {
      if (!landmarks || landmarks.length < 33) return null
      try {
        // 颈椎前倾角：鼻(0) → 左耳(7) → 左肩(11)
        // ✅ P0-2 修正：原为 landmarks[1]（左眼内眦），改为 landmarks[7]（左耳耳屏）
        // 参考：Nemmers et al. (2009), J Orthop Sports Phys Ther（CVA 评估）
        const cervicalAngle = calculateAngle(landmarks[0], landmarks[7], landmarks[11])

        // 肩部对称：左肩(11) → 右肩(12) → 右髋(24)
        // 参考：Kendall et al. (2005), Muscles Testing and Function (5th ed.)
        const shoulderAngle = calculateAngle(landmarks[11], landmarks[12], landmarks[24])

        // 骨盆前后倾：左肩(11) → 左髋(23) → 左膝(25)
        // 正常直立 165-180°；< 155° 提示骨盆前倾
        // 参考：Kendall & McCreary (2005); Sahrmann (2002)
        const hipAngle = calculateAngle(landmarks[11], landmarks[23], landmarks[25])

        // P1-1: 脊柱侧弯倾向：双肩中点x - 双髋中点x 的偏差
        // ✅ 修正：原为 |lm[11].x - lm[12].x|（= 肩宽，含义错误）
        // 正常偏差 < 0.03（视频宽度的 3%）
        // 参考：Negrini et al. (2018), SOSORT guidelines
        const shoulderMidX = (landmarks[11].x + landmarks[12].x) / 2
        const hipMidX      = (landmarks[23].x + landmarks[24].x) / 2
        const spineAlignment = Math.abs(shoulderMidX - hipMidX)

        // 膝关节对齐（仅正面站立有效）
        const kneeAlignment = Math.abs(landmarks[25].x - landmarks[26].x)

        return { cervicalAngle, shoulderAngle, hipAngle, spineAlignment, kneeAlignment }
      } catch (err) {
        console.error('分析体态参数失败:', err)
        return null
      }
    }

    /**
     * P1-2: 体态评分（去重版）—— 5个原始指标 → 5个维度一一映射
     * 映射关系（无交叉使用）：
     *   cervical  → spine_score     脊柱-颈椎纵向健康
     *   knee      → joint_score     关节力学对齐
     *   shoulder  → alignment_score  肩部-躯干水平对齐
     *   hip       → balance_score   骨盆/重心平衡
     *   overall   → overall_score   五维等权综合
     * P1-3: 阈值已标注文献来源（见注释）
     */
    const calculatePostureScore = (params) => {
      if (!params) return null
      const cat = {}

      // 颈部：理想 CVA 近似角 50-70°（正面视角估算）
      // 参考：Nemmers et al. (2009)
      if (params.cervicalAngle >= 50 && params.cervicalAngle <= 70)      cat.cervical = 100
      else if (params.cervicalAngle >= 40 && params.cervicalAngle <= 80) cat.cervical = 80
      else if (params.cervicalAngle >= 30 && params.cervicalAngle <= 90) cat.cervical = 60
      else                                                                cat.cervical = 40

      // 肩部：正常 160-180°（atan2 折叠后最大 180°，上限不超过 180°）
      // 参考：Kendall et al. (2005)
      if (params.shoulderAngle >= 160 && params.shoulderAngle <= 180)      cat.shoulder = 100
      else if (params.shoulderAngle >= 145 && params.shoulderAngle <= 180) cat.shoulder = 80
      else if (params.shoulderAngle >= 130 && params.shoulderAngle <= 180) cat.shoulder = 60
      else                                                                  cat.shoulder = 40

      // 髋部：正常直立 165-180°（✅ 修正：原含 190° 区间，超过 180° 不可出现）
      // 参考：Kendall & McCreary (2005)
      if (params.hipAngle >= 165 && params.hipAngle <= 180)      cat.hip = 100
      else if (params.hipAngle >= 155 && params.hipAngle <= 180) cat.hip = 80
      else if (params.hipAngle >= 140 && params.hipAngle <= 180) cat.hip = 60
      else                                                        cat.hip = 40

      // 脊柱侧移：正常 < 0.03（✅ 修正：原阈值 0.05/0.1/0.15 对应旧的肩宽公式）
      // 参考：Negrini et al. (2018), SOSORT
      if (params.spineAlignment < 0.03)      cat.spine = 100
      else if (params.spineAlignment < 0.06) cat.spine = 80
      else if (params.spineAlignment < 0.10) cat.spine = 60
      else                                   cat.spine = 40

      // 膝关节：正常双膝间距范围 0.10-0.30（等同双髋宽近似）
      if (params.kneeAlignment >= 0.10 && params.kneeAlignment <= 0.30)      cat.knee = 100
      else if (params.kneeAlignment >= 0.05 && params.kneeAlignment <= 0.35) cat.knee = 80
      else if (params.kneeAlignment >= 0.02 && params.kneeAlignment <= 0.40) cat.knee = 60
      else                                                                     cat.knee = 40

      const overall = Math.round(Object.values(cat).reduce((s, v) => s + v, 0) / Object.keys(cat).length)
      return { overall, categories: cat }
    }

    /**
     * 生成体态问题文字描述和矫正建议
     * 阈值与 calculatePostureScore 一致
     */
    const generatePostureFeedback = (params, overallScore) => {
      if (!params) return { symptoms: '无法分析', recommendations: '请确保摄像头正常工作' }
      const syms = [], recs = []

      if (params.cervicalAngle < 40 || params.cervicalAngle > 80) {
        syms.push('颈部前倾')
        recs.push('保持头部中立，下巴微收，避免长时间低头看手机或电脑')
      }
      if (params.shoulderAngle < 145) {
        syms.push('圆肩/含胸')
        recs.push('加强背部肌肉锻炼，保持肩部向后展开，避免含胸姿势')
      }
      if (params.hipAngle < 155) {
        syms.push('骨盆前倾')
        recs.push('保持核心收紧，避免骨盆前倾，可通过平板支撑加强核心稳定性')
      }
      if (params.spineAlignment > 0.06) {
        syms.push('脊柱侧弯倾向')
        recs.push('注意坐姿端正，保持躯干竖直，可通过瑜伽等运动改善脊柱柔韧性')
      }
      if (params.kneeAlignment < 0.05 || params.kneeAlignment > 0.35) {
        syms.push('膝关节力线异常')
        recs.push('保持膝盖朝向脚尖方向，避免内扣或外展，可通过靠墙静蹲加强腿部肌肉')
      }
      if (overallScore < 60) {
        recs.push('建议每天进行体态矫正练习，保持正确的站姿和坐姿，定期进行身体伸展运动')
      }
      return {
        symptoms:        syms.length > 0 ? syms.join('、') : '无明显不良体态',
        recommendations: recs.length > 0 ? recs.join('；') : '体态良好，继续保持'
      }
    }

    // ═══════════════════════════════════════════════════════════════════════
    // 分析结果显示
    // ═══════════════════════════════════════════════════════════════════════
    const analysisDisplay = computed(() => {
      if (!analysisResult.value) return []
      const r = analysisResult.value
      return [
        { key: 'overall', label: '总体评分', value: r.overall_score, color: getScoreColor(r.overall_score) },
        { key: 'spine', label: '脊柱评分', value: r.spine_score, color: getScoreColor(r.spine_score) },
        { key: 'joint', label: '关节评分', value: r.joint_score, color: getScoreColor(r.joint_score) },
        { key: 'alignment', label: '对齐评分', value: r.alignment_score, color: getScoreColor(r.alignment_score) },
        { key: 'balance', label: '平衡评分', value: r.balance_score, color: getScoreColor(r.balance_score) }
      ]
    })

    const getScoreColor = (score) => {
      if (!score || score === '—') return '#6b7280'
      if (score >= 80) return '#10b981'
      if (score >= 60) return '#f59e0b'
      return '#ef4444'
    }

    // 摄像头控制
    const startCamera = async () => {
      loadingCamera.value = true
      cameraError.value = ''

      try {
        const isSecureContext = window.isSecureContext || location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1'
        
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
          if (!isSecureContext) {
            throw new Error('摄像头访问需要安全连接（HTTPS）。请使用 localhost 访问，或配置 HTTPS 证书。')
          }
          throw new Error('您的浏览器不支持摄像头访问，请使用 Chrome、Firefox、Safari 或 Edge 浏览器')
        }
        
        stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: 'user', width: { ideal: 640 }, height: { ideal: 480 } }
        })
        videoRef.value.srcObject = stream
        cameraActive.value = true

        await loadMediaPipe()

        await new Promise(resolve => {
          videoRef.value.onloadedmetadata = resolve
        })

        videoWidth.value = videoRef.value.videoWidth || 640
        videoHeight.value = videoRef.value.videoHeight || 480
        if (canvasRef.value) {
          canvasRef.value.width = videoWidth.value
          canvasRef.value.height = videoHeight.value
        }
      } catch (err) {
        cameraError.value = `无法访问摄像头：${err.message}`
      } finally {
        loadingCamera.value = false
      }
    }

    const stopCamera = () => {
      if (stream) {
        stream.getTracks().forEach(track => track.stop())
        stream = null
      }
      if (canvasRef.value) {
        const ctx = canvasRef.value.getContext('2d')
        ctx.clearRect(0, 0, canvasRef.value.width, canvasRef.value.height)
      }
      poseLandmarks.value = null
      cameraActive.value = false
      isAnalyzing.value = false
      analysisResult.value = null
    }

    const loadMediaPipe = async () => {
      if (mediaPipePose) return true

      loadingMediaPipe.value = true
      mediaPipeError.value = ''

      try {
        await new Promise((resolve, reject) => {
          const script = document.createElement('script')
          script.src = 'https://cdn.jsdelivr.net/npm/@mediapipe/pose@0.5.1675469404/pose.min.js'
          script.onload = resolve
          script.onerror = reject
          document.head.appendChild(script)
        })

        mediaPipePose = new window.Pose({
          locateFile: (file) => `https://cdn.jsdelivr.net/npm/@mediapipe/pose@0.5.1675469404/${file}`
        })

        mediaPipePose.setOptions({
          modelComplexity: 1,
          smoothLandmarks: true,
          minDetectionConfidence: 0.5,
          minTrackingConfidence: 0.5
        })

        // MediaPipe Pose 33个关键点的骨骼连接关系
        const POSE_CONNECTIONS = [
          [0, 1], [1, 2], [2, 3], [3, 7],
          [0, 4], [4, 5], [5, 6], [6, 8],
          [9, 10], [11, 12],
          [11, 23], [12, 24], [23, 24],
          [11, 13], [13, 15], [15, 17], [15, 19], [15, 21], [17, 19],
          [12, 14], [14, 16], [16, 18], [16, 20], [16, 22], [18, 20],
          [23, 25], [25, 27], [27, 29], [27, 31], [29, 31],
          [24, 26], [26, 28], [28, 30], [28, 32], [30, 32]
        ]

        // 绘制骨骼覆层到canvas
        const drawPoseOnCanvas = (landmarks) => {
          if (!canvasRef.value) return
          const canvas = canvasRef.value
          const ctx = canvas.getContext('2d')
          const W = canvas.width
          const H = canvas.height
          ctx.clearRect(0, 0, W, H)
          if (!landmarks || landmarks.length === 0) return

          ctx.lineWidth = 2.5
          ctx.strokeStyle = 'rgba(0, 230, 180, 0.85)'
          ctx.shadowColor = 'rgba(0, 230, 180, 0.5)'
          ctx.shadowBlur = 4
          for (const [startIdx, endIdx] of POSE_CONNECTIONS) {
            const start = landmarks[startIdx]
            const end = landmarks[endIdx]
            if (!start || !end) continue
            const visibility = Math.min(start.visibility ?? 1, end.visibility ?? 1)
            if (visibility < 0.2) continue
            ctx.globalAlpha = Math.max(0.3, visibility)
            ctx.beginPath()
            ctx.moveTo(start.x * W, start.y * H)
            ctx.lineTo(end.x * W, end.y * H)
            ctx.stroke()
          }

          ctx.shadowBlur = 6
          for (let i = 0; i < landmarks.length; i++) {
            const lm = landmarks[i]
            if (!lm) continue
            const vis = lm.visibility ?? 1
            if (vis < 0.2) continue
            ctx.globalAlpha = Math.max(0.4, vis)
            const px = lm.x * W
            const py = lm.y * H
            ctx.beginPath()
            ctx.arc(px, py, 5, 0, Math.PI * 2)
            ctx.fillStyle = 'white'
            ctx.shadowColor = 'transparent'
            ctx.fill()
            let dotColor = '#10b981'
            if (i % 2 === 1 && i >= 1 && i <= 32) dotColor = '#ef4444'
            if (i % 2 === 0 && i >= 2 && i <= 32) dotColor = '#3b82f6'
            ctx.beginPath()
            ctx.arc(px, py, 3.5, 0, Math.PI * 2)
            ctx.fillStyle = dotColor
            ctx.shadowColor = dotColor
            ctx.shadowBlur = 6
            ctx.fill()
          }
          ctx.globalAlpha = 1
          ctx.shadowBlur = 0
        }

        mediaPipePose.onResults((results) => {
          if (results.poseLandmarks && results.poseLandmarks.length > 0) {
            poseLandmarks.value = results.poseLandmarks
            drawPoseOnCanvas(results.poseLandmarks)
          } else {
            poseLandmarks.value = null
            if (canvasRef.value) {
              const ctx = canvasRef.value.getContext('2d')
              ctx.clearRect(0, 0, canvasRef.value.width, canvasRef.value.height)
            }
          }
        })

        return true
      } catch (err) {
        mediaPipeError.value = `加载AI引擎失败：${err.message}`
        return false
      } finally {
        loadingMediaPipe.value = false
      }
    }

    const startPostureAnalysis = async () => {
      if (!mediaPipePose) {
        const ok = await loadMediaPipe()
        if (!ok) return
      }

      isAnalyzing.value = true

      const detect = async () => {
        if (!isAnalyzing.value || !videoRef.value || !cameraActive.value) return
        try {
          await mediaPipePose.send({ image: videoRef.value })
        } catch (err) {
          console.error('分析失败:', err)
        }
        if (isAnalyzing.value) {
          requestAnimationFrame(detect)
        }
      }
      detect()
    }

    const stopPostureAnalysis = () => {
      isAnalyzing.value = false
    }

    /**
     * P0-1: captureAndAnalyze - 使用真实骨骼点分析（已移除 simulatePostureAnalysis）
     * 
     * 执行流程：
     * 1. 确保 MediaPipe 已加载
     * 2. 发送当前视频帧给 MediaPipe 进行骨骼检测
     * 3. 使用 analyzePostureParameters 计算各关节角度（真实算法）
     * 4. 使用 calculatePostureScore 计算体态评分
     * 5. 使用 generatePostureFeedback 生成文字描述
     * 6. 计算置信度（各关键骨骼点 visibility 均值）
     * 
     * 降级策略：骨骼点不足时提示用户调整站姿，不返回伪造数据
     */
    const captureAndAnalyze = async () => {
      loadingAnalysis.value = true
      error.value = ''
      try {
        // 确保 MediaPipe 已加载
        if (!mediaPipePose) {
          const ok = await loadMediaPipe()
          if (!ok) throw new Error('AI识别引擎加载失败，请检查网络连接')
        }

        // 发送当前帧给 MediaPipe
        await mediaPipePose.send({ image: videoRef.value })

        // 等待回调更新骨骼点（最多 2 秒）
        let waited = 0
        while (!poseLandmarks.value && waited < 2000) {
          await new Promise(r => setTimeout(r, 100))
          waited += 100
        }

        if (!poseLandmarks.value || poseLandmarks.value.length < 33) {
          throw new Error('未能检测到完整骨骼点，请确保全身显示在摄像头画面中，并保持正面站立')
        }

        const rawLandmarks = poseLandmarks.value

        // P2-2: 计算核心骨骼点置信度
        const keyIndices = [0, 7, 11, 12, 23, 24, 25, 26]
        const visValues = keyIndices.map(i => rawLandmarks[i]?.visibility ?? 0).filter(v => v > 0)
        detectionConfidence.value = visValues.length > 0
          ? visValues.reduce((s, v) => s + v, 0) / visValues.length
          : 0

        // 转换为算法所需格式（与 SymptomsView 保持一致）
        const landmarks = rawLandmarks.map(lm => ({ x: lm.x, y: lm.y, score: lm.visibility ?? 0 }))

        // 计算体态参数（真实算法）
        const params = analyzePostureParameters(landmarks)
        if (!params) throw new Error('体态参数计算失败，请重试')

        // 计算评分（P1-2 去重映射）
        const score = calculatePostureScore(params)
        if (!score) throw new Error('评分计算失败，请重试')

        // 生成反馈
        const feedback = generatePostureFeedback(params, score.overall)

        // P1-2: 一对一去重映射（cervical→spine, knee→joint, shoulder→alignment, hip→balance）
        analysisResult.value = {
          overall_score:    score.overall,
          spine_score:      score.categories.cervical,   // 颈椎前倾 → 脊柱评分
          joint_score:      score.categories.knee,       // 膝关节 → 关节评分
          alignment_score:  score.categories.shoulder,   // 肩部对齐 → 对齐评分
          balance_score:    score.categories.hip,        // 骨盆平衡 → 平衡评分
          symptoms:         feedback.symptoms,
          recommendations:  feedback.recommendations
        }

        // 置信度低时追加警告
        if (detectionConfidence.value < 0.5) {
          analysisResult.value.recommendations =
            '⚠️ 检测置信度偏低，结果仅供参考。建议增强光线、确保全身入镜后重新分析。\n' +
            analysisResult.value.recommendations
        }

      } catch (err) {
        error.value = '分析失败：' + err.message
        console.error('captureAndAnalyze 错误:', err)
      } finally {
        loadingAnalysis.value = false
      }
    }

    const applyToForm = () => {
      if (!analysisResult.value) return
      const r = analysisResult.value
      healthForm.value = {
        overall_score: r.overall_score,
        spine_score: r.spine_score,
        joint_score: r.joint_score,
        alignment_score: r.alignment_score,
        balance_score: r.balance_score,
        symptoms: r.symptoms,
        recommendations: r.recommendations
      }
    }

    const handleSubmit = async () => {
      loading.value = true
      error.value = ''
      try {
        const data = {}
        Object.keys(healthForm.value).forEach(key => {
          const v = healthForm.value[key]
          if (v === '' || v === null || v === undefined) {
            if (key.includes('score')) data[key] = 0
            else data[key] = ''
          } else {
            data[key] = v
          }
        })

        const result = await healthStore.createHealthRecord(data)
        if (result.success) {
          await loadRecords()
          healthForm.value = {
            overall_score: '', spine_score: '', joint_score: '',
            alignment_score: '', balance_score: '',
            symptoms: '', recommendations: ''
          }
          analysisResult.value = null
        } else {
          error.value = result.message
        }
      } catch (err) {
        error.value = '提交失败：' + err.message
      } finally {
        loading.value = false
      }
    }

    const loadRecords = async () => {
      loadingRecords.value = true
      try {
        await healthStore.fetchHealthRecords()
        healthRecords.value = healthStore.records || []
      } catch (err) {
        console.error('加载记录失败:', err)
      } finally {
        loadingRecords.value = false
      }
    }

    onMounted(async () => {
      await loadRecords()
    })

    onUnmounted(() => {
      stopCamera()
      stopPostureAnalysis()
    })

    return {
      loading, loadingRecords, error,
      healthForm, healthRecords,
      videoRef, canvasRef, cameraActive, loadingCamera, loadingAnalysis,
      cameraError, analysisResult, isAnalyzing, loadingMediaPipe, mediaPipeError,
      poseLandmarks, videoWidth, videoHeight,
      detectionConfidence, confidenceLevelClass, confidenceLevelText, confidenceLevelIcon,
      analysisDisplay,
      startCamera, stopCamera, startPostureAnalysis, stopPostureAnalysis,
      captureAndAnalyze, applyToForm, handleSubmit
    }
  }
}
</script>

<style scoped>
.health-view {
  padding-bottom: 40px;
}

/* ====== P2-1: 免责声明 ====== */
.disclaimer-banner {
  display: flex;
  align-items: flex-start;
  gap: 0.6rem;
  background: #fff3cd;
  border: 1px solid #ffc107;
  border-left: 4px solid #ffc107;
  border-radius: 8px;
  padding: 0.8rem 1.2rem;
  margin-bottom: 16px;
  font-size: 0.875rem;
  color: #856404;
  line-height: 1.5;
}

.disclaimer-icon {
  font-size: 1.1rem;
  flex-shrink: 0;
  margin-top: 1px;
}

/* ====== P2-2: 置信度指示器 ====== */
.confidence-bar {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 8px 12px;
  border-radius: 6px;
  font-size: 0.82rem;
}

.confidence-high  { background: #d1fae5; border: 1px solid #6ee7b7; }
.confidence-medium{ background: #fef9c3; border: 1px solid #fde047; }
.confidence-low   { background: #fee2e2; border: 1px solid #fca5a5; }

.confidence-icon-sm { font-size: 1rem; flex-shrink: 0; }

.confidence-info-sm {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 3px;
  color: #374151;
}

.confidence-track {
  height: 4px;
  background: rgba(0,0,0,0.12);
  border-radius: 999px;
  overflow: hidden;
}

.confidence-fill {
  height: 100%;
  border-radius: 999px;
  transition: width 0.4s ease;
}

.confidence-high  .confidence-fill { background: #10b981; }
.confidence-medium .confidence-fill { background: #f59e0b; }
.confidence-low   .confidence-fill { background: #ef4444; }

.alert-warning {
  padding: 10px 14px;
  background: #fffbeb;
  border: 1px solid #fcd34d;
  border-radius: 6px;
  font-size: 0.82rem;
  color: #92400e;
  line-height: 1.5;
}

.mb-3 { margin-bottom: 12px; }

.health-layout {
  display: grid;
  grid-template-columns: 1fr 480px;
  gap: 20px;
  align-items: flex-start;
}

/* ====== 左侧摄像头分析 ====== */
.camera-controls {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.controls-group {
  display: flex;
  gap: 8px;
}

.video-preview {
  position: relative;
  border-radius: var(--radius-lg);
  overflow: hidden;
  background: var(--color-gray-100);
  min-height: 360px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.camera-video {
  width: 100%;
  height: auto;
  display: block;
  transform: scaleX(-1); /* 镜像效果 */
}

.detection-canvas {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  transform: scaleX(-1); /* 与video保持相同镜像，使骨骼点与画面对齐 */
}

/* .landmarks-overlay 和 .landmark-point 已废弃，骨骼点改由Canvas绘制 */

.camera-status {
  position: absolute;
  top: 12px;
  left: 12px;
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 10px;
  background: rgba(0,0,0,0.7);
  border-radius: 999px;
  font-size: 11px;
  color: white;
  font-weight: 500;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #fbbf24;
}

.status-dot.active {
  background: #10b981;
  box-shadow: 0 0 6px #10b981;
  animation: pulse-dot 2s infinite;
}

/* 分析结果 */
.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--border-color);
}

.result-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
  margin-bottom: 16px;
}

.result-item {
  background: white;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 14px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.result-label {
  font-size: 12px;
  color: var(--text-muted);
  font-weight: 500;
}

.result-value {
  font-size: 20px;
  font-weight: 800;
  color: var(--item-color, var(--color-primary-600));
}

.result-bar {
  height: 4px;
  background: var(--color-gray-200);
  border-radius: 999px;
  overflow: hidden;
}

.result-bar-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--color-primary-400), var(--color-primary-600));
  border-radius: 999px;
  transition: width 0.6s ease;
}

.analysis-tips {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.tip-item {
  display: flex;
  gap: 8px;
  padding: 10px 12px;
  background: #eff6ff;
  border-radius: var(--radius-lg);
  border-left: 3px solid var(--color-info);
  font-size: 13px;
  line-height: 1.5;
}

.tip-icon {
  font-size: 16px;
  flex-shrink: 0;
}

/* ====== 右侧 ====== */
.health-right {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.submit-btn {
  width: 100%;
  margin-top: 8px;
}

/* 历史记录 */
.history-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  max-height: 600px;
  overflow-y: auto;
}

.history-item {
  background: white;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 14px;
  transition: all var(--transition-fast);
}

.history-item:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.history-main {
  display: flex;
  align-items: center;
  gap: 12px;
  justify-content: space-between;
}

.history-title {
  display: flex;
  align-items: center;
  gap: 10px;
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
  margin-bottom: 4px;
}

.history-scores {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: var(--text-muted);
}

.history-score {
  display: flex;
  align-items: center;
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

.history-more {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid var(--border-color);
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.5;
}

.history-symptom,
.history-rec {
  margin-bottom: 8px;
}

.history-more strong {
  color: var(--text-primary);
  font-weight: 600;
}

/* 响应式 */
@media (max-width: 1024px) {
  .health-layout {
    grid-template-columns: 1fr;
  }

  .form-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 768px) {
  .form-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .result-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 480px) {
  .form-grid {
    grid-template-columns: 1fr;
  }

  .controls-group {
    width: 100%;
  }

  .camera-controls {
    flex-direction: column;
  }
}
</style>
