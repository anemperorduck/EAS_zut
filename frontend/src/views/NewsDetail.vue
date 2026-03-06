<template>
  <div class="news-detail-container">
    <!-- 返回按钮 -->
    <div class="back-button">
      <el-button @click="$router.go(-1)" icon="ArrowLeft">
        返回
      </el-button>
    </div>

    <!-- 新闻详情 -->
    <div v-if="newsDetail" class="news-content">
      <el-card class="news-card">
        <div class="news-header">
          <h1 class="news-title">{{ newsDetail.title }}</h1>
          <div class="news-meta">
            <el-tag :type="getCategoryType(newsDetail.category)" size="small">
              {{ getCategoryName(newsDetail.category) }}
            </el-tag>
            <span class="author">发布者：{{ newsDetail.author }}</span>
            <span class="time">{{ formatTime(newsDetail.created_at) }}</span>
          </div>
        </div>
        
        <div class="news-body">
          <p class="news-text">{{ newsDetail.content }}</p>
        </div>
      </el-card>

      <!-- 评论区 -->
      <el-card class="comments-card">
        <template #header>
          <div class="comments-header">
            <span>评论区 ({{ newsDetail.comments?.length || 0 }})</span>
          </div>
        </template>

        <!-- 发表评论 -->
        <div class="comment-form">
          <el-input
            v-model="commentContent"
            type="textarea"
            :rows="3"
            placeholder="写下你的评论..."
            maxlength="500"
            show-word-limit
          />
          <div class="comment-actions">
            <el-button 
              type="primary" 
              @click="submitComment"
              :loading="submitting"
              :disabled="!commentContent.trim()"
            >
              发表评论
            </el-button>
          </div>
        </div>

        <!-- 评论列表 -->
        <div class="comments-list">
          <div v-if="newsDetail.comments && newsDetail.comments.length > 0">
            <div 
              v-for="comment in newsDetail.comments" 
              :key="comment.id"
              class="comment-item"
            >
              <div class="comment-header">
                <span class="comment-author">{{ comment.author }}</span>
                <span class="comment-time">{{ formatTime(comment.created_at) }}</span>
              </div>
              <div class="comment-content">
                {{ comment.content }}
              </div>
            </div>
          </div>
          <el-empty v-else description="暂无评论" />
        </div>
      </el-card>
    </div>

    <!-- 加载状态 -->
    <div v-else-if="loading" class="loading">
      <el-skeleton :rows="10" animated />
    </div>

    <!-- 错误状态 -->
    <div v-else class="error">
      <el-result
        icon="error"
        title="加载失败"
        sub-title="无法加载新闻详情"
      >
        <template #extra>
          <el-button type="primary" @click="fetchNewsDetail">重试</el-button>
        </template>
      </el-result>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const route = useRoute()
const newsDetail = ref(null)
const loading = ref(true)
const commentContent = ref('')
const submitting = ref(false)

// 获取新闻详情
const fetchNewsDetail = async () => {
  try {
    loading.value = true
    const newsId = route.params.id
    const response = await axios.get(`/api/news/${newsId}`)
    newsDetail.value = response.data
  } catch (error) {
    console.error('获取新闻详情失败:', error)
    ElMessage.error('获取新闻详情失败')
  } finally {
    loading.value = false
  }
}

// 提交评论
const submitComment = async () => {
  if (!commentContent.value.trim()) {
    ElMessage.warning('请输入评论内容')
    return
  }

  try {
    submitting.value = true
    const newsId = route.params.id
    const response = await axios.post(`/api/news/${newsId}/comments`, {
      content: commentContent.value
    })
    
    ElMessage.success('评论成功')
    commentContent.value = ''
    
    // 重新获取新闻详情以更新评论列表
    await fetchNewsDetail()
  } catch (error) {
    console.error('提交评论失败:', error)
    if (error.response?.data?.error) {
      ElMessage.error(error.response.data.error)
    } else {
      ElMessage.error('提交评论失败')
    }
  } finally {
    submitting.value = false
  }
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

onMounted(() => {
  fetchNewsDetail()
})
</script>

<style scoped>
.news-detail-container {
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;
}

.back-button {
  margin-bottom: 20px;
}

.news-card {
  margin-bottom: 20px;
}

.news-header {
  margin-bottom: 20px;
}

.news-title {
  font-size: 24px;
  font-weight: bold;
  color: #333;
  margin-bottom: 12px;
}

.news-meta {
  display: flex;
  align-items: center;
  gap: 12px;
  color: #666;
  font-size: 14px;
}

.news-body {
  margin-top: 20px;
}

.news-text {
  font-size: 16px;
  line-height: 1.8;
  color: #333;
  white-space: pre-wrap;
}

.comments-card {
  margin-top: 20px;
}

.comments-header {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.comment-form {
  margin-bottom: 30px;
}

.comment-actions {
  margin-top: 12px;
  display: flex;
  justify-content: flex-end;
}

.comments-list {
  margin-top: 20px;
}

.comment-item {
  padding: 16px 0;
  border-bottom: 1px solid #f0f0f0;
}

.comment-item:last-child {
  border-bottom: none;
}

.comment-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.comment-author {
  font-weight: 600;
  color: #409eff;
  font-size: 14px;
}

.comment-time {
  color: #999;
  font-size: 12px;
}

.comment-content {
  color: #333;
  line-height: 1.6;
  font-size: 14px;
}

.loading {
  padding: 40px;
}

.error {
  padding: 40px;
}
</style> 