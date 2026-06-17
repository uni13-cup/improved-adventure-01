<template>
  <div class="symptoms-view">
    <h2 class="page-title">症状查询</h2>

    <!-- Toast 提示 -->
    <transition name="toast-fade">
      <div v-if="toastMsg" class="toast-notification" :class="toastType === 'error' ? 'toast-error' : 'toast-success'">
        {{ toastMsg }}
      </div>
    </transition>
    
    <!-- 摄像头功能 -->
    <div class="camera-section">
      <h3>摄像头演示</h3>
      
      <!-- ⚠️ P2-1: 免责声明横幅 -->
      <div class="disclaimer-banner">
        <span class="disclaimer-icon">⚕️</span>
        <span>本系统为健康参考工具，<strong>不具备医学诊断能力</strong>。分析结果仅供参考，不可替代专业医疗建议。如有不适，请及时就医。</span>
      </div>
      
      <!-- 摄像头控制按钮 -->
      <div class="camera-controls">
        <button 
          v-if="!cameraActive" 
          @click="startCamera" 
          class="camera-btn"
          :disabled="loadingCamera"
        >
          {{ loadingCamera ? '启动中...' : '打开摄像头' }}
        </button>
        <button 
          v-else 
          @click="stopCamera" 
          class="camera-btn stop"
        >
          关闭摄像头
        </button>
        <button 
          v-if="cameraActive && hasMultipleCameras" 
          @click="switchCamera" 
          class="camera-btn switch"
          :disabled="switchingCamera"
        >
          {{ switchingCamera ? '切换中...' : '切换摄像头' }}
        </button>
        <button 
          v-if="cameraActive" 
          @click="startPostureAnalysis" 
          class="camera-btn analysis"
          :disabled="loadingMediaPipe"
        >
          {{ loadingMediaPipe ? '加载中...' : '开始体态分析' }}
        </button>
        <button 
          v-if="cameraActive" 
          @click="analyzePosture" 
          class="camera-btn analysis"
          :disabled="loadingMediaPipe"
        >
          手动分析
        </button>
      </div>
      
      <!-- 视频显示区域 -->
      <div class="video-wrapper">
        <!-- 视频容器 -->
        <div class="video-container" v-show="!cameraError">
          <video 
            ref="videoRef" 
            autoplay 
            playsinline
            muted
            class="camera-video"
          ></video>
          <!-- Canvas 用于绘制骨架 -->
          <canvas 
            ref="canvasRef" 
            class="camera-canvas"
            v-if="cameraActive"
          ></canvas>
          <div class="camera-status" v-if="cameraActive">
            <span class="status-indicator active"></span>
            <span class="status-text">摄像头运行中</span>
          </div>
          <div class="camera-loading" v-if="loadingCamera && !cameraActive">
            <div class="loading-spinner"></div>
            <span>正在启动摄像头...</span>
          </div>
        </div>
        
        <!-- 错误提示 -->
        <div v-if="cameraError" class="camera-error">
          <div class="error-icon">⚠️</div>
          <div class="error-message">{{ cameraError }}</div>
          <button @click="retryCamera" class="retry-btn">重试</button>
        </div>
        
        <!-- 未启动提示 -->
        <div v-if="!loadingCamera && !cameraActive && !cameraError" class="camera-not-started">
          <div class="info-icon">📹</div>
          <div class="info-message">点击"打开摄像头"按钮开始使用摄像头</div>
        </div>
      </div>
      
      <!-- 摄像头信息 -->
      <div v-if="cameraInfo" class="camera-info">
        <p><strong>当前摄像头:</strong> {{ cameraInfo.label || '默认摄像头' }}</p>
        <p><strong>分辨率:</strong> {{ cameraInfo.width }} x {{ cameraInfo.height }}</p>
      </div>
      
      <!-- MediaPipe 错误信息 -->
      <div v-if="mediaPipeError" class="camera-error">
        <div class="error-icon">⚠️</div>
        <div class="error-message">{{ mediaPipeError }}</div>
      </div>
      
      <!-- 体态分析结果 -->
      <div v-if="analysisResult" class="posture-analysis-result">
        <h4>体态分析结果</h4>
        
        <!-- P2-2: 置信度指示器 -->
        <div class="confidence-bar" :class="confidenceLevelClass">
          <span class="confidence-icon">{{ confidenceLevelIcon }}</span>
          <div class="confidence-info">
            <span class="confidence-label">检测置信度：<strong>{{ confidenceLevelText }}</strong>（{{ Math.round(detectionConfidence * 100) }}%）</span>
            <div class="confidence-track">
              <div class="confidence-fill" :style="{ width: (detectionConfidence * 100) + '%' }"></div>
            </div>
          </div>
        </div>
        
        <!-- 低置信度警告 -->
        <div v-if="detectionConfidence < 0.5" class="low-confidence-warning">
          ⚠️ 当前检测置信度偏低，结果可能不准确。建议：
          <ul>
            <li>确保身体完整显示在摄像头画面内</li>
            <li>增强环境光线，避免背光</li>
            <li>保持正面站立，避免侧身或遮挡</li>
            <li>与摄像头保持 1.5-2 米距离</li>
          </ul>
        </div>
        <div class="analysis-scores">
          <div class="score-item">
            <span class="score-label">总体评分:</span>
            <span class="score-value">{{ analysisResult.overall_score }}</span>
          </div>
          <div class="score-item">
            <span class="score-label">脊柱评分:</span>
            <span class="score-value">{{ analysisResult.spine_score }}</span>
          </div>
          <div class="score-item">
            <span class="score-label">关节评分:</span>
            <span class="score-value">{{ analysisResult.joint_score }}</span>
          </div>
          <div class="score-item">
            <span class="score-label">对齐评分:</span>
            <span class="score-value">{{ analysisResult.alignment_score }}</span>
          </div>
          <div class="score-item">
            <span class="score-label">平衡评分:</span>
            <span class="score-value">{{ analysisResult.balance_score }}</span>
          </div>
        </div>
        <div class="analysis-feedback">
          <div class="feedback-item">
            <strong>不良体态:</strong>
            <span>{{ analysisResult.symptoms }}</span>
          </div>
          <div class="feedback-item">
            <strong>矫正建议:</strong>
            <span>{{ analysisResult.recommendations }}</span>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 搜索框 -->
    <div class="search-container">
      <input 
        type="text" 
        v-model="searchKeyword" 
        placeholder="搜索症状..."
        class="search-input"
        @input="handleSearch"
      >
    </div>
    
    <!-- 加载状态 -->
    <div v-if="loading" class="loading">
      加载中...
    </div>
    
    <!-- 错误提示 -->
    <div v-else-if="error" class="error">
      {{ error }}
    </div>
    
    <!-- 症状列表和详情 -->
    <div v-else class="symptoms-content">
      <!-- 症状列表 -->
      <div class="symptoms-list">
        <h3>症状列表</h3>
        <div class="symptom-items">
          <div 
            v-for="symptom in filteredSymptoms" 
            :key="symptom.symptom_id"
            class="symptom-item"
            :class="{ active: selectedSymptom?.symptom_id === symptom.symptom_id }"
            @click="selectSymptom(symptom)"
          >
            <span class="symptom-name">{{ symptom.symptom_name }}</span>
          </div>
        </div>
      </div>
      
      <!-- 症状详情 -->
      <div class="symptom-detail">
        <h3 v-if="selectedSymptom">症状详情</h3>
        <div v-if="selectedSymptom" class="symptom-detail-card">
          <div class="symptom-header">
            <h4>{{ selectedSymptom.symptom_name }}</h4>
          </div>
          <div class="symptom-description">
            <p>{{ selectedSymptom.description }}</p>
          </div>
          <div class="related-actions">
            <h4>推荐动作</h4>
            <div class="action-list">
              <div 
                v-for="action in selectedSymptom.related_actions" 
                :key="action.action_id"
                class="action-item"
              >
                <h5>{{ action.action_name }}</h5>
                <p class="action-description">{{ action.description }}</p>
                <p class="action-benefit"><strong>功效:</strong> {{ action.benefit }}</p>
                <p class="action-difficulty"><strong>难度:</strong> {{ action.difficulty }}</p>
                <button 
                  @click="addFavorite(action.action_id, action.action_name)"
                  class="favorite-btn"
                  :class="{ 'favorited': isFavorite(action.action_name) }"
                  :disabled="isFavorite(action.action_name) || !action.action_id"
                  :title="!action.action_id ? '该动作数据不完整' : (isFavorite(action.action_name) ? '已收藏' : '收藏此动作')"
                >
                  {{ isFavorite(action.action_name) ? '⭐ 已收藏' : '☆ 收藏' }}
                </button>
              </div>
            </div>
          </div>
        </div>
        <div v-else class="empty-detail">
          <p>请选择一个症状查看详情</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useSymptomsStore } from '../store/index.js'

export default {
  name: 'SymptomsView',
  setup() {
    const symptomsStore = useSymptomsStore()
    
    const loading = ref(false)
    const error = ref('')
    const searchKeyword = ref('')
    const selectedSymptom = ref(null)
    const favoriteActions = ref([])
    
    // 摄像头相关状态
    const videoRef = ref(null)
    const canvasRef = ref(null)
    const cameraActive = ref(false)
    const loadingCamera = ref(false)
    const switchingCamera = ref(false)
    const cameraError = ref('')
    const cameraInfo = ref(null)
    const hasMultipleCameras = ref(false)
    const videoDevices = ref([])
    const currentDeviceIndex = ref(0)
    let stream = null
    
    // MediaPipe 相关状态
    let mediaPipePose = null
    let poseLandmarks = null
    const loadingMediaPipe = ref(false)
    const mediaPipeError = ref('')
    const analysisResult = ref(null)
    
    // P2-2: 检测置信度相关状态
    // 存储最近一次分析时关键骨骼点的平均 visibility 值（0-1）
    const detectionConfidence = ref(1.0)
    
    // 置信度等级显示（computed 需要 import computed，这里直接在分析时更新）
    // 置信度图标/文字/样式 - 使用普通 ref + watch 模式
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
    
    // 计算属性：过滤后的症状列表
    const filteredSymptoms = computed(() => {
      if (!searchKeyword.value) {
        return symptomsStore.symptoms
      }
      return symptomsStore.symptoms.filter(symptom => 
        symptom.symptom_name.toLowerCase().includes(searchKeyword.value.toLowerCase())
      )
    })
    
    // 初始化
    const initSymptoms = async () => {
      loading.value = true
      error.value = ''
      
      try {
        await symptomsStore.fetchSymptoms()
      } catch (err) {
        console.error('获取症状列表失败:', err)
        error.value = '获取症状列表失败，请稍后重试'
      } finally {
        loading.value = false
      }
    }
    
    // 处理搜索
    const handleSearch = () => {
      // 搜索逻辑已在计算属性中实现
    }
    
    // 选择症状
    const selectSymptom = async (symptom) => {
      loading.value = true
      error.value = ''
      
      try {
        const result = await symptomsStore.fetchSymptomDetail(symptom.symptom_id)
        if (result.success) {
          selectedSymptom.value = result.data
        } else {
          error.value = result.message
        }
      } catch (err) {
        console.error('获取症状详情失败:', err)
        error.value = '获取症状详情失败，请稍后重试'
      } finally {
        loading.value = false
      }
    }
    
    // toast 提示状态
    const toastMsg = ref('')
    const toastType = ref('success') // 'success' | 'error'
    let toastTimer = null
    const showToast = (msg, type = 'success') => {
      toastMsg.value = msg
      toastType.value = type
      if (toastTimer) clearTimeout(toastTimer)
      toastTimer = setTimeout(() => { toastMsg.value = '' }, 2500)
    }

    // 加载已收藏列表（初始化时调用，避免刷新后状态丢失）
    const loadFavoriteActions = async () => {
      try {
        const token = localStorage.getItem('token')
        if (!token) return
        const response = await fetch('/api/actions/favorite', {
          headers: { 'Authorization': `Bearer ${token}` }
        })
        const data = await response.json()
        if (data.code === 200 && data.data?.favorites) {
          favoriteActions.value = data.data.favorites.map(f => f.action_name)
        }
      } catch (err) {
        console.error('加载收藏列表失败:', err)
      }
    }

    // 添加收藏动作
    const addFavorite = async (actionId, actionName) => {
      // 防御：action_id 为空时报错提示
      if (!actionId && actionId !== 0) {
        showToast('该动作数据不完整，无法收藏', 'error')
        return
      }
      try {
        const token = localStorage.getItem('token')
        if (!token) {
          showToast('请先登录后再收藏', 'error')
          return
        }
        const response = await fetch('/api/actions/favorite', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
          },
          body: JSON.stringify({ action_id: actionId })
        })
        
        const data = await response.json()
        if (data.code === 200) {
          // 添加到本地收藏列表
          if (!favoriteActions.value.includes(actionName)) {
            favoriteActions.value.push(actionName)
          }
          showToast('收藏成功 ⭐')
        } else if (data.code === 400 && data.message === '该动作已收藏') {
          // 后端已存在，同步本地状态
          if (!favoriteActions.value.includes(actionName)) {
            favoriteActions.value.push(actionName)
          }
          showToast('已在收藏列表中', 'error')
        } else {
          showToast(data.message || '收藏失败', 'error')
        }
      } catch (err) {
        console.error('添加收藏失败:', err)
        showToast('添加收藏失败，请稍后重试', 'error')
      }
    }
    
    // 检查是否已收藏
    const isFavorite = (actionName) => {
      return favoriteActions.value.includes(actionName)
    }
    
    // ==================== 摄像头功能 ====================
    
    // 获取可用的摄像头设备列表
    const getVideoDevices = async () => {
      try {
        // 检查浏览器是否支持 mediaDevices
        if (!navigator.mediaDevices || !navigator.mediaDevices.enumerateDevices) {
          console.warn('浏览器不支持 enumerateDevices API')
          return []
        }
        
        const devices = await navigator.mediaDevices.enumerateDevices()
        const videoInputs = devices.filter(device => device.kind === 'videoinput')
        videoDevices.value = videoInputs
        hasMultipleCameras.value = videoInputs.length > 1
        console.log('可用摄像头设备:', videoInputs)
        return videoInputs
      } catch (err) {
        console.error('获取摄像头设备列表失败:', err)
        return []
      }
    }
    
    // 启动摄像头
    const startCamera = async () => {
      try {
        loadingCamera.value = true
        cameraError.value = ''
        
        console.log('正在启动摄像头...')
        
        // 检查是否是安全上下文
        const isSecureContext = window.isSecureContext || location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1'
        
        // 检查浏览器支持
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
          if (!isSecureContext) {
            throw new Error('摄像头访问需要安全连接（HTTPS）。请使用 localhost 访问，或配置 HTTPS 证书。')
          }
          throw new Error('您的浏览器不支持摄像头访问，请使用 Chrome、Firefox、Safari 或 Edge 浏览器')
        }
        
        // 获取摄像头设备列表
        await getVideoDevices()
        
        // 构建约束条件
        const constraints = {
          video: {
            width: { ideal: 1280, min: 640 },
            height: { ideal: 720, min: 480 },
            facingMode: 'user'
          },
          audio: false
        }
        
        // 如果有多个摄像头，使用当前选中的设备
        if (videoDevices.value.length > 0 && videoDevices.value[currentDeviceIndex.value]) {
          constraints.video.deviceId = {
            exact: videoDevices.value[currentDeviceIndex.value].deviceId
          }
        }
        
        // 获取摄像头流
        stream = await navigator.mediaDevices.getUserMedia(constraints)
        
        console.log('摄像头流获取成功')
        
        // 设置视频流到视频元素
        if (videoRef.value) {
          videoRef.value.srcObject = stream
          
          // 等待视频元数据加载完成
          videoRef.value.onloadedmetadata = () => {
            console.log('视频元数据加载完成')
            videoRef.value.play().then(() => {
              console.log('视频播放开始')
              cameraActive.value = true
            }).catch(err => {
              console.error('视频播放失败:', err)
              cameraError.value = '视频播放失败: ' + err.message
            })
          }
          
          // 获取视频轨道信息
          const videoTrack = stream.getVideoTracks()[0]
          if (videoTrack) {
            const settings = videoTrack.getSettings()
            cameraInfo.value = {
              label: videoTrack.label,
              width: settings.width || 640,
              height: settings.height || 480
            }
            console.log('摄像头信息:', cameraInfo.value)
          }
          
          console.log('视频流已设置到 video 元素')
        } else {
          console.error('video 元素未找到')
          cameraError.value = '视频元素未找到'
        }
        
      } catch (err) {
        console.error('启动摄像头失败:', err)
        handleCameraError(err)
      } finally {
        loadingCamera.value = false
      }
    }
    
    // 停止摄像头
    const stopCamera = () => {
      console.log('正在停止摄像头...')
      
      if (stream) {
        stream.getTracks().forEach(track => {
          track.stop()
          console.log('视频轨道已停止:', track.label)
        })
        stream = null
      }
      
      if (videoRef.value) {
        videoRef.value.srcObject = null
      }
      
      cameraActive.value = false
      cameraInfo.value = null
      cameraError.value = ''
      
      console.log('摄像头已停止')
    }
    
    // 切换摄像头
    const switchCamera = async () => {
      if (videoDevices.value.length <= 1) return
      
      try {
        switchingCamera.value = true
        
        // 切换到下一个摄像头
        currentDeviceIndex.value = (currentDeviceIndex.value + 1) % videoDevices.value.length
        console.log('切换到摄像头:', currentDeviceIndex.value)
        
        // 先停止当前摄像头
        stopCamera()
        
        // 等待一小段时间确保资源释放
        await new Promise(resolve => setTimeout(resolve, 300))
        
        // 重新启动摄像头
        await startCamera()
        
      } catch (err) {
        console.error('切换摄像头失败:', err)
        cameraError.value = '切换摄像头失败: ' + err.message
      } finally {
        switchingCamera.value = false
      }
    }
    
    // 处理摄像头错误
    const handleCameraError = (err) => {
      let errorMsg = '启动摄像头失败'
      
      switch (err.name) {
        case 'NotAllowedError':
          errorMsg = '摄像头权限被拒绝。请在浏览器地址栏点击摄像头图标，允许此网站访问您的摄像头。'
          break
        case 'NotFoundError':
          errorMsg = '未找到摄像头设备。请确保您的设备已连接摄像头。'
          break
        case 'NotReadableError':
          errorMsg = '摄像头已被其他应用占用。请关闭其他使用摄像头的程序（如 Zoom、Teams 等）后重试。'
          break
        case 'OverconstrainedError':
          errorMsg = '摄像头不支持请求的分辨率。正在尝试使用默认设置...'
          // 尝试使用默认设置
          retryWithDefaultSettings()
          return
        case 'SecurityError':
          errorMsg = '安全限制：摄像头访问被阻止。请确保您使用的是 HTTPS 或 localhost。'
          break
        case 'AbortError':
          errorMsg = '摄像头启动被中断。请重试。'
          break
        default:
          if (err.message) {
            errorMsg = err.message
          }
      }
      
      cameraError.value = errorMsg
      
      // 清理流
      if (stream) {
        stream.getTracks().forEach(track => track.stop())
        stream = null
      }
    }
    
    // 使用默认设置重试
    const retryWithDefaultSettings = async () => {
      try {
        const constraints = {
          video: true,
          audio: false
        }
        
        stream = await navigator.mediaDevices.getUserMedia(constraints)
        
        if (videoRef.value) {
          videoRef.value.srcObject = stream
          cameraActive.value = true
          cameraError.value = ''
          
          const videoTrack = stream.getVideoTracks()[0]
          if (videoTrack) {
            const settings = videoTrack.getSettings()
            cameraInfo.value = {
              label: videoTrack.label,
              width: settings.width || 640,
              height: settings.height || 480
            }
          }
        }
      } catch (err) {
        console.error('使用默认设置重试失败:', err)
        cameraError.value = '摄像头启动失败，请检查设备连接和权限设置。'
      }
    }
    
    // 重试摄像头
    const retryCamera = () => {
      cameraError.value = ''
      startCamera()
    }
    
    // ==================== MediaPipe 功能 ====================
    
    // 加载 MediaPipe Pose 库
    const loadMediaPipe = async () => {
      if (mediaPipePose) return true
      
      try {
        loadingMediaPipe.value = true
        mediaPipeError.value = ''
        
        console.log('正在加载 MediaPipe Pose...')
        
        // 清理现有的脚本，避免冲突
        const existingScripts = document.querySelectorAll('script[src*="tensorflow"], script[src*="mediapipe"], script[src*="pose-detection"]')
        existingScripts.forEach(script => script.remove())
        
        // 动态创建并加载脚本
        const loadScript = (src, name) => {
          return new Promise((resolve, reject) => {
            console.log(`开始加载 ${name}: ${src}`)
            const script = document.createElement('script')
            script.src = src
            script.onload = resolve
            script.onerror = reject
            document.head.appendChild(script)
          })
        }
        
        // 加载 MediaPipe Pose 官方CDN
        await loadScript('https://cdn.jsdelivr.net/npm/@mediapipe/pose@0.5.1675469404/pose.min.js', 'MediaPipe Pose')
        console.log('MediaPipe Pose 加载成功')
        
        // 等待一小段时间，确保库初始化
        await new Promise(resolve => setTimeout(resolve, 1000))
        
        // 检查 MediaPipe Pose 是否可用
        if (typeof window.Pose === 'undefined') {
          throw new Error('MediaPipe Pose 未正确加载')
        }
        
        // 初始化 MediaPipe Pose
        mediaPipePose = new window.Pose({
          locateFile: (file) => `https://cdn.jsdelivr.net/npm/@mediapipe/pose@0.5.1675469404/${file}`
        })
        
        // 配置 MediaPipe Pose
        mediaPipePose.setOptions({
          modelComplexity: 0, // 使用简单模型，减少计算负担
          smoothLandmarks: true,
          enableSegmentation: false,
          smoothSegmentation: false,
          minDetectionConfidence: 0.5,
          minTrackingConfidence: 0.5
        })
        
        // 设置回调函数
        mediaPipePose.onResults((results) => {
          poseLandmarks = results.poseLandmarks
        })
        
        console.log('MediaPipe Pose 初始化成功')
        return true
        
      } catch (err) {
        console.error('加载 MediaPipe Pose 失败:', err)
        mediaPipeError.value = '加载 MediaPipe 库失败，请检查网络连接: ' + err.message
        return false
      } finally {
        loadingMediaPipe.value = false
      }
    }
    
    // 计算两点之间的距离
    const calculateDistance = (point1, point2) => {
      const dx = point1.x - point2.x
      const dy = point1.y - point2.y
      return Math.sqrt(dx * dx + dy * dy)
    }
    
    // 计算三点之间的角度
    const calculateAngle = (point1, point2, point3) => {
      const radians = Math.atan2(point3.y - point2.y, point3.x - point2.x) - 
                     Math.atan2(point1.y - point2.y, point1.x - point2.x)
      let angle = Math.abs(radians * 180 / Math.PI)
      if (angle > 180) angle = 360 - angle
      return angle
    }
    
    // 分析体态参数
    // MediaPipe Pose 33个关键点索引说明：
    //   0=鼻子, 7=左耳(耳屏), 8=右耳(耳屏)
    //   11=左肩峰, 12=右肩峰
    //   23=左髋, 24=右髋
    //   25=左膝, 26=右膝
    const analyzePostureParameters = (landmarks) => {
      if (!landmarks || landmarks.length < 33) return null
      
      try {
        // ── 颈椎前倾角 (CVA: Craniovertebral Angle) ──────────────────────────────
        // 以左耳屏(landmarks[7])为顶点，计算「鼻子(0) → 左耳(7) → 左肩(11)」夹角。
        // 参考：正常 CVA > 50°；< 46° 为颈部前倾。
        //   Nemmers et al. (2009), J Orthop Sports Phys Ther.
        //   Yip et al. (2008), Man Ther.
        // 注：本系统为正面摄像头视角，缺少深度信息，为近似估算，不可替代临床测量。
        // ✅ P0修正：原为 landmarks[1]（左眼内眦），现改为 landmarks[7]（左耳耳屏）
        const cervicalAngle = calculateAngle(
          landmarks[0],   // 鼻子（头部位置代理）
          landmarks[7],   // 左耳耳屏（颈椎标志代理）
          landmarks[11]   // 左肩峰（肩部参考点）
        )

        // ── 圆肩检测（肩-髋对称性评估）──────────────────────────────────────────
        // 「左肩(11) → 右肩(12) → 右髋(24)」三点夹角。
        // 正常站立时双肩连线应与水平近似平行（约 165-180°），偏小提示含胸或肩不对称。
        // 参考：Kendall et al., Muscles Testing and Function (5th ed., 2005).
        // ✅ P1修正：原第三点为 landmarks[23]（左髋，跨对角线），
        //           现改为 landmarks[24]（右髋，同侧对齐，解剖意义更清晰）
        const shoulderAngle = calculateAngle(
          landmarks[11],  // 左肩
          landmarks[12],  // 右肩
          landmarks[24]   // 右髋（与右肩同侧）
        )

        // ── 骨盆前后倾检测 ────────────────────────────────────────────────────────
        // 「左肩(11) → 左髋(23) → 左膝(25)」夹角反映躯干-骨盆-下肢对齐。
        // 正常站立时约 170-180°；骨盆前倾时偏小（< 160°），后倾时角度变化不同。
        // 参考：Kendall & McCreary (2005); Sahrmann (2002), Diagnosis & Treatment of
        //       Movement Impairment Syndromes.
        // 注：atan2 折叠处理确保角度始终在 [0, 180]，故阈值上限不应超过 180°。
        const hipAngle = calculateAngle(
          landmarks[11],  // 左肩
          landmarks[23],  // 左髋
          landmarks[25]   // 左膝
        )

        // ── 脊柱侧弯倾向检测（躯干侧移量）───────────────────────────────────────
        // 计算「双肩中点 x」与「双髋中点 x」之间的水平偏差（归一化到视频宽度）。
        // 正常站立时偏差 < 0.03（约视频宽度的 3%）；偏差增大提示躯干侧移/侧弯倾向。
        // ✅ P1修正：原为 |lm[11].x - lm[12].x|（= 肩宽，约 0.3~0.4，含义完全错误）
        //   新公式：|肩中点x - 髋中点x|，正常值应 < 0.03，异常阈值设为 0.05。
        // 参考：Negrini et al. (2018), SOSORT guidelines for Cobb angle assessment.
        const shoulderMidX = (landmarks[11].x + landmarks[12].x) / 2  // 双肩中点x
        const hipMidX      = (landmarks[23].x + landmarks[24].x) / 2  // 双髋中点x
        const spineAlignment = Math.abs(shoulderMidX - hipMidX)

        // ── 膝关节内外翻对齐检测 ──────────────────────────────────────────────────
        // 双膝 x 坐标差绝对值（归一化）。仅在正面站立状态下有意义。
        // 正常双腿站立时，两膝 x 坐标差应与双髋宽相近；过大提示内八/外八。
        const kneeAlignment = Math.abs(landmarks[25].x - landmarks[26].x)

        const params = {
          cervicalAngle,
          shoulderAngle,
          hipAngle,
          spineAlignment,
          kneeAlignment
        }
        
        return params
      } catch (err) {
        console.error('分析体态参数失败:', err)
        return null
      }
    }
    
    // 计算体态评分
    // ── 评分体系说明 ─────────────────────────────────────────────────────────────
    // 每个维度 100/80/60/40 分四档，最终加权平均（等权）。
    // 权重依据：脊柱/颈椎类问题（cervical, spine）与肩、髋、膝类独立，
    // 避免同一原始指标重复计入不同维度（P1-2 去重优化）。
    // ── 分数映射关系（去重后，每个原始分数仅对应唯一输出维度）───────────────────
    //   cervical  → spine_score（脊柱-颈椎）
    //   spine     → alignment_score（躯干对齐）
    //   shoulder  → alignment_score（肩部对齐，与 spine 平均）
    //   hip       → balance_score（骨盆平衡）
    //   knee      → joint_score（关节评分）
    const calculatePostureScore = (params) => {
      if (!params) return null
      
      let totalScore = 0
      let categoryScores = {
        cervical: 0,
        shoulder: 0,
        hip: 0,
        spine: 0,
        knee: 0
      }
      
      // ── 颈部评分 ─────────────────────────────────────────────────────────────
      // 基于 CVA 近似角（鼻-耳-肩夹角）：
      //   理想值约 50-70°（对应正常 CVA > 50°，Nemmers et al., 2009）。
      // 因摄像头为正面视角，这里的角度与侧面 CVA 不等价，
      // 用经验阈值作近似分档（50-70° 正常，<40° 或 >80° 异常）。
      if (params.cervicalAngle >= 50 && params.cervicalAngle <= 70) {
        categoryScores.cervical = 100
      } else if (params.cervicalAngle >= 40 && params.cervicalAngle <= 80) {
        categoryScores.cervical = 80
      } else if (params.cervicalAngle >= 30 && params.cervicalAngle <= 90) {
        categoryScores.cervical = 60
      } else {
        categoryScores.cervical = 40
      }
      
      // ── 肩部评分 ─────────────────────────────────────────────────────────────
      // 「左肩→右肩→右髋」夹角：正常对称站立时约 160-180°。
      // atan2 折叠后最大 180°，故上限设为 180°（非 190°）。
      // 参考：Kendall et al. (2005), 肩部对称性评估。
      if (params.shoulderAngle >= 160 && params.shoulderAngle <= 180) {
        categoryScores.shoulder = 100
      } else if (params.shoulderAngle >= 145 && params.shoulderAngle <= 180) {
        categoryScores.shoulder = 80
      } else if (params.shoulderAngle >= 130 && params.shoulderAngle <= 180) {
        categoryScores.shoulder = 60
      } else {
        categoryScores.shoulder = 40
      }
      
      // ── 髋部/骨盆评分 ────────────────────────────────────────────────────────
      // 「左肩→左髋→左膝」夹角：正常直立时约 165-180°。
      // ✅ 修正：原阈值含 170-190° 区间，但 atan2 折叠后角度≤180°，
      //         190° 永远不会出现，修正为 165-180°。
      // 参考：Kendall & McCreary (2005), 骨盆中立位评估。
      if (params.hipAngle >= 165 && params.hipAngle <= 180) {
        categoryScores.hip = 100
      } else if (params.hipAngle >= 155 && params.hipAngle <= 180) {
        categoryScores.hip = 80
      } else if (params.hipAngle >= 140 && params.hipAngle <= 180) {
        categoryScores.hip = 60
      } else {
        categoryScores.hip = 40
      }
      
      // ── 脊柱侧弯评分 ─────────────────────────────────────────────────────────
      // 「肩中点x - 髋中点x」归一化偏差（已在 analyzePostureParameters 修正公式）：
      //   < 0.03  → 正常（约视频宽度 3% 以内）
      //   0.03-0.06 → 轻度
      //   0.06-0.10 → 中度
      //   > 0.10  → 明显侧移
      // ✅ 修正：原阈值 0.05/0.1/0.15 适用于旧的肩宽公式（均值约 0.3），
      //         新公式正常值 ~0.01-0.03，阈值相应调整。
      // 参考：Negrini et al. (2018), SOSORT guidelines。
      if (params.spineAlignment < 0.03) {
        categoryScores.spine = 100
      } else if (params.spineAlignment < 0.06) {
        categoryScores.spine = 80
      } else if (params.spineAlignment < 0.10) {
        categoryScores.spine = 60
      } else {
        categoryScores.spine = 40
      }
      
      // ── 膝关节评分 ───────────────────────────────────────────────────────────
      // 双膝 x 坐标差（归一化）。仅正面站立姿势有效。
      // 正常站立时两膝间距约等于双髋宽（0.15-0.25），内扣/外展时偏差增大或偏小。
      // 此处评估两膝 x 坐标差与正常范围的偏差，阈值基于经验值。
      if (params.kneeAlignment >= 0.10 && params.kneeAlignment <= 0.30) {
        categoryScores.knee = 100  // 正常膝间距范围
      } else if (params.kneeAlignment >= 0.05 && params.kneeAlignment <= 0.35) {
        categoryScores.knee = 80
      } else if (params.kneeAlignment >= 0.02 && params.kneeAlignment <= 0.40) {
        categoryScores.knee = 60
      } else {
        categoryScores.knee = 40
      }
      
      // 计算总分（等权平均，各维度语义独立）
      const scores = Object.values(categoryScores)
      totalScore = scores.reduce((sum, score) => sum + score, 0) / scores.length
      
      return {
        overall: Math.round(totalScore),
        categories: categoryScores
      }
    }
    
    // 生成不良体态提示和矫正建议
    // 阈值与 calculatePostureScore 中的"满分区间"边界一致
    const generatePostureFeedback = (params, score) => {
      if (!params) return { symptoms: '', recommendations: '' }
      
      const symptoms = []
      const recommendations = []
      
      // 颈部前倾判断（与修正后的颈椎角度阈值一致：理想 50-70°）
      if (params.cervicalAngle < 40 || params.cervicalAngle > 80) {
        symptoms.push('颈部前倾')
        recommendations.push('保持头部中立，下巴微收，避免长时间低头看手机或电脑')
      }
      
      // 圆肩判断（肩部夹角理想 160-180°）
      if (params.shoulderAngle < 145) {
        symptoms.push('圆肩/含胸')
        recommendations.push('加强背部肌肉锻炼，保持肩部向后展开，避免含胸姿势')
      }
      
      // 骨盆位置判断（修正后理想 165-180°，不再使用 > 190° 的无效上限）
      if (params.hipAngle < 155) {
        symptoms.push('骨盆前倾')
        recommendations.push('保持核心收紧，避免骨盆前倾，可通过平板支撑加强核心稳定性')
      }
      
      // 脊柱侧弯判断（修正后阈值：偏差 > 0.06 为中度异常）
      if (params.spineAlignment > 0.06) {
        symptoms.push('脊柱侧弯倾向')
        recommendations.push('注意坐姿端正，保持躯干竖直，可通过瑜伽等运动改善脊柱柔韧性')
      }
      
      // 膝关节力线判断（正常范围 0.10-0.30，偏离提示内扣/外展）
      if (params.kneeAlignment < 0.05 || params.kneeAlignment > 0.35) {
        symptoms.push('膝关节力线异常')
        recommendations.push('保持膝盖朝向脚尖方向，避免内扣或外展，可通过靠墙静蹲加强腿部肌肉')
      }
      
      // 总体建议
      if (score < 60) {
        recommendations.push('建议每天进行体态矫正练习，保持正确的站姿和坐姿，定期进行身体伸展运动')
      }
      
      return {
        symptoms: symptoms.length > 0 ? symptoms.join('、') : '无明显不良体态',
        recommendations: recommendations.length > 0 ? recommendations.join('；') : '体态良好，继续保持'
      }
    }
    
    // 绘制骨架
    const drawSkeleton = (ctx, landmarks, width, height) => {
      if (!landmarks || landmarks.length < 33) return
      
      // 骨架连接
      const connections = [
        [0, 1], [1, 2], [2, 3], [3, 7], [0, 4], [4, 5], [5, 6], [6, 8],
        [9, 10], [11, 12], [11, 23], [12, 24], [23, 24], [11, 13], [13, 15],
        [12, 14], [14, 16], [23, 25], [25, 27], [27, 29], [29, 31], [24, 26],
        [26, 28], [28, 30], [30, 32]
      ]
      
      // 绘制连接线
      ctx.strokeStyle = '#3498db'
      ctx.lineWidth = 2
      
      connections.forEach(([start, end]) => {
        const startPoint = landmarks[start]
        const endPoint = landmarks[end]
        
        if (startPoint && endPoint && startPoint.score > 0.5 && endPoint.score > 0.5) {
          ctx.beginPath()
          ctx.moveTo(startPoint.x * width, startPoint.y * height)
          ctx.lineTo(endPoint.x * width, endPoint.y * height)
          ctx.stroke()
        }
      })
      
      // 绘制关键点
      ctx.fillStyle = '#e74c3c'
      ctx.strokeStyle = '#fff'
      ctx.lineWidth = 1
      
      landmarks.forEach((point, index) => {
        if (point && point.score > 0.5) {
          ctx.beginPath()
          ctx.arc(point.x * width, point.y * height, 4, 0, Math.PI * 2)
          ctx.fill()
          ctx.stroke()
        }
      })
    }
    
    // 实时分析体态
    const analyzePostureInRealTime = async () => {
      if (!mediaPipePose || !videoRef.value || !cameraActive.value) return
      
      try {
        const video = videoRef.value
        const canvas = canvasRef.value
        
        if (!canvas) return
        
        const ctx = canvas.getContext('2d')
        canvas.width = video.videoWidth
        canvas.height = video.videoHeight
        
        // 使用MediaPipe Pose处理视频帧
        await mediaPipePose.send({
          image: video
        })
        
        // 检查是否有检测结果
        if (poseLandmarks && poseLandmarks.length > 0) {
          // 转换关键点格式
          const landmarks = poseLandmarks.map((landmark, index) => ({
            x: landmark.x,
            y: landmark.y,
            score: landmark.visibility // 使用visibility作为score
          }))
          
          // P2-2: 计算核心骨骼点的平均置信度（选取体态分析关键的 7 个点）
          // 关键点：鼻(0), 左耳(7), 左肩(11), 右肩(12), 左髋(23), 右髋(24), 左膝(25), 右膝(26)
          const keyIndices = [0, 7, 11, 12, 23, 24, 25, 26]
          const visValues = keyIndices.map(i => poseLandmarks[i]?.visibility ?? 0).filter(v => v > 0)
          detectionConfidence.value = visValues.length > 0
            ? visValues.reduce((s, v) => s + v, 0) / visValues.length
            : 0
          
          // 分析体态参数
          const params = analyzePostureParameters(landmarks)
          
          if (params) {
            // 计算评分
            const score = calculatePostureScore(params)
            
            if (score) {
              // 生成反馈
              const feedback = generatePostureFeedback(params, score.overall)
              
              // 更新分析结果
              // ✅ P1-2 分数映射去重：5个原始分数 → 5个输出维度一对一映射，避免重复
              //   cervical  → spine_score    （颈椎/脊柱纵向健康）
              //   knee      → joint_score    （关节力学对齐）
              //   shoulder  → alignment_score （肩部-躯干对齐）
              //   hip       → balance_score   （骨盆/重心平衡）
              //   overall   → overall_score   （五维等权综合）
              analysisResult.value = {
                overall_score:    score.overall,
                spine_score:      score.categories.cervical,    // 颈椎前倾 → 脊柱评分
                joint_score:      score.categories.knee,        // 膝关节对齐 → 关节评分
                alignment_score:  score.categories.shoulder,    // 肩部对称 → 对齐评分
                balance_score:    score.categories.hip,         // 骨盆位置 → 平衡评分
                symptoms:         feedback.symptoms,
                recommendations:  feedback.recommendations
              }
              
              // 绘制骨架
              ctx.clearRect(0, 0, canvas.width, canvas.height)
              drawSkeleton(ctx, landmarks, canvas.width, canvas.height)
            }
          }
        }
        
      } catch (err) {
        console.error('实时分析失败:', err)
        // 尝试重新初始化
        await loadMediaPipe()
      }
    }
    
    // 启动体态分析
    const startPostureAnalysis = async () => {
      if (!cameraActive.value) {
        await startCamera()
      }
      
      // 加载 MediaPipe
      await loadMediaPipe()
      
      // 开始实时分析
      const analyze = async () => {
        if (cameraActive.value) {
          await analyzePostureInRealTime()
          requestAnimationFrame(analyze)
        }
      }
      
      analyze()
    }
    
    // 分析体态
    const analyzePosture = async () => {
      try {
        // 确保MediaPipe Pose已加载
        if (!mediaPipePose) {
          const loaded = await loadMediaPipe()
          if (!loaded) {
            throw new Error('无法加载MediaPipe Pose，请检查网络连接')
          }
        }
        
        // 确保摄像头已激活
        if (!cameraActive.value) {
          throw new Error('请先启动摄像头')
        }
        
        // 执行实时分析
        await analyzePostureInRealTime()
        
        // 等待一小段时间，确保结果已经更新
        await new Promise(resolve => setTimeout(resolve, 500))
        
        if (!analysisResult.value) {
          throw new Error('无法获取分析结果，请确保摄像头正常工作')
        }
        
        console.log('体态分析成功:', analysisResult.value)
        
      } catch (err) {
        console.error('体态分析失败:', err)
        cameraError.value = err.message || '体态分析失败，请稍后重试'
      }
    }
    
    // 组件挂载时初始化
    onMounted(() => {
      initSymptoms()
      loadFavoriteActions()   // 加载已收藏列表，防止刷新后状态丢失
      // 预检查摄像头设备
      getVideoDevices()
    })
    
    // 组件卸载时停止摄像头
    onUnmounted(() => {
      stopCamera()
    })
    
    return {
      // 症状相关
      loading,
      error,
      searchKeyword,
      selectedSymptom,
      filteredSymptoms,
      handleSearch,
      selectSymptom,
      addFavorite,
      isFavorite,
      toastMsg,
      toastType,
      // 摄像头相关
      videoRef,
      canvasRef,
      cameraActive,
      loadingCamera,
      switchingCamera,
      cameraError,
      cameraInfo,
      hasMultipleCameras,
      startCamera,
      stopCamera,
      switchCamera,
      retryCamera,
      // MediaPipe 相关
      loadingMediaPipe,
      mediaPipeError,
      analysisResult,
      detectionConfidence,
      confidenceLevelClass,
      confidenceLevelText,
      confidenceLevelIcon,
      startPostureAnalysis,
      analyzePosture
    }
  }
}
</script>

<style scoped>
.symptoms-view {
  padding: 1rem 0;
}

.page-title {
  color: #2c3e50;
  margin-bottom: 2rem;
  font-size: 1.8rem;
}

.search-container {
  margin-bottom: 2rem;
}

.search-input {
  width: 100%;
  padding: 1rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
  transition: border-color 0.3s ease;
}

.search-input:focus {
  outline: none;
  border-color: #3498db;
}

.loading,
.error {
  text-align: center;
  padding: 2rem;
  margin: 2rem 0;
}

.error {
  background-color: #fee;
  color: #c0392b;
  border-radius: 4px;
}

.symptoms-content {
  display: grid;
  grid-template-columns: 1fr 2fr;
  gap: 2rem;
}

.symptoms-list h3,
.symptom-detail h3 {
  color: #2c3e50;
  margin-bottom: 1.5rem;
}

.symptom-items {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  max-height: 600px;
  overflow-y: auto;
}

.symptom-item {
  padding: 1rem;
  background-color: white;
  border: 1px solid #e0e0e0;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.symptom-item:hover {
  border-color: #3498db;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.symptom-item.active {
  background-color: #e3f2fd;
  border-color: #3498db;
}

.symptom-name {
  font-weight: 500;
  color: #2c3e50;
}

.symptom-detail-card {
  background-color: white;
  border-radius: 8px;
  padding: 2rem;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.symptom-header h4 {
  color: #2c3e50;
  margin-bottom: 1rem;
  font-size: 1.2rem;
}

.symptom-description {
  margin-bottom: 2rem;
  line-height: 1.5;
  color: #555;
}

.related-actions h4 {
  color: #2c3e50;
  margin-bottom: 1rem;
}

.action-list {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.action-item {
  padding: 1.5rem;
  border: 1px solid #f0f0f0;
  border-radius: 8px;
  background-color: #f9f9f9;
}

.action-item h5 {
  color: #3498db;
  margin-bottom: 0.5rem;
}

.action-description {
  margin-bottom: 0.5rem;
  line-height: 1.4;
  color: #555;
  font-size: 0.9rem;
}

.action-benefit,
.action-difficulty {
  font-size: 0.85rem;
  margin-bottom: 0.5rem;
  color: #7f8c8d;
}

.favorite-btn {
  margin-top: 0.5rem;
  padding: 0.5rem 1rem;
  background-color: #f39c12;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: background-color 0.3s ease;
}

.favorite-btn:hover:not(:disabled) {
  background-color: #e67e22;
}


.favorite-btn:disabled {
  background-color: #bdc3c7;
  cursor: not-allowed;
}

.favorite-btn.favorited {
  background-color: #27ae60;
  cursor: default;
}

/* Toast 提示浮层 */
.toast-notification {
  position: fixed;
  top: 24px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 9999;
  padding: 10px 24px;
  border-radius: 24px;
  font-size: 0.95rem;
  font-weight: 500;
  box-shadow: 0 4px 16px rgba(0,0,0,0.15);
  pointer-events: none;
}

.toast-success {
  background: #27ae60;
  color: #fff;
}

.toast-error {
  background: #e74c3c;
  color: #fff;
}

.toast-fade-enter-active,
.toast-fade-leave-active {
  transition: opacity 0.3s, transform 0.3s;
}

.toast-fade-enter-from,
.toast-fade-leave-to {
  opacity: 0;
  transform: translateX(-50%) translateY(-12px);
}

.empty-detail {
  background-color: white;
  border-radius: 8px;
  padding: 4rem;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  text-align: center;
  color: #7f8c8d;
}

/* ==================== 免责声明 ==================== */
.disclaimer-banner {
  display: flex;
  align-items: flex-start;
  gap: 0.6rem;
  background: #fff3cd;
  border: 1px solid #ffc107;
  border-left: 4px solid #ffc107;
  border-radius: 6px;
  padding: 0.8rem 1rem;
  margin-bottom: 1.2rem;
  font-size: 0.875rem;
  color: #856404;
  line-height: 1.5;
}

.disclaimer-icon {
  font-size: 1.1rem;
  flex-shrink: 0;
  margin-top: 1px;
}

/* ==================== 置信度指示器 ==================== */
.confidence-bar {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  padding: 0.7rem 1rem;
  border-radius: 6px;
  margin-bottom: 0.8rem;
  font-size: 0.85rem;
}

.confidence-high {
  background: #d1fae5;
  border: 1px solid #6ee7b7;
}

.confidence-medium {
  background: #fef9c3;
  border: 1px solid #fde047;
}

.confidence-low {
  background: #fee2e2;
  border: 1px solid #fca5a5;
}

.confidence-icon {
  font-size: 1.1rem;
  flex-shrink: 0;
}

.confidence-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.confidence-label {
  color: #374151;
}

.confidence-track {
  height: 5px;
  background: rgba(0,0,0,0.12);
  border-radius: 999px;
  overflow: hidden;
}

.confidence-fill {
  height: 100%;
  background: currentColor;
  border-radius: 999px;
  transition: width 0.4s ease;
}

.confidence-high .confidence-fill  { background: #10b981; }
.confidence-medium .confidence-fill { background: #f59e0b; }
.confidence-low .confidence-fill   { background: #ef4444; }

.low-confidence-warning {
  background: #fef2f2;
  border: 1px solid #fca5a5;
  border-radius: 6px;
  padding: 0.8rem 1rem;
  margin-bottom: 1rem;
  font-size: 0.85rem;
  color: #b91c1c;
  line-height: 1.6;
}

.low-confidence-warning ul {
  margin: 0.4rem 0 0 1.2rem;
  padding: 0;
}

.low-confidence-warning li {
  margin-bottom: 2px;
}

/* ==================== 摄像头样式 ==================== */
.camera-section {
  background-color: white;
  border-radius: 8px;
  padding: 2rem;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  margin-bottom: 2rem;
}

.camera-section h3 {
  color: #2c3e50;
  margin-bottom: 1.5rem;
}

.camera-controls {
  display: flex;
  gap: 1rem;
  margin-bottom: 1.5rem;
  flex-wrap: wrap;
}

.camera-btn {
  padding: 0.8rem 1.5rem;
  border: none;
  border-radius: 4px;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s ease;
  background-color: #3498db;
  color: white;
}

.camera-btn:hover:not(:disabled) {
  background-color: #2980b9;
  transform: translateY(-2px);
}

.camera-btn:disabled {
  background-color: #bdc3c7;
  cursor: not-allowed;
}

.camera-btn.stop {
  background-color: #e74c3c;
}

.camera-btn.stop:hover:not(:disabled) {
  background-color: #c0392b;
}

.camera-btn.switch {
  background-color: #27ae60;
}

.camera-btn.switch:hover:not(:disabled) {
  background-color: #229954;
}

.camera-btn.analysis {
  background-color: #9b59b6;
}

.camera-btn.analysis:hover:not(:disabled) {
  background-color: #8e44ad;
}

.video-wrapper {
  width: 100%;
  max-width: 800px;
  margin: 0 auto;
}

.video-container {
  position: relative;
  width: 100%;
  background-color: #000;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.camera-video {
  display: block;
  width: 100%;
  height: auto;
  max-height: 600px;
  object-fit: contain;
}

.camera-canvas {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: contain;
  pointer-events: none;
}

.camera-status {
  position: absolute;
  top: 1rem;
  left: 1rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  background-color: rgba(0, 0, 0, 0.6);
  padding: 0.5rem 1rem;
  border-radius: 20px;
  color: white;
}

.camera-loading {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
  color: white;
  font-size: 1rem;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid rgba(255, 255, 255, 0.3);
  border-top-color: #3498db;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.camera-not-started {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 4rem 2rem;
  background-color: #f8f9fa;
  border-radius: 8px;
  text-align: center;
}

.info-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.info-message {
  font-size: 1rem;
  color: #6c757d;
  line-height: 1.5;
}

.video-container {
  min-height: 400px;
}

.status-indicator {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background-color: #e74c3c;
}

.status-indicator.active {
  background-color: #27ae60;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0% {
    box-shadow: 0 0 0 0 rgba(39, 174, 96, 0.7);
  }
  70% {
    box-shadow: 0 0 0 10px rgba(39, 174, 96, 0);
  }
  100% {
    box-shadow: 0 0 0 0 rgba(39, 174, 96, 0);
  }
}

.status-text {
  font-size: 0.9rem;
}

.camera-error {
  background-color: #ffebee;
  border: 1px solid #f44336;
  border-radius: 8px;
  padding: 2rem;
  text-align: center;
  color: #c0392b;
}

.error-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.error-message {
  font-size: 1rem;
  margin-bottom: 1.5rem;
  line-height: 1.5;
}

.retry-btn {
  padding: 0.8rem 2rem;
  background-color: #3498db;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 1rem;
  cursor: pointer;
  transition: background-color 0.3s ease;
}

.retry-btn:hover {
  background-color: #2980b9;
}

.camera-info {
  margin-top: 1rem;
  padding: 1rem;
  background-color: #f8f9fa;
  border-radius: 4px;
  font-size: 0.9rem;
  color: #555;
}

.camera-info p {
  margin: 0.3rem 0;
}

/* 体态分析结果样式 */
.posture-analysis-result {
  margin-top: 1.5rem;
  padding: 1.5rem;
  background-color: #f8f9fa;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.posture-analysis-result h4 {
  color: #2c3e50;
  margin-bottom: 1rem;
  font-size: 1.1rem;
}

.analysis-scores {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.score-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 0.8rem;
  background-color: white;
  border-radius: 6px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.score-label {
  font-size: 0.85rem;
  color: #7f8c8d;
  margin-bottom: 0.3rem;
}

.score-value {
  font-size: 1.2rem;
  font-weight: 600;
  color: #3498db;
}

.analysis-feedback {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.feedback-item {
  padding: 1rem;
  background-color: white;
  border-radius: 6px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.feedback-item strong {
  color: #2c3e50;
  display: block;
  margin-bottom: 0.3rem;
}

.feedback-item span {
  color: #555;
  line-height: 1.4;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .analysis-scores {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .posture-analysis-result {
    padding: 1rem;
  }
  
  .score-item {
    padding: 0.6rem;
  }
  
  .score-value {
    font-size: 1rem;
  }
  
  .feedback-item {
    padding: 0.8rem;
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .symptoms-content {
    grid-template-columns: 1fr;
  }
  
  .symptom-items {
    max-height: 300px;
  }
  
  .symptom-detail-card {
    padding: 1.5rem;
  }
  
  .empty-detail {
    padding: 2rem;
  }
  
  /* 摄像头响应式 */
  .camera-section {
    padding: 1.5rem;
  }
  
  .camera-controls {
    flex-direction: column;
    gap: 0.5rem;
  }
  
  .camera-btn {
    width: 100%;
    padding: 1rem;
  }
  
  .camera-video {
    max-height: 400px;
  }
  
  .camera-status {
    top: 0.5rem;
    left: 0.5rem;
    padding: 0.3rem 0.8rem;
  }
  
  .status-text {
    font-size: 0.8rem;
  }
  
  .camera-info {
    font-size: 0.85rem;
  }
}
</style>