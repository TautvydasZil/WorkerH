import { ref } from 'vue'
import { useRouter } from 'vue-router'
import API, { setTokens, clearTokens, getAccessToken, getRefreshToken, decodeJwtPayload } from '../api'

const user = ref(null)

export function useAuth() {
  const router = useRouter()

  async function fetchMe() {
    try {
      const res = await API.get('/auth/me')
      user.value = res.data
    } catch {
      user.value = null
    }
  }

  async function login(username, password) {
    const res = await API.post('/auth/login', { username, password })
    const data = res.data
    setTokens(data.access_token, data.refresh_token)
    user.value = data.user || data
    const role = user.value.role
    if (role === 'admin') router.push('/admin')
    else if (role === 'manager') router.push('/manager')
    else router.push('/')
  }

  async function registerAccount(payload) {
    const res = await API.post('/auth/register', payload)
    const data = res.data
    if (data.access_token) {
      setTokens(data.access_token, data.refresh_token)
      user.value = data.user || data
    }
    return data
  }

  async function refreshSession() {
    const rt = getRefreshToken()
    const res = await API.post('/auth/refresh', rt ? { refresh_token: rt } : {})
    const data = res.data
    setTokens(data.access_token, data.refresh_token)
    if (data.user) user.value = data.user
    return data
  }

  async function logout() {
    try {
      const rt = getRefreshToken()
      await API.post('/auth/logout', rt ? { refresh_token: rt } : {})
    } catch {
      // ignore errors during logout cleanup
    } finally {
      clearTokens()
      user.value = null
      router.push('/login')
    }
  }

  function currentJwtClaims() {
    return decodeJwtPayload(getAccessToken())
  }

  return { user, fetchMe, login, registerAccount, refreshSession, logout, currentJwtClaims }
}
