<template>
  <div class="auth-shell">
    <header class="auth-header">
      <div class="auth-header-inner">
        <span class="auth-logo">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true">
            <circle cx="12" cy="12" r="9" />
            <path d="M12 7v5l3.5 2" stroke-linecap="round" stroke-linejoin="round" />
          </svg>
          <strong>WorkerH</strong>
        </span>
        <ThemeToggle />
      </div>
    </header>

    <main class="auth-main">
      <div class="login-card">
        <div class="auth-banner">
          <img
            src="/images/auth-illustration.svg"
            alt="Darbuotojų darbo laiko apskaitos ir saugaus prisijungimo iliustracija"
            width="480"
            height="200"
            class="auth-img"
          />
        </div>

        <h1>Darbuotojų Apskaita</h1>

        <!-- Forgot password mode -->
        <template v-if="forgotMode">
          <p class="subtitle">Įveskite el. paštą — atsiųsime atkūrimo nuorodą</p>
          <form @submit.prevent="sendReset">
            <div class="field">
              <label for="reset-email">El. paštas</label>
              <input id="reset-email" v-model="resetEmail" type="email" required autocomplete="email" />
            </div>
            <p v-if="resetMsg" class="info">{{ resetMsg }}</p>
            <p v-if="resetError" class="error">{{ resetError }}</p>
            <button type="submit" :disabled="resetLoading">
              {{ resetLoading ? 'Siunčiama…' : 'Siųsti nuorodą' }}
            </button>
          </form>
          <button type="button" class="text-btn" @click="forgotMode = false">← Grįžti į prisijungimą</button>
        </template>

        <!-- Login mode -->
        <template v-else>
          <p class="subtitle">Prisijunkite prie savo paskyros (JWT sesija)</p>
          <form @submit.prevent="handleSubmit">
            <div class="field">
              <label for="login-username">Vartotojo vardas</label>
              <input
                id="login-username"
                v-model="username"
                type="text"
                required
                autocomplete="username"
                autocapitalize="none"
                spellcheck="false"
              />
            </div>
            <div class="field">
              <label for="login-password">Slaptažodis</label>
              <input
                id="login-password"
                v-model="password"
                type="password"
                required
                autocomplete="current-password"
              />
            </div>
            <p v-if="error" class="error" role="alert">{{ error }}</p>
            <button type="submit" :disabled="loading">
              <span v-if="loading" class="wh-spinner"></span>
              {{ loading ? 'Jungiamasi…' : 'Prisijungti' }}
            </button>
          </form>

          <div class="auth-links-row">
            <button type="button" class="text-btn" @click="openForgot">Pamiršote slaptažodį?</button>
          </div>
        </template>
      </div>
    </main>

    <footer class="auth-footer">
      <span>WorkerH REST API + JWT</span>
      <span>·</span>
      <a href="/api/docs" target="_blank" rel="noopener">OpenAPI / Swagger</a>
    </footer>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useAuth } from '../composables/useAuth'
import { useToast } from '../composables/useToast'
import API from '../api'
import ThemeToggle from '../components/ThemeToggle.vue'

const { login } = useAuth()
const toast = useToast()

const username = ref('')
const password = ref('')
const error    = ref('')
const loading  = ref(false)

const forgotMode  = ref(false)
const resetEmail  = ref('')
const resetMsg    = ref('')
const resetError  = ref('')
const resetLoading = ref(false)

async function handleSubmit() {
  error.value   = ''
  loading.value = true
  try {
    await login(username.value, password.value)
    toast.success('Sėkmingai prisijungta!')
  } catch (e) {
    error.value = e.response?.data?.error || 'Prisijungti nepavyko'
  } finally {
    loading.value = false
  }
}

function openForgot() {
  resetEmail.value = ''
  resetMsg.value   = ''
  resetError.value = ''
  forgotMode.value = true
}

async function sendReset() {
  resetMsg.value   = ''
  resetError.value = ''
  resetLoading.value = true
  try {
    const res = await API.post('/auth/forgot-password', { email: resetEmail.value })
    resetMsg.value = res.data.message
  } catch (e) {
    resetError.value = e.response?.data?.error || 'Nepavyko išsiųsti'
  } finally {
    resetLoading.value = false
  }
}
</script>

<style scoped>
.auth-shell {
  min-height: 100dvh;
  display: flex;
  flex-direction: column;
  background: var(--bg);
}

.auth-header {
  background: var(--header-bg);
  color: #fff;
  padding: 12px clamp(16px, 4vw, 28px);
}

.auth-header-inner {
  max-width: 1120px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.auth-logo {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-family: var(--heading-font);
  font-size: 16px;
}

.auth-logo svg {
  width: 20px;
  height: 20px;
}

.auth-main {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: clamp(16px, 4vw, 32px);
}

.login-card {
  width: 100%;
  max-width: 440px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: clamp(22px, 5vw, 34px);
  box-shadow: var(--shadow-lg);
}

.auth-banner {
  margin-bottom: 18px;
  border-radius: var(--radius);
  overflow: hidden;
  border: 1px solid var(--border);
}

.auth-img {
  width: 100%;
  max-width: 100%;
  height: auto;
  aspect-ratio: 480 / 200;
  object-fit: cover;
}

h1 {
  text-align: center;
  font-size: 22px;
  font-weight: 700;
  margin: 0 0 6px;
  color: var(--text-h);
}

.subtitle {
  text-align: center;
  font-size: 13px;
  color: var(--text);
  margin: 0 0 22px;
}

form { display: flex; flex-direction: column; gap: 14px; }

.field { display: flex; flex-direction: column; gap: 5px; }

label { font-size: 13px; font-weight: 500; color: var(--text-h); }

input {
  padding: 10px 12px;
  border: 1.5px solid var(--border);
  border-radius: var(--radius-sm);
  background: var(--surface);
  color: var(--text-h);
  font-size: 14px;
  font-family: inherit;
  transition: border-color 0.15s, box-shadow 0.15s;
  width: 100%;
}

input:focus {
  outline: none;
  border-color: var(--accent);
  box-shadow: 0 0 0 3px var(--accent-ring);
}

.pw-wrap {
  position: relative;
  display: flex;
  align-items: center;
}

.pw-wrap input {
  padding-right: 68px;
}

.pw-toggle {
  position: absolute;
  right: 8px;
  background: var(--muted);
  border: 1px solid var(--border);
  border-radius: 5px;
  color: var(--text);
  font-size: 11px;
  font-weight: 600;
  padding: 4px 8px;
  cursor: pointer;
  font-family: inherit;
}

button[type="submit"] {
  margin-top: 4px;
  padding: 11px;
  background: var(--accent);
  color: #fff;
  border: none;
  border-radius: var(--radius-sm);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  font-family: inherit;
  transition: background 0.15s;
  width: 100%;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

button[type="submit"]:hover { background: var(--accent-hover); }
button:disabled { opacity: 0.6; cursor: default; }

.auth-links-row {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: 16px;
}

.text-btn {
  display: block;
  width: 100%;
  background: none;
  border: none;
  color: var(--accent);
  font-size: 13px;
  font-weight: 500;
  font-family: inherit;
  cursor: pointer;
  text-align: center;
  text-decoration: none;
  padding: 2px 0;
}

.text-btn:hover { text-decoration: underline; }

.error {
  color: var(--danger);
  font-size: 13px;
  background: var(--danger-bg);
  padding: 8px 12px;
  border-radius: var(--radius-sm);
  margin: 0;
}

.info {
  color: #166534;
  font-size: 13px;
  background: var(--success-bg);
  padding: 8px 12px;
  border-radius: var(--radius-sm);
  margin: 0;
}

.auth-footer {
  background: var(--footer-bg);
  color: var(--footer-text);
  border-top: 2px solid var(--accent);
  padding: 12px 20px;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 10px;
  font-size: 12px;
}

.auth-footer a {
  color: #818cf8;
  text-decoration: none;
}

.auth-footer a:hover {
  text-decoration: underline;
}
</style>
