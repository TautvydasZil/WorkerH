import axios from 'axios'
import router from './router'

const ACCESS_KEY = 'wh_access_token'
const REFRESH_KEY = 'wh_refresh_token'

export function getAccessToken() {
  return localStorage.getItem(ACCESS_KEY) || ''
}

export function getRefreshToken() {
  return localStorage.getItem(REFRESH_KEY) || ''
}

export function setTokens(accessToken, refreshToken) {
  if (accessToken) localStorage.setItem(ACCESS_KEY, accessToken)
  if (refreshToken) localStorage.setItem(REFRESH_KEY, refreshToken)
}

export function clearTokens() {
  localStorage.removeItem(ACCESS_KEY)
  localStorage.removeItem(REFRESH_KEY)
}

export function decodeJwtPayload(token) {
  if (!token || !token.includes('.')) return null
  try {
    const base64Url = token.split('.')[1]
    const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/')
    const jsonPayload = decodeURIComponent(
      atob(base64)
        .split('')
        .map((c) => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
        .join('')
    )
    return JSON.parse(jsonPayload)
  } catch {
    return null
  }
}

const API = axios.create({
  baseURL: import.meta.env.VITE_API_BASE || '/api',
  withCredentials: true,
})

API.interceptors.request.use((config) => {
  const token = getAccessToken()
  if (token && !config.headers.Authorization) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

let refreshPromise = null

API.interceptors.response.use(
  (res) => res,
  async (err) => {
    const original = err.config
    const status = err.response?.status
    const url = original?.url || ''

    const isAuthEndpoint =
      url.includes('/auth/login') ||
      url.includes('/auth/register') ||
      url.includes('/auth/refresh')

    if (status === 401 && original && !original._retry && !isAuthEndpoint) {
      const rt = getRefreshToken()
      if (!rt) {
        clearTokens()
        if (router.currentRoute.value.meta?.requiresAuth) {
          router.push('/login')
        }
        return Promise.reject(err)
      }

      original._retry = true
      try {
        if (!refreshPromise) {
          refreshPromise = axios
            .post(
              `${API.defaults.baseURL}/auth/refresh`,
              { refresh_token: rt },
              { withCredentials: true }
            )
            .finally(() => {
              refreshPromise = null
            })
        }
        const refreshRes = await refreshPromise
        const { access_token, refresh_token } = refreshRes.data || {}
        if (access_token) {
          setTokens(access_token, refresh_token)
          original.headers = original.headers || {}
          original.headers.Authorization = `Bearer ${access_token}`
          return API(original)
        }
      } catch {
        clearTokens()
        if (router.currentRoute.value.meta?.requiresAuth) {
          router.push('/login')
        }
      }
    }

    return Promise.reject(err)
  }
)

export default API
