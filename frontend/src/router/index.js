import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
  {
    path: '/',
    redirect: '/login'
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/Register.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('../views/Dashboard.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        redirect: '/dashboard/chat'
      },
      {
        path: 'chat',
        name: 'Chat',
        component: () => import('../views/Chat.vue')
      },
      {
        path: 'news',
        name: 'News',
        component: () => import('../views/News.vue')
      },
      {
        path: 'news/:id',
        name: 'NewsDetail',
        component: () => import('../views/NewsDetail.vue')
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('../views/Profile.vue')
      },
      {
        path: 'digital-human',
        name: 'DigitalHuman',
        component: () => import('../views/DigitalHuman.vue')
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore()
  
  // 检查是否需要认证
  if (to.meta.requiresAuth) {
    // 获取当前token
    const currentToken = authStore.getCurrentToken()
    
    if (!currentToken) {
      console.log('没有token，跳转到登录页')
      next('/login')
      return
    }
    
    // 如果有token但没有用户信息，尝试获取用户信息
    if (!authStore.user) {
      try {
        console.log('尝试获取用户信息...')
        const result = await authStore.fetchUserProfile()
        if (!result.success) {
          console.log('获取用户信息失败，清除token并跳转到登录页')
          authStore.logout()
          next('/login')
          return
        }
        console.log('获取用户信息成功')
      } catch (error) {
        console.error('路由守卫获取用户信息失败:', error)
        authStore.logout()
        next('/login')
        return
      }
    }
  }
  
  // 如果已登录用户访问登录或注册页面，重定向到仪表板
  const currentToken = authStore.getCurrentToken()
  if ((to.path === '/login' || to.path === '/register') && currentToken) {
    next('/dashboard')
    return
  }
  
  next()
})

export default router 