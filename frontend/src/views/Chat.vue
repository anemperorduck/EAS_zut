<template>
  <div class="chat-container">
    <div class="chat-header">
      <h3>智能问答</h3>
      <p>选择咨询类别，与AI助手进行智能对话</p>
    </div>

    <div class="chat-content">
      <!-- 左侧：类别选择 -->
      <div class="category-panel">
        <h4>咨询类别</h4>
        <el-menu
          :default-active="selectedCategory"
          class="category-menu"
          @select="handleCategorySelect"
        >
          <el-menu-item
            v-for="category in categories"
            :key="category.id"
            :index="category.id"
          >
            <el-icon><ChatDotRound /></el-icon>
            <span>{{ category.name }}</span>
          </el-menu-item>
        </el-menu>
      </div>

      <!-- 右侧：聊天区域 -->
      <div class="chat-panel">
        <!-- 动态问答上传表单，仅在shangchuan分类下显示 -->
        <div v-if="selectedCategory === 'shangchuan'" class="dynamic-qa-upload" style="margin-bottom: 16px;">
          <el-input v-model="dynamicQaQuestion" placeholder="请输入要上传的问题" style="margin-bottom: 8px;" />
          <el-input v-model="dynamicQaAnswer" placeholder="请输入要上传的答案" type="textarea" :rows="3" style="margin-bottom: 8px;" />
          <el-button type="primary" :loading="uploading" @click="handleDynamicQaUpload">上传</el-button>
          <div v-if="dynamicQaUploadResult" style="margin-top: 8px; color: #67c23a;">{{ dynamicQaUploadResult }}</div>
        </div>
        <!-- 聊天记录和输入框（非shangchuan分类下显示） -->
        <div v-if="selectedCategory !== 'shangchuan'">
          <div class="chat-messages" ref="messagesContainer">
            <div
              v-for="message in chatMessages"
              :key="message.id"
              :class="['message', message.type]"
            >
              <div class="message-avatar">
                <el-avatar
                  :size="32"
                  :icon="message.type === 'user' ? 'User' : 'Service'"
                  :color="message.type === 'user' ? '#409eff' : '#67c23a'"
                />
              </div>
              <div class="message-content">
                <div v-if="message.type === 'ai'" :id="'ai-message-' + message.id" class="message-text" v-html="renderMarkdown(message.content)"></div>
                <div v-else class="message-text">{{ message.content }}</div>
                <div class="message-time">{{ formatTime(message.timestamp) }}</div>
              </div>
            </div>
            <!-- 加载状态 -->
            <div v-if="loading" class="message ai">
              <div class="message-avatar">
                <el-avatar size="32" icon="Service" color="#67c23a" />
              </div>
              <div class="message-content">
                <div class="message-text">
                  <el-icon class="is-loading"><Loading /></el-icon>
                  正在思考中...
                </div>
              </div>
            </div>
          </div>
          <div class="chat-input">
            <el-input
              v-model="inputMessage"
              type="textarea"
              :rows="3"
              placeholder="请输入您的问题..."
              :disabled="loading"
              @keydown.enter.prevent="handleSendMessage"
            />
            <div class="input-actions">
              <el-button
                type="primary"
                :loading="loading"
                :disabled="!inputMessage.trim()"
                @click="handleSendMessage"
              >
                发送
              </el-button>
              <el-button @click="clearChat">清空对话</el-button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, nextTick, watch } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import { marked } from 'marked'

// 响应式数据
const categories = ref([])
const selectedCategory = ref('general')
const inputMessage = ref('')
const loading = ref(false)
const chatMessages = ref([])
const messagesContainer = ref()
const dynamicQaMode = ref('query')
const dynamicQaQuestion = ref('')
const dynamicQaAnswer = ref('')
const uploading = ref(false)
const dynamicQaUploadResult = ref('')

// 获取咨询类别
const fetchCategories = async () => {
  try {
    const response = await axios.get('/api/categories')
    categories.value = response.data.categories
  } catch (error) {
    ElMessage.error('获取咨询类别失败')
  }
}

// 处理类别选择
const handleCategorySelect = (index) => {
  selectedCategory.value = index
  // 可以在这里添加类别切换的逻辑
}

// 发送消息
const handleSendMessage = async () => {
  if (!inputMessage.value.trim() || loading.value) return

  const userMessage = {
    id: Date.now(),
    type: 'user',
    content: inputMessage.value,
    timestamp: new Date()
  }

  chatMessages.value.push(userMessage)
  const message = inputMessage.value
  inputMessage.value = ''
  loading.value = true

  await nextTick()
  scrollToBottom()

  const aiMessage = {
    id: Date.now() + 1,
    type: 'ai',
    content: '',
    timestamp: new Date()
  }
  chatMessages.value.push(aiMessage)

  // 等待DOM更新，以便能获取到ai-message元素
  await nextTick()
  
  const aiMessageElement = document.getElementById('ai-message-' + aiMessage.id)
  if (!aiMessageElement) {
    console.error("无法找到AI消息元素进行流式渲染")
    loading.value = false
    return
  }

  // 使用SSE方式请求
  const question = encodeURIComponent(message)
  const category = selectedCategory.value
  const token = localStorage.getItem('token') || ''
  const url = `http://127.0.0.1:5000/api/chat_sse?question=${question}&category=${category}&token=${token}`
  
  const eventSource = new window.EventSource(url)
  let aiContent = ''

  eventSource.onmessage = function(event) {
    if (event.data === '[DONE]') {
      eventSource.close()
      loading.value = false
      aiMessage.timestamp = new Date()
      // 最后用最终内容更新一次响应式数据，以保持状态一致
      let html = marked.parse(aiContent)
      html = html.replace(/(<img [^>]+>)/g, '$1<br>')
      aiMessage.content = aiContent
      aiMessageElement.innerHTML = html
      return
    }
    aiContent += event.data
    // 渲染时将所有图片Markdown后都加<br>
    let html = marked.parse(aiContent)
    html = html.replace(/(<img [^>]+>)/g, '$1<br>')
    aiMessageElement.innerHTML = html
    scrollToBottom()
  }

  eventSource.onerror = function(err) {
    eventSource.close()
    loading.value = false
    aiMessageElement.innerHTML += '\n[SSE连接关闭或出错]'
    scrollToBottom()
  }
}

// 清空对话
const clearChat = () => {
  chatMessages.value = []
}

// 滚动到底部
const scrollToBottom = () => {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

// 格式化时间
const formatTime = (timestamp) => {
  return new Date(timestamp).toLocaleTimeString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 监听消息变化，自动滚动
watch(chatMessages, () => {
  nextTick(() => {
    scrollToBottom()
  })
}, { deep: true })

// 组件挂载时获取类别
onMounted(() => {
  fetchCategories()
})

// 监听类别切换，切回xueke时默认query模式
watch(selectedCategory, (val) => {
  if (val === 'xueke') {
    dynamicQaMode.value = 'query'
  }
})

const handleDynamicQaUpload = async () => {
  if (!dynamicQaQuestion.value.trim() || !dynamicQaAnswer.value.trim()) {
    ElMessage.warning('请填写问题和答案')
    return
  }
  uploading.value = true
  dynamicQaUploadResult.value = ''
  try {
    const token = localStorage.getItem('token') || ''
    const res = await axios.post('/api/dynamic_qa/upload', {
      question: dynamicQaQuestion.value,
      answer: dynamicQaAnswer.value
    }, {
      headers: { Authorization: `Bearer ${token}` }
    })
    dynamicQaUploadResult.value = '上传成功，模型返回: ' + (res.data.model_response || '无')
    dynamicQaQuestion.value = ''
    dynamicQaAnswer.value = ''
  } catch (e) {
    dynamicQaUploadResult.value = '上传失败: ' + (e.response?.data?.error || e.message)
  } finally {
    uploading.value = false
  }
}

const renderMarkdown = (text) => marked.parse(text || '')
</script>

<style scoped>
.chat-container {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.chat-header {
  margin-bottom: 20px;
}

.chat-header h3 {
  color: #333;
  margin-bottom: 8px;
  font-size: 20px;
}

.chat-header p {
  color: #666;
  font-size: 14px;
  margin: 0;
}

.chat-content {
  flex: 1;
  display: flex;
  gap: 20px;
  min-height: 0;
}

.category-panel {
  width: 250px;
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.category-panel h4 {
  margin-bottom: 16px;
  color: #333;
  font-size: 16px;
}

.category-menu {
  border-right: none;
}

.category-menu .el-menu-item {
  height: 44px;
  line-height: 44px;
  font-size: 14px;
  border-radius: 6px;
  margin-bottom: 4px;
}

.category-menu .el-menu-item:hover {
  background-color: #ecf5ff;
}

.category-menu .el-menu-item.is-active {
  background-color: #409eff;
  color: #fff;
}

.chat-panel {
  flex: 1;
  background: #fff;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.chat-messages {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  max-height: 500px;
}

.message {
  display: flex;
  margin-bottom: 20px;
  align-items: flex-start;
}

.message.user {
  flex-direction: row-reverse;
}

.message-avatar {
  margin: 0 12px;
  flex-shrink: 0;
}

.message-content {
  max-width: 30%;
}

.message.user .message-content {
  text-align: right;
}

.message-text {
  background: #f4f4f5;
  padding: 12px 16px;
  border-radius: 12px;
  font-size: 14px;
  line-height: 1.5;
  word-wrap: break-word;
}

.message.user .message-text {
  background: #409eff;
  color: #fff;
}

.message.ai .message-text {
  background: #f0f9ff;
  color: #333;
}

.message-time {
  font-size: 12px;
  color: #999;
  margin-top: 4px;
}

.message.user .message-time {
  text-align: right;
}

.chat-input {
  padding: 20px;
  border-top: 1px solid #e4e7ed;
}

.input-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 12px;
}

/* 滚动条样式 */
.chat-messages::-webkit-scrollbar {
  width: 6px;
}

.chat-messages::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

.chat-messages::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.chat-messages::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

/* 统一AI消息Markdown图片大小 */
.message-text :deep(img) {
  max-width: 120px;
  max-height: 120px;
  width: auto;
  height: auto;
  display: inline-block;
  border-radius: 8px;
  margin: 4px 0;
}
</style> 