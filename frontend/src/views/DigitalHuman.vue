<template>
  <div class="digital-human-container">
    <div class="digital-human-header">
      <h3>数字人</h3>
      <p>与虚拟校园助手进行互动交流</p>
    </div>

    <div class="digital-human-content">
      <!-- 数字人展示区域 -->
      <div class="avatar-section">
        <div class="avatar-container">
          <div class="avatar-placeholder">
            <el-icon size="120" color="#409eff"><Avatar /></el-icon>
            <p>数字人形象</p>
          </div>
          <div class="avatar-status">
            <el-tag :type="isOnline ? 'success' : 'info'" size="small">
              {{ isOnline ? '在线' : '离线' }}
            </el-tag>
          </div>
        </div>
        
        <div class="avatar-controls">
          <el-button type="primary" @click="toggleConnection">
            {{ isOnline ? '断开连接' : '连接数字人' }}
          </el-button>
          <el-button @click="resetAvatar">重置</el-button>
        </div>
      </div>

      <!-- 交互区域 -->
      <div class="interaction-section">
        <!-- 语音控制 -->
        <div class="voice-control">
          <h4>语音交互</h4>
          <div class="voice-buttons">
            <el-button
              :type="isRecording ? 'danger' : 'primary'"
              size="large"
              circle
              @click="toggleRecording"
              :disabled="!isOnline"
            >
              <el-icon><Microphone /></el-icon>
            </el-button>
            <span class="voice-status">{{ voiceStatus }}</span>
          </div>
        </div>

        <!-- 文字交互 -->
        <div class="text-interaction">
          <h4>文字交互</h4>
          <div class="text-input-area">
            <el-input
              v-model="textInput"
              type="textarea"
              :rows="3"
              placeholder="输入您想对数字人说的话..."
              :disabled="!isOnline"
            />
            <div class="text-actions">
              <el-button
                type="primary"
                :disabled="!textInput.trim() || !isOnline"
                @click="sendTextMessage"
              >
                发送
              </el-button>
              <el-button @click="clearText">清空</el-button>
            </div>
          </div>
        </div>

        <!-- 对话记录 -->
        <div class="conversation-log">
          <h4>对话记录</h4>
          <div class="log-container" ref="logContainer">
            <div
              v-for="message in conversationLog"
              :key="message.id"
              :class="['log-message', message.type]"
            >
              <div class="message-avatar">
                <el-avatar
                  :size="24"
                  :icon="message.type === 'user' ? 'User' : 'Service'"
                  :color="message.type === 'user' ? '#409eff' : '#67c23a'"
                />
              </div>
              <div class="message-content">
                <div class="message-text">{{ message.content }}</div>
                <div class="message-time">{{ formatTime(message.timestamp) }}</div>
              </div>
            </div>
            
            <el-empty v-if="conversationLog.length === 0" description="暂无对话记录" />
          </div>
        </div>
      </div>

      <!-- 功能面板 -->
      <div class="feature-panel">
        <h4>功能菜单</h4>
        <div class="feature-grid">
          <div
            v-for="feature in features"
            :key="feature.id"
            class="feature-item"
            @click="activateFeature(feature)"
          >
            <el-icon size="24" :color="feature.color">
              <component :is="feature.icon" />
            </el-icon>
            <span>{{ feature.name }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, watch } from 'vue'
import { ElMessage } from 'element-plus'

// 响应式数据
const isOnline = ref(false)
const isRecording = ref(false)
const textInput = ref('')
const conversationLog = ref([])
const voiceStatus = ref('点击开始录音')
const logContainer = ref()

// 功能列表
const features = ref([
  {
    id: 'campus-guide',
    name: '校园导览',
    icon: 'Location',
    color: '#409eff',
    description: '了解校园布局和重要地点'
  },
  {
    id: 'schedule',
    name: '课程安排',
    icon: 'Calendar',
    color: '#67c23a',
    description: '查看课程表和时间安排'
  },
  {
    id: 'library',
    name: '图书馆',
    icon: 'Reading',
    color: '#e6a23c',
    description: '图书查询和借阅服务'
  },
  {
    id: 'canteen',
    name: '食堂信息',
    icon: 'Food',
    color: '#f56c6c',
    description: '食堂菜单和营业时间'
  },
  {
    id: 'transport',
    name: '交通出行',
    icon: 'Van',
    color: '#909399',
    description: '校园交通和周边出行'
  },
  {
    id: 'emergency',
    name: '紧急联系',
    icon: 'Phone',
    color: '#f56c6c',
    description: '紧急情况联系方式'
  }
])

// 切换连接状态
const toggleConnection = () => {
  isOnline.value = !isOnline.value
  if (isOnline.value) {
    ElMessage.success('数字人已连接')
    addSystemMessage('数字人已上线，可以开始交流了！')
  } else {
    ElMessage.info('数字人已断开连接')
    addSystemMessage('数字人已下线')
  }
}

// 重置数字人
const resetAvatar = () => {
  conversationLog.value = []
  textInput.value = ''
  if (isRecording.value) {
    isRecording.value = false
    voiceStatus.value = '点击开始录音'
  }
  ElMessage.success('数字人已重置')
}

// 切换录音状态
const toggleRecording = () => {
  if (!isOnline.value) return
  
  isRecording.value = !isRecording.value
  if (isRecording.value) {
    voiceStatus.value = '正在录音...'
    // TODO: 实现实际的录音功能
    setTimeout(() => {
      if (isRecording.value) {
        isRecording.value = false
        voiceStatus.value = '录音完成'
        addUserMessage('语音输入：你好，数字人！')
        setTimeout(() => {
          addSystemMessage('你好！我是校园数字人助手，有什么可以帮助您的吗？')
        }, 1000)
      }
    }, 3000)
  } else {
    voiceStatus.value = '点击开始录音'
  }
}

// 发送文字消息
const sendTextMessage = () => {
  if (!textInput.value.trim() || !isOnline.value) return
  
  addUserMessage(textInput.value)
  const message = textInput.value
  textInput.value = ''
  
  // 模拟数字人回复
  setTimeout(() => {
    const responses = [
      '我理解您的问题，让我为您详细解答...',
      '这是一个很好的问题，根据我的了解...',
      '我可以帮您查询相关信息，请稍等...',
      '根据校园规定，这个问题的答案是...',
      '我建议您可以这样处理...'
    ]
    const randomResponse = responses[Math.floor(Math.random() * responses.length)]
    addSystemMessage(randomResponse)
  }, 1000)
}

// 清空文字输入
const clearText = () => {
  textInput.value = ''
}

// 激活功能
const activateFeature = (feature) => {
  if (!isOnline.value) {
    ElMessage.warning('请先连接数字人')
    return
  }
  
  addUserMessage(`我想了解${feature.name}相关信息`)
  setTimeout(() => {
    addSystemMessage(`好的，我来为您介绍${feature.name}。${feature.description}`)
  }, 1000)
}

// 添加用户消息
const addUserMessage = (content) => {
  const message = {
    id: Date.now(),
    type: 'user',
    content,
    timestamp: new Date()
  }
  conversationLog.value.push(message)
  scrollToBottom()
}

// 添加系统消息
const addSystemMessage = (content) => {
  const message = {
    id: Date.now() + 1,
    type: 'system',
    content,
    timestamp: new Date()
  }
  conversationLog.value.push(message)
  scrollToBottom()
}

// 滚动到底部
const scrollToBottom = () => {
  nextTick(() => {
    if (logContainer.value) {
      logContainer.value.scrollTop = logContainer.value.scrollHeight
    }
  })
}

// 格式化时间
const formatTime = (timestamp) => {
  return new Date(timestamp).toLocaleTimeString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 监听对话记录变化，自动滚动
watch(conversationLog, () => {
  scrollToBottom()
}, { deep: true })

// 组件挂载时的初始化
onMounted(() => {
  // 可以在这里添加一些初始化逻辑
})
</script>

<style scoped>
.digital-human-container {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.digital-human-header {
  margin-bottom: 20px;
}

.digital-human-header h3 {
  color: #333;
  margin-bottom: 8px;
  font-size: 20px;
}

.digital-human-header p {
  color: #666;
  font-size: 14px;
  margin: 0;
}

.digital-human-content {
  flex: 1;
  display: grid;
  grid-template-columns: 300px 1fr 250px;
  gap: 20px;
  min-height: 0;
}

.avatar-section {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  align-items: center;
}

.avatar-container {
  position: relative;
  margin-bottom: 20px;
}

.avatar-placeholder {
  width: 200px;
  height: 200px;
  border: 2px dashed #e4e7ed;
  border-radius: 50%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: #fafafa;
  margin-bottom: 12px;
}

.avatar-placeholder p {
  margin: 8px 0 0 0;
  color: #999;
  font-size: 14px;
}

.avatar-status {
  text-align: center;
}

.avatar-controls {
  display: flex;
  flex-direction: column;
  gap: 12px;
  width: 100%;
}

.interaction-section {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.voice-control h4,
.text-interaction h4,
.conversation-log h4 {
  color: #333;
  margin-bottom: 12px;
  font-size: 16px;
}

.voice-buttons {
  display: flex;
  align-items: center;
  gap: 16px;
}

.voice-status {
  color: #666;
  font-size: 14px;
}

.text-input-area {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.text-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
}

.conversation-log {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.log-container {
  flex: 1;
  overflow-y: auto;
  max-height: 300px;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  padding: 12px;
  background: #fafafa;
}

.log-message {
  display: flex;
  margin-bottom: 12px;
  align-items: flex-start;
}

.log-message.user {
  flex-direction: row-reverse;
}

.message-avatar {
  margin: 0 8px;
  flex-shrink: 0;
}

.message-content {
  max-width: 80%;
}

.log-message.user .message-content {
  text-align: right;
}

.message-text {
  background: #fff;
  padding: 8px 12px;
  border-radius: 8px;
  font-size: 14px;
  line-height: 1.4;
  word-wrap: break-word;
  border: 1px solid #e4e7ed;
}

.log-message.user .message-text {
  background: #409eff;
  color: #fff;
  border-color: #409eff;
}

.log-message.system .message-text {
  background: #67c23a;
  color: #fff;
  border-color: #67c23a;
}

.message-time {
  font-size: 12px;
  color: #999;
  margin-top: 4px;
}

.log-message.user .message-time {
  text-align: right;
}

.feature-panel {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.feature-panel h4 {
  color: #333;
  margin-bottom: 16px;
  font-size: 16px;
}

.feature-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.3s;
}

.feature-item:hover {
  background: #f5f7fa;
  border-color: #409eff;
  transform: translateY(-1px);
}

.feature-item span {
  color: #333;
  font-size: 14px;
}

/* 滚动条样式 */
.log-container::-webkit-scrollbar {
  width: 6px;
}

.log-container::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

.log-container::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.log-container::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .digital-human-content {
    grid-template-columns: 250px 1fr 200px;
  }
}

@media (max-width: 768px) {
  .digital-human-content {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  
  .avatar-section {
    order: 1;
  }
  
  .interaction-section {
    order: 2;
  }
  
  .feature-panel {
    order: 3;
  }
}
</style> 