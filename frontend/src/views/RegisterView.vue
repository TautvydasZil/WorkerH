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
            alt="Registracijos prie darbuotojų apskaitos iliustracija"
            width="480"
            height="200"
            class="auth-img"
          />
        </div>

        <h1>Paskyros registracija</h1>

        <div v-if="checking" class="status">
          <span class="wh-spinner"></span> Tikrinamas pakvietimas…
        </div>

        <div v-else-if="!inviteValid" class="invalid">
          <p class="error">Ši pakvietimo nuoroda yra negaliojanti arba jos galiojimo laikas baigėsi.</p>
          <router-link to="/login" class="back-link">Grįžti į prisijungimą</router-link>
        </div>

        <template v-else>
          <p class="invite-info">
            Jūs pakviestas kaip <strong>{{ roleLabel }}</strong>. Užpildykite formą paskyrai sukurti.
          </p>

          <form @submit.prevent="submit">
            <div class="row">
              <div class="field">
                <label for="reg-first">Vardas</label>
                <input id="reg-first" v-model="firstName" type="text" required autocomplete="given-name" />
              </div>
              <div class="field">
                <label for="reg-last">Pavardė</label>
                <input id="reg-last" v-model="lastName" type="text" required autocomplete="family-name" />
              </div>
            </div>

            <div class="field">
              <label for="reg-username">Vartotojo vardas</label>
              <input
                id="reg-username"
                v-model="username"
                type="text"
                required
                minlength="3"
                autocomplete="username"
                autocapitalize="none"
                spellcheck="false"
              />
            </div>

            <div class="field">
              <label for="reg-password">Slaptažodis (min. 8 simboliai)</label>
              <input id="reg-password" v-model="password" type="password" required minlength="8" autocomplete="new-password" />
            </div>

            <p v-if="error" class="error" role="alert">{{ error }}</p>
            <p v-if="success" class="success">{{ success }}</p>

            <button type="submit" :disabled="loading || !!success">
              {{ loading ? 'Kuriama paskyra…' : 'Sukurti paskyrą' }}
            </button>
          </form>

          <p class="toggle-link">
            Jau turite paskyrą? <router-link to="/login">Prisijungti →</router-link>
          </p>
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
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import API from '../api'
import { useAuth } from '../composables/useAuth'
import { useToast } from '../composables/useToast'
import ThemeToggle from '../components/ThemeToggle.vue'

const route = useRoute()
const router = useRouter()
const { registerAccount } = useAuth()
const toast = useToast()

const token = route.query.token || ''

const checking = ref(!!token)
const inviteValid = ref(false)
const inviteRole = ref('')

const roleLabels = { worker: 'Darbuotojas', manager: 'Vadybininkas', admin: 'Administratorius' }
const roleLabel = computed(() => roleLabels[inviteRole.value] ?? inviteRole.value)

const firstName = ref('')
const lastName = ref('')
const username = ref('')
const password = ref('')
const error = ref('')
const success = ref('')
const loading = ref(false)

onMounted(async () => {
  if (!token) {
    checking.value = false
    return
  }
  try {
    const res = await API.get('/auth/invite/validate', { params: { token } })
    inviteValid.value = res.data.valid
    inviteRole.value = res.data.role
  } catch {
    inviteValid.value = false
  } finally {
    checking.value = false
  }
})

async function submit() {
  error.value = ''
  loading.value = true
  try {
    const payload = {
      token,
      first_name: firstName.value,
      last_name: lastName.value,
      username: username.value,
      password: password.value,
    }

    const data = await registerAccount(payload)
    success.value = 'Paskyra sukurta! Nukreipiama į sistemą…'
    toast.success('Paskyra sėkmingai sukurta!')

    const role = data?.user?.role || data?.role || 'worker'
    setTimeout(() => {
      if (role === 'admin') router.push('/admin')
      else if (role === 'manager') router.push('/manager')
      else router.push('/')
    }, 600)
  } catch (e) {
    error.value = e.response?.data?.error || 'Registracija nepavyko'
  } finally {
    loading.value = false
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
  max-width: 480px;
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

h1 { text-align: center; font-size: 22px; font-weight: 700; margin: 0 0 18px; }

.status { color: var(--text); text-align: center; padding: 16px 0; font-size: 14px; display: flex; justify-content: center; gap: 8px; }

.invalid { text-align: center; display: flex; flex-direction: column; gap: 10px; }

.invite-info {
  font-size: 13px;
  color: var(--text);
  margin-bottom: 18px;
  line-height: 1.55;
  background: var(--accent-bg);
  border: 1px solid var(--accent-border);
  padding: 10px 14px;
  border-radius: var(--radius-sm);
}

form { display: flex; flex-direction: column; gap: 13px; }

.row {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

@media (max-width: 480px) {
  .row { grid-template-columns: 1fr; }
}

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
}

button[type="submit"]:hover { background: var(--accent-hover); }
button:disabled { opacity: 0.6; cursor: default; }

.toggle-link { text-align: center; margin-top: 16px; font-size: 13px; color: var(--text); }
.toggle-link a, .back-link { color: var(--accent); text-decoration: none; font-weight: 500; }
.toggle-link a:hover, .back-link:hover { text-decoration: underline; }

.error {
  color: var(--danger);
  font-size: 13px;
  background: var(--danger-bg);
  padding: 8px 12px;
  border-radius: var(--radius-sm);
  margin: 0;
}
.success {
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
</style>
