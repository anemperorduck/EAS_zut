<template>
  <div class="news-container">
    <div class="news-header">
      <div class="header-left">
        <h3>新闻公告</h3>
        <p>查看和发布校园新闻与公告</p>
      </div>
      <div class="header-right">
        <el-button type="primary" @click="showPublishDialog = true">
          <el-icon><Plus /></el-icon>
          发布公告
        </el-button>
      </div>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <el-select v-model="selectedCategory" placeholder="选择分类" clearable @change="handleCategoryChange">
        <el-option label="全部" value="" />
        <el-option label="通知公告" value="notice" />
        <el-option label="活动信息" value="activity" />
        <el-option label="学术讲座" value="academic" />
        <el-option label="其他" value="other" />
      </el-select>
    </div>

    <!-- 新闻列表 -->
    <div class="news-list">
      <el-card
        v-for="news in newsList"
        :key="news.id"
        class="news-item clickable-card"
        shadow="hover"
        @click="goToDetail(news.id)"
      >
        <div class="news-content">
          <div class="news-title">
            <h4>{{ news.title }}</h4>
            <el-tag :type="getCategoryType(news.category)" size="small">
              {{ getCategoryName(news.category) }}
            </el-tag>
          </div>
          <div class="news-text">{{ news.content }}</div>
          <div class="news-meta">
            <span class="author">发布者：{{ news.author }}</span>
            <span class="time">{{ formatTime(news.created_at) }}</span>
          </div>
        </div>
      </el-card>

      <!-- 空状态 -->
      <el-empty v-if="newsList.length === 0" description="暂无新闻公告" />
    </div>

    <!-- 分页 -->
    <div class="pagination-wrapper" v-if="total > 0">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[10, 20, 50]"
        :total="total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
      />
    </div>

    <!-- 发布对话框 -->
    <el-dialog
      v-model="showPublishDialog"
      title="发布公告"
      width="600px"
      @close="resetForm"
    >
      <el-form
        ref="publishForm"
        :model="publishData"
        :rules="publishRules"
        label-width="80px"
      >
        <el-form-item label="标题" prop="title">
          <el-input v-model="publishData.title" placeholder="请输入公告标题" />
        </el-form-item>
        
        <el-form-item label="分类" prop="category">
          <el-select v-model="publishData.category" placeholder="选择分类" style="width: 100%">
            <el-option label="通知公告" value="notice" />
            <el-option label="活动信息" value="activity" />
            <el-option label="学术讲座" value="academic" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="内容" prop="content">
          <el-input
            v-model="publishData.content"
            type="textarea"
            :rows="6"
            placeholder="请输入公告内容"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showPublishDialog = false">取消</el-button>
          <el-button type="primary" :loading="publishing" @click="handlePublish">
            发布
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import { useAuthStore } from '../stores/auth'
import { useRouter } from 'vue-router'

// 响应式数据
const newsList = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const selectedCategory = ref('')
const showPublishDialog = ref(false)
const publishing = ref(false)
const router = useRouter()

// 发布表单数据
const publishData = reactive({
  title: '',
  category: 'notice',
  content: ''
})

// 表单验证规则
const publishRules = {
  title: [
    { required: true, message: '请输入标题', trigger: 'blur' },
    { min: 2, max: 100, message: '标题长度在2到100个字符', trigger: 'blur' }
  ],
  category: [
    { required: true, message: '请选择分类', trigger: 'change' }
  ],
  content: [
    { required: true, message: '请输入内容', trigger: 'blur' },
    { min: 10, message: '内容不能少于10个字符', trigger: 'blur' }
  ]
}

const publishForm = ref()

// 获取新闻列表
const fetchNews = async () => {
  try {
    const params = {
      page: currentPage.value,
      per_page: pageSize.value
    }
    
    if (selectedCategory.value) {
      params.category = selectedCategory.value
    }
    
    const response = await axios.get('/api/news', { params })
    newsList.value = response.data.news
    total.value = response.data.total
  } catch (error) {
    ElMessage.error('获取新闻列表失败')
  }
}

// 处理分类变化
const handleCategoryChange = () => {
  currentPage.value = 1
  fetchNews()
}

// 处理分页大小变化
const handleSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
  fetchNews()
}

// 处理当前页变化
const handleCurrentChange = (page) => {
  currentPage.value = page
  fetchNews()
}

// 处理发布
const handlePublish = async () => {
  try {
    await publishForm.value.validate()
    publishing.value = true
    
    // 检查认证状态
    const authStore = useAuthStore()
    const currentToken = authStore.getCurrentToken()
    
    if (!currentToken) {
      ElMessage.error('请先登录')
      return
    }
    
    console.log('发布数据:', publishData)
    console.log('认证Token:', currentToken)
    
    const response = await axios.post('/api/news', publishData)
    
    ElMessage.success('发布成功')
    showPublishDialog.value = false
    resetForm()
    fetchNews()
  } catch (error) {
    console.error('发布错误:', error)
    if (error.response?.data?.error) {
      ElMessage.error(error.response.data.error)
    } else if (error.response?.status === 401) {
      ElMessage.error('登录已过期，请重新登录')
      // 可以在这里重定向到登录页面
    } else {
      ElMessage.error('发布失败')
    }
  } finally {
    publishing.value = false
  }
}

// 重置表单
const resetForm = () => {
  publishData.title = ''
  publishData.category = 'notice'
  publishData.content = ''
  publishForm.value?.resetFields()
}

// 获取分类名称
const getCategoryName = (category) => {
  const categoryMap = {
    notice: '通知公告',
    activity: '活动信息',
    academic: '学术讲座',
    other: '其他'
  }
  return categoryMap[category] || '其他'
}

// 获取分类标签类型
const getCategoryType = (category) => {
  const typeMap = {
    notice: 'primary',
    activity: 'success',
    academic: 'warning',
    other: 'info'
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

// 跳转到详情页
const goToDetail = (id) => {
  router.push({ name: 'NewsDetail', params: { id } })
}

// 组件挂载时获取数据
onMounted(() => {
  fetchNews()
})
</script>

<style scoped>
.news-container {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.news-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header-left h3 {
  color: #333;
  margin-bottom: 8px;
  font-size: 20px;
}

.header-left p {
  color: #666;
  font-size: 14px;
  margin: 0;
}

.filter-bar {
  margin-bottom: 20px;
}

.news-list {
  flex: 1;
  overflow-y: auto;
}

.news-item {
  margin-bottom: 16px;
  transition: transform 0.2s;
}

.news-item:hover {
  transform: translateY(-2px);
}

.clickable-card {
  cursor: pointer;
  transition: all 0.2s ease;
}

.clickable-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  border-color: #409eff;
}

.news-content {
  padding: 8px 0;
}

.news-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.news-title h4 {
  margin: 0;
  color: #333;
  font-size: 16px;
  font-weight: 600;
  flex: 1;
  margin-right: 12px;
}

.news-text {
  color: #666;
  font-size: 14px;
  line-height: 1.6;
  margin-bottom: 12px;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.news-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  color: #999;
}

.author {
  color: #409eff;
}

.pagination-wrapper {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}
</style> 