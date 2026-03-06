import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import App from './App.vue'
import router from './router'
import axios from 'axios'

// 设置axios默认配置
axios.defaults.baseURL = 'http://localhost:5000'
axios.defaults.timeout = 10000

const app = createApp(App)

// 注册所有图标
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

// 添加axios请求拦截器
axios.interceptors.request.use(
  (config) => {
    // 从localStorage获取token
    const token = localStorage.getItem('token')
    console.log('请求拦截器 - Token:', token)
    console.log('请求URL:', config.url)
    console.log('请求方法:', config.method)
    
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
      console.log('设置认证头:', config.headers.Authorization)
    } else {
      console.log('没有找到token')
      delete config.headers.Authorization
    }
    
    // 打印完整的请求头
    console.log('完整请求头:', config.headers)
    
    return config
  },
  (error) => {
    console.error('请求拦截器错误:', error)
    return Promise.reject(error)
  }
)

// 添加axios响应拦截器
axios.interceptors.response.use(
  (response) => {
    console.log('响应成功:', response.config.url, response.status)
    return response
  },
  (error) => {
    console.error('响应错误:', error.config?.url, error.response?.status, error.response?.data)
    
    if (error.response?.status === 401) {
      console.log('检测到401错误，清除token并跳转登录页')
      
      // 检查是否是获取用户信息的请求，如果是则不自动跳转
      const isProfileRequest = error.config?.url?.includes('/api/user/profile')
      const isChatHistoryRequest = error.config?.url?.includes('/api/chat/history')
      
      if (!isProfileRequest && !isChatHistoryRequest) {
        // Token过期或无效，清除本地存储并跳转到登录页
        localStorage.removeItem('token')
        window.location.href = '/login'
      } else {
        console.log('用户信息或聊天历史请求失败，不自动跳转')
      }
    }
    return Promise.reject(error)
  }
)

app.use(createPinia())
app.use(router)
app.use(ElementPlus)

app.mount('#app') 