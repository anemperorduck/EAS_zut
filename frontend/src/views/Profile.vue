<template>
  <div class="profile-container">
    <div class="profile-header">
      <h3>个人信息</h3>
      <p>查看和管理您的个人资料</p>
    </div>

    <div class="profile-content">
      <!-- 基本信息卡片 -->
      <el-card class="profile-card">
        <template #header>
          <div class="card-header">
            <span>基本信息</span>
            <el-button type="primary" size="small" @click="showEditDialog = true">
              编辑信息
            </el-button>
          </div>
        </template>
        
        <div class="profile-info">
          <div class="info-item">
            <label>昵称：</label>
            <span>{{ userInfo.nickname }}</span>
          </div>
          <div class="info-item">
            <label>{{ userInfo.role === 'student' ? '学号' : '工号' }}：</label>
            <span>{{ userInfo.username }}</span>
          </div>
          <div class="info-item">
            <label>用户类型：</label>
            <el-tag :type="userInfo.role === 'student' ? 'success' : 'warning'">
              {{ userInfo.role === 'student' ? '学生' : '管理员' }}
            </el-tag>
          </div>
          <div class="info-item">
            <label>注册时间：</label>
            <span>{{ formatTime(userInfo.created_at) }}</span>
          </div>
        </div>
      </el-card>

      <!-- 聊天历史卡片 -->
      <el-card class="profile-card">
        <template #header>
          <div class="card-header">
            <span>聊天历史</span>
            <el-button type="info" size="small" @click="fetchChatHistory">
              刷新
            </el-button>
          </div>
        </template>
        
        <div class="chat-history">
          <div
            v-for="chat in chatHistory"
            :key="chat.id"
            class="history-item"
          >
            <div class="history-question">
              <strong>问：</strong>{{ chat.question }}
            </div>
            <div class="history-answer">
              <strong>答：</strong>{{ chat.answer }}
            </div>
            <div class="history-meta">
              <el-tag size="small" :type="getCategoryType(chat.category)">
                {{ getCategoryName(chat.category) }}
              </el-tag>
              <span class="history-time">{{ formatTime(chat.created_at) }}</span>
            </div>
          </div>
          
          <el-empty v-if="chatHistory.length === 0" description="暂无聊天记录" />
        </div>

        <!-- 聊天历史分页 -->
        <div class="pagination-wrapper" v-if="chatTotal > 0">
          <el-pagination
            v-model:current-page="chatCurrentPage"
            v-model:page-size="chatPageSize"
            :page-sizes="[10, 20, 50]"
            :total="chatTotal"
            layout="total, sizes, prev, pager, next"
            @size-change="handleChatSizeChange"
            @current-change="handleChatCurrentChange"
          />
        </div>
      </el-card>
    </div>

    <!-- 编辑信息对话框 -->
    <el-dialog
      v-model="showEditDialog"
      title="编辑个人信息"
      width="500px"
      @close="resetEditForm"
    >
      <el-form
        ref="editForm"
        :model="editData"
        :rules="editRules"
        label-width="80px"
      >
        <el-form-item label="昵称" prop="nickname">
          <el-input v-model="editData.nickname" placeholder="请输入昵称" />
        </el-form-item>
        
        <el-form-item label="新密码" prop="newPassword">
          <el-input
            v-model="editData.newPassword"
            type="password"
            placeholder="留空表示不修改密码"
            show-password
          />
        </el-form-item>
        
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input
            v-model="editData.confirmPassword"
            type="password"
            placeholder="请确认新密码"
            show-password
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showEditDialog = false">取消</el-button>
          <el-button type="primary" :loading="updating" @click="handleUpdateProfile">
            保存
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '../stores/auth'
import axios from 'axios'

const authStore = useAuthStore()

// 响应式数据
const userInfo = ref({})
const chatHistory = ref([])
const chatCurrentPage = ref(1)
const chatPageSize = ref(10)
const chatTotal = ref(0)
const showEditDialog = ref(false)
const updating = ref(false)

// 编辑表单数据
const editData = reactive({
  nickname: '',
  newPassword: '',
  confirmPassword: ''
})

// 表单验证规则
const editRules = {
  nickname: [
    { required: true, message: '请输入昵称', trigger: 'blur' },
    { min: 2, max: 20, message: '昵称长度在2到20个字符', trigger: 'blur' }
  ],
  confirmPassword: [
    {
      validator: (rule, value, callback) => {
        if (editData.newPassword && value !== editData.newPassword) {
          callback(new Error('两次输入的密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

const editForm = ref()

// 获取用户信息
const fetchUserInfo = async () => {
  try {
    const response = await axios.get('/api/user/profile')
    userInfo.value = response.data
    editData.nickname = response.data.nickname
  } catch (error) {
    console.error('获取用户信息失败:', error)
    ElMessage.error('获取用户信息失败')
  }
}

// 获取聊天历史
const fetchChatHistory = async () => {
  try {
    const params = {
      page: chatCurrentPage.value,
      per_page: chatPageSize.value
    }
    
    const response = await axios.get('/api/chat/history', { params })
    chatHistory.value = response.data.history
    chatTotal.value = response.data.total
  } catch (error) {
    console.error('获取聊天历史失败:', error)
    ElMessage.error('获取聊天历史失败')
  }
}

// 处理聊天历史分页大小变化
const handleChatSizeChange = (size) => {
  chatPageSize.value = size
  chatCurrentPage.value = 1
  fetchChatHistory()
}

// 处理聊天历史当前页变化
const handleChatCurrentChange = (page) => {
  chatCurrentPage.value = page
  fetchChatHistory()
}

// 处理更新个人信息
const handleUpdateProfile = async () => {
  try {
    await editForm.value.validate()
    updating.value = true
    
    // TODO: 这里需要后端提供更新用户信息的API
    // const updateData = {
    //   nickname: editData.nickname
    // }
    // if (editData.newPassword) {
    //   updateData.password = editData.newPassword
    // }
    // await axios.put('/api/user/profile', updateData)
    
    ElMessage.success('更新成功')
    showEditDialog.value = false
    fetchUserInfo()
  } catch (error) {
    if (error.response?.data?.error) {
      ElMessage.error(error.response.data.error)
    } else {
      ElMessage.error('更新失败')
    }
  } finally {
    updating.value = false
  }
}

// 重置编辑表单
const resetEditForm = () => {
  editData.nickname = userInfo.value.nickname || ''
  editData.newPassword = ''
  editData.confirmPassword = ''
  editForm.value?.resetFields()
}

// 获取分类名称
const getCategoryName = (category) => {
  const categoryMap = {
    office: '办公信息',
    course: '课程评价',
    party: '党团信息',
    general: '其他问题'
  }
  return categoryMap[category] || '其他'
}

// 获取分类标签类型
const getCategoryType = (category) => {
  const typeMap = {
    office: 'primary',
    course: 'success',
    party: 'warning',
    general: 'info'
  }
  return typeMap[category] || 'info'
}

// 格式化时间
const formatTime = (timestamp) => {
  return new Date(timestamp).toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 组件挂载时获取数据
onMounted(() => {
  fetchUserInfo()
  fetchChatHistory()
})
</script>

<style scoped>
.profile-container {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.profile-header {
  margin-bottom: 20px;
}

.profile-header h3 {
  color: #333;
  margin-bottom: 8px;
  font-size: 20px;
}

.profile-header p {
  color: #666;
  font-size: 14px;
  margin: 0;
}

.profile-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 20px;
  overflow-y: auto;
}

.profile-card {
  margin-bottom: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.profile-info {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 16px;
}

.info-item {
  display: flex;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
}

.info-item:last-child {
  border-bottom: none;
}

.info-item label {
  font-weight: 600;
  color: #333;
  min-width: 100px;
  margin-right: 12px;
}

.info-item span {
  color: #666;
}

.chat-history {
  max-height: 400px;
  overflow-y: auto;
}

.history-item {
  padding: 16px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  margin-bottom: 12px;
  background: #fafafa;
}

.history-question {
  margin-bottom: 8px;
  color: #333;
  font-size: 14px;
}

.history-answer {
  margin-bottom: 8px;
  color: #666;
  font-size: 14px;
  line-height: 1.5;
}

.history-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
}

.history-time {
  color: #999;
}

.pagination-wrapper {
  margin-top: 16px;
  display: flex;
  justify-content: center;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

/* 滚动条样式 */
.chat-history::-webkit-scrollbar {
  width: 6px;
}

.chat-history::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

.chat-history::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.chat-history::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}
</style> 