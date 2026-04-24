import { createContext, useContext, useState, useEffect } from 'react'
import { jwtDecode } from 'jwt-decode'
import api from '../services/api'

const AuthContext = createContext()

export function useAuth() {
  return useContext(AuthContext)
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const [isAuthenticated, setIsAuthenticated] = useState(false)

  useEffect(() => {
    checkAuth()
  }, [])

  const checkAuth = async () => {
    const accessToken = localStorage.getItem('accessToken')
    const refreshToken = localStorage.getItem('refreshToken')

    if (!accessToken || !refreshToken) {
      setLoading(false)
      return
    }

    try {
      // Check if token is expired
      const decoded = jwtDecode(accessToken)
      const currentTime = Date.now() / 1000

      if (decoded.exp < currentTime) {
        // Token expired, try to refresh
        await refreshAccessToken()
      } else {
        // Token valid, get user info
        await fetchUser()
      }
    } catch (error) {
      console.error('Auth check failed:', error)
      logout()
    } finally {
      setLoading(false)
    }
  }

  const fetchUser = async () => {
    try {
      const response = await api.get('/auth/me/')
      setUser(response.data)
      setIsAuthenticated(true)
    } catch (error) {
      console.error('Failed to fetch user:', error)
      logout()
    }
  }

  const refreshAccessToken = async () => {
    const refreshToken = localStorage.getItem('refreshToken')
    if (!refreshToken) {
      logout()
      return
    }

    try {
      const response = await api.post('/auth/refresh/', {
        refresh: refreshToken
      })
      
      const { access } = response.data
      localStorage.setItem('accessToken', access)
      await fetchUser()
    } catch (error) {
      console.error('Token refresh failed:', error)
      logout()
    }
  }

  const login = async (username, password) => {
    try {
      const response = await api.post('/auth/login/', {
        username,
        password
      })

      const { access, refresh, user: userData } = response.data

      localStorage.setItem('accessToken', access)
      localStorage.setItem('refreshToken', refresh)
      
      setUser(userData)
      setIsAuthenticated(true)
      
      return { success: true }
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.detail || 'Login failed. Please try again.'
      }
    }
  }

  const register = async (userData) => {
    try {
      const response = await api.post('/auth/register/', userData)
      return { success: true, data: response.data }
    } catch (error) {
      return {
        success: false,
        error: error.response?.data || 'Registration failed. Please try again.'
      }
    }
  }

  const logout = () => {
    localStorage.removeItem('accessToken')
    localStorage.removeItem('refreshToken')
    setUser(null)
    setIsAuthenticated(false)
  }

  const hasRole = (role) => {
    return user?.role === role
  }

  const isAdmin = () => user?.role === 'admin'
  const isStudent = () => user?.role === 'student'
  const isFaculty = () => user?.role === 'faculty'
  const isFinance = () => user?.role === 'finance'
  const isLibrary = () => user?.role === 'library'

  const value = {
    user,
    isAuthenticated,
    loading,
    login,
    logout,
    register,
    hasRole,
    isAdmin,
    isStudent,
    isFaculty,
    isFinance,
    isLibrary,
    refreshAccessToken
  }

  return (
    <AuthContext.Provider value={value}>
      {!loading && children}
    </AuthContext.Provider>
  )
}
