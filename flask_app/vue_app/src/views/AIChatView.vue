<template>
  <div class="ai-chat-page">
    <div class="page-header">
      <h1 class="page-title">🤖 AI 健康助手</h1>
      <p class="page-subtitle">智能问答，解答您的健康疑问</p>
    </div>

    <div class="chat-container">
      <div class="chat-messages" ref="messagesContainer">
        <div v-if="messages.length === 0" class="welcome-message">
          <div class="welcome-icon">🤖</div>
          <h3>您好！我是您的 AI 健康助手</h3>
          <p>我可以帮您解答以下问题：</p>
          <ul class="welcome-list">
            <li>🩺 常见疾病的症状与预防</li>
            <li>💊 药物使用注意事项</li>
            <li>🏃 运动健身建议</li>
            <li>🥗 营养饮食指导</li>
            <li>🧘 心理健康支持</li>
            <li>📋 健康指标解读</li>
          </ul>
          <p class="welcome-tip">请注意：AI 助手仅供参考，如有健康问题请咨询专业医生</p>
        </div>

        <div
          v-for="(msg, index) in messages"
          :key="index"
          class="message"
          :class="msg.role"
        >
          <div class="message-avatar">
            <span v-if="msg.role === 'user'">👤</span>
            <span v-else>🤖</span>
          </div>
          <div class="message-content">
            <div class="message-bubble">
              <pre class="message-text">{{ msg.content }}</pre>
            </div>
            <div class="message-time">{{ msg.time }}</div>
          </div>
        </div>

        <div v-if="isTyping" class="message assistant">
          <div class="message-avatar">🤖</div>
          <div class="message-content">
            <div class="message-bubble typing">
              <span class="typing-dot"></span>
              <span class="typing-dot"></span>
              <span class="typing-dot"></span>
            </div>
          </div>
        </div>
      </div>

      <div class="chat-input-area">
        <div class="quick-questions">
          <button
            v-for="q in quickQuestions"
            :key="q"
            class="quick-btn"
            @click="sendQuickQuestion(q)"
          >
            {{ q }}
          </button>
        </div>
        <div class="input-wrapper">
          <textarea
            v-model="inputMessage"
            class="chat-input"
            placeholder="输入您的问题..."
            rows="1"
            @keydown.enter.exact.prevent="sendMessage"
            @input="autoResize"
          ></textarea>
          <button
            class="send-btn"
            @click="sendMessage"
            :disabled="!inputMessage.trim() || isTyping"
          >
            <span>发送</span>
            <span class="send-icon">➤</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, nextTick } from 'vue'
import axios from 'axios'

export default {
  name: 'AIChatView',
  setup() {
    const messages = ref([])
    const inputMessage = ref('')
    const isTyping = ref(false)
    const messagesContainer = ref(null)

    const quickQuestions = [
      '感冒了怎么办？',
      '如何提高免疫力？',
      '每天应该喝多少水？',
      '睡眠不好怎么改善？',
      '久坐族如何锻炼？',
      '健康饮食建议'
    ]

    const scrollToBottom = () => {
      nextTick(() => {
        if (messagesContainer.value) {
          messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
        }
      })
    }

    const formatTime = () => {
      const now = new Date()
      return now.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
    }

    const autoResize = (e) => {
      const textarea = e.target
      textarea.style.height = 'auto'
      textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px'
    }

    const sendQuickQuestion = (question) => {
      inputMessage.value = question
      sendMessage()
    }

    const sendMessage = async () => {
      const content = inputMessage.value.trim()
      if (!content || isTyping.value) return

      messages.value.push({
        role: 'user',
        content,
        time: formatTime()
      })

      inputMessage.value = ''
      isTyping.value = true
      scrollToBottom()

      try {
        const response = await axios.post('/api/ai/chat', {
          message: content
        })

        messages.value.push({
          role: 'assistant',
          content: response.data.reply || response.data.message || '抱歉，我现在无法回答您的问题。',
          time: formatTime()
        })
      } catch (error) {
        console.error('AI Chat error:', error)
        let errorMessage = '抱歉，服务暂时不可用，请稍后重试。'

        if (error.response?.status === 401) {
          errorMessage = '请先登录后再使用 AI 助手。'
        } else if (error.response?.data?.message) {
          errorMessage = error.response.data.message
        }

        messages.value.push({
          role: 'assistant',
          content: errorMessage,
          time: formatTime()
        })
      } finally {
        isTyping.value = false
        scrollToBottom()
      }
    }

    return {
      messages,
      inputMessage,
      isTyping,
      messagesContainer,
      quickQuestions,
      sendMessage,
      sendQuickQuestion,
      autoResize
    }
  }
}
</script>

<style scoped>
.ai-chat-page {
  max-width: 900px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 24px;
}

.page-title {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.page-subtitle {
  font-size: 14px;
  color: var(--text-secondary);
}

.chat-container {
  background: white;
  border-radius: 16px;
  box-shadow: var(--shadow-sm);
  display: flex;
  flex-direction: column;
  height: calc(100vh - 200px);
  min-height: 500px;
  overflow: hidden;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.welcome-message {
  text-align: center;
  padding: 40px 20px;
  color: var(--text-secondary);
}

.welcome-icon {
  font-size: 64px;
  margin-bottom: 16px;
}

.welcome-message h3 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 12px;
}

.welcome-message p {
  font-size: 14px;
  margin-bottom: 8px;
}

.welcome-list {
  list-style: none;
  padding: 0;
  margin: 16px 0;
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
  text-align: left;
  max-width: 400px;
  margin-left: auto;
  margin-right: auto;
}

.welcome-list li {
  padding: 8px 12px;
  background: var(--color-gray-50);
  border-radius: 8px;
  font-size: 13px;
}

.welcome-tip {
  font-size: 12px;
  color: var(--color-primary-600);
  background: var(--color-primary-50);
  padding: 8px 16px;
  border-radius: 8px;
  display: inline-block;
  margin-top: 16px;
}

.message {
  display: flex;
  gap: 12px;
  max-width: 80%;
}

.message.user {
  align-self: flex-end;
  flex-direction: row-reverse;
}

.message.assistant {
  align-self: flex-start;
}

.message-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--color-gray-100);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  flex-shrink: 0;
}

.message.user .message-avatar {
  background: var(--color-primary-100);
}

.message.assistant .message-avatar {
  background: var(--color-primary-50);
}

.message-content {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.message.user .message-content {
  align-items: flex-end;
}

.message-bubble {
  padding: 12px 16px;
  border-radius: 16px;
  max-width: 100%;
}

.message.user .message-bubble {
  background: var(--color-primary-600);
  color: white;
  border-bottom-right-radius: 4px;
}

.message.assistant .message-bubble {
  background: var(--color-gray-100);
  color: var(--text-primary);
  border-bottom-left-radius: 4px;
}

.message-text {
  font-family: var(--font-sans);
  font-size: 14px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
  margin: 0;
}

.message-time {
  font-size: 11px;
  color: var(--text-secondary);
}

.typing {
  display: flex;
  gap: 4px;
  padding: 12px 16px;
}

.typing-dot {
  width: 8px;
  height: 8px;
  background: var(--text-secondary);
  border-radius: 50%;
  animation: typing 1.4s infinite;
}

.typing-dot:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-dot:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes typing {
  0%, 60%, 100% {
    transform: translateY(0);
    opacity: 0.4;
  }
  30% {
    transform: translateY(-4px);
    opacity: 1;
  }
}

.chat-input-area {
  border-top: 1px solid var(--border-color);
  padding: 16px 24px;
  background: white;
}

.quick-questions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 12px;
}

.quick-btn {
  padding: 6px 12px;
  background: var(--color-gray-100);
  border: 1px solid var(--border-color);
  border-radius: 16px;
  font-size: 12px;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.quick-btn:hover {
  background: var(--color-primary-50);
  border-color: var(--color-primary-200);
  color: var(--color-primary-700);
}

.input-wrapper {
  display: flex;
  gap: 12px;
  align-items: flex-end;
}

.chat-input {
  flex: 1;
  padding: 12px 16px;
  border: 1px solid var(--border-color);
  border-radius: 12px;
  font-size: 14px;
  font-family: var(--font-sans);
  resize: none;
  min-height: 44px;
  max-height: 120px;
  line-height: 1.5;
}

.chat-input:focus {
  outline: none;
  border-color: var(--color-primary-400);
  box-shadow: 0 0 0 3px var(--color-primary-100);
}

.send-btn {
  padding: 12px 20px;
  background: var(--color-primary-600);
  color: white;
  border: none;
  border-radius: 12px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: all var(--transition-fast);
}

.send-btn:hover:not(:disabled) {
  background: var(--color-primary-700);
}

.send-btn:disabled {
  background: var(--color-gray-300);
  cursor: not-allowed;
}

.send-icon {
  font-size: 12px;
}

@media (max-width: 640px) {
  .chat-container {
    height: calc(100vh - 160px);
    border-radius: 0;
  }

  .message {
    max-width: 90%;
  }

  .welcome-list {
    grid-template-columns: 1fr;
  }

  .quick-questions {
    overflow-x: auto;
    flex-wrap: nowrap;
    padding-bottom: 8px;
  }

  .quick-btn {
    white-space: nowrap;
  }
}
</style>
