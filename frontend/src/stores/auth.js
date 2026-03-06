import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'

export const useAuthStore = defineStore('auth', () => {
  // 状态
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || null)
  const loading = ref(false)

  // 计算属性
  const isAuthenticated = computed(() => !!token.value)

  // 获取当前token（从localStorage）
  const getCurrentToken = () => {
    const currentToken = localStorage.getItem('token')
    if (currentToken !== token.value) {
      token.value = currentToken
    }
    return currentToken
  }

  // 登录
  const login = async (username, password) => {
    try {
      loading.value = true
      const response = await axios.post('/api/login', {
        username,
        password
      })
      
      const { access_token, user: userData } = response.data
      
      console.log('Auth Store - 收到的access_token:', access_token)
      console.log('Auth Store - 收到的userData:', userData)
      
      token.value = access_token
      user.value = userData
      localStorage.setItem('token', access_token)
      
      console.log('Auth Store - 保存后的token:', token.value)
      console.log('Auth Store - localStorage中的token:', localStorage.getItem('token'))
      
      return { success: true }
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.error || '登录失败'
      }
    } finally {
      loading.value = false
    }
  }

  // 注册
  const register = async (nickname, username, password, role) => {
    try {
      loading.value = true
      const response = await axios.post('/api/register', {
        nickname,
        username,
        password,
        role
      })
      
      return { success: true, message: response.data.message }
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.error || '注册失败'
      }
    } finally {
      loading.value = false
    }
  }

  // 获取用户信息
  const fetchUserProfile = async () => {
    try {
      const response = await axios.get('/api/user/profile')
      user.value = response.data
      return { success: true }
    } catch (error) {
      console.error('获取用户信息失败:', error)
      return {
        success: false,
        error: error.response?.data?.error || '获取用户信息失败'
      }
    }
  }

  // 登出
  const logout = () => {
    token.value = null
    user.value = null
    localStorage.removeItem('token')
  }

  return {
    user,
    token,
    loading,
    isAuthenticated,
    getCurrentToken,
    login,
    register,
    fetchUserProfile,
    logout
  }
}) 