<template>
  <AppLayout
    :user="user"
    subtitle="Darbuotojo darbo aplinka"
    :navItems="navItems"
    :activeTab="activeTab"
    :roleLinks="roleLinks"
    @update:activeTab="onTabChange"
    @logout="logout"
  >
    <!-- ── Edit Hours Modal ── -->
    <BaseModal
      v-model:open="editModalOpen"
      title="Redaguoti darbo laiko įrašą"
      maxWidth="540px"
      @close="editingEntry = null"
    >
      <HoursForm
        v-if="editingEntry"
        :editEntry="editingEntry"
        @logged="onEditSaved"
        @cancel="cancelEdit"
      />
    </BaseModal>

    <!-- ── Home ── -->
    <template v-if="activeTab === 'home'">
      <section class="hero-grid">
        <div class="hero-text-col">
          <span class="hero-eyebrow">Darbo laiko ir užduočių valdymas</span>
          <h2>Sveiki, {{ user?.first_name }} {{ user?.last_name }}</h2>
          <p class="hero-sub">
            Registruokite darbo valandas pasirinktam projektui ir užduočiai, stebėkite atostogų būsenas ir dirbkite patogiai bet kuriame įrenginyje.
          </p>
          <div class="stats-row">
            <div class="stat-card">
              <div class="stat-value">{{ monthHours.toFixed(1) }}</div>
              <div class="stat-label">val. šį mėnesį</div>
            </div>
            <div class="stat-card">
              <div class="stat-value">{{ weekHours.toFixed(1) }}</div>
              <div class="stat-label">val. šią savaitę</div>
            </div>
          </div>
        </div>
        <div class="hero-media-col">
          <img
            src="/images/workerh-hero.svg"
            alt="WorkerH darbo valandų apskaitos ir projektų užduočių vizualizacija"
            width="560"
            height="260"
            class="hero-img"
          />
        </div>
      </section>

      <div class="quick-nav">
        <button class="quick-card" @click="activeTab = 'hours'">
          <span class="qc-icon-wrap" aria-hidden="true">
            <svg viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clip-rule="evenodd"/></svg>
          </span>
          <span class="qc-label">Įvesti valandas</span>
          <span class="qc-sub">Pridėti darbo laiko įrašą</span>
        </button>
        <button class="quick-card" @click="activeTab = 'history'">
          <span class="qc-icon-wrap" aria-hidden="true">
            <svg viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M6 2a1 1 0 00-1 1v1H4a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V6a2 2 0 00-2-2h-1V3a1 1 0 10-2 0v1H7V3a1 1 0 00-1-1zm0 5a1 1 0 000 2h8a1 1 0 100-2H6z" clip-rule="evenodd"/></svg>
          </span>
          <span class="qc-label">Valandų istorija</span>
          <span class="qc-sub">Visi darbo laiko įrašai</span>
        </button>
        <button class="quick-card" @click="activeTab = 'vacation'">
          <span class="qc-icon-wrap" aria-hidden="true">
            <svg viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M5.75 2a.75.75 0 01.75.75V4h7V2.75a.75.75 0 011.5 0V4h.25A2.75 2.75 0 0118 6.75v8.5A2.75 2.75 0 0115.25 18H4.75A2.75 2.75 0 012 15.25v-8.5A2.75 2.75 0 014.75 4H5V2.75A.75.75 0 015.75 2z" clip-rule="evenodd"/></svg>
          </span>
          <span class="qc-label">Atostogos</span>
          <span class="qc-sub">Atostogų prašymas</span>
          <span v-if="pendingVacation" class="qc-badge">{{ pendingVacation }}</span>
        </button>
        <button class="quick-card" @click="activeTab = 'sick'">
          <span class="qc-icon-wrap" aria-hidden="true">
            <svg viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M10 2a8 8 0 100 16 8 8 0 000-16zM9 6.75a1 1 0 112 0V9h2.25a1 1 0 110 2H11v2.25a1 1 0 11-2 0V11H6.75a1 1 0 110-2H9V6.75z" clip-rule="evenodd"/></svg>
          </span>
          <span class="qc-label">Nedarbingumas</span>
          <span class="qc-sub">Pranešimas apie ligą</span>
          <span v-if="pendingSick" class="qc-badge">{{ pendingSick }}</span>
        </button>
        <button class="quick-card" @click="activeTab = 'projects'">
          <span class="qc-icon-wrap" aria-hidden="true">
            <svg viewBox="0 0 20 20" fill="currentColor"><path d="M2 6a2 2 0 012-2h5l2 2h5a2 2 0 012 2v6a2 2 0 01-2 2H4a2 2 0 01-2-2V6z"/></svg>
          </span>
          <span class="qc-label">Projektai</span>
          <span class="qc-sub">Projektų ir užduočių sąrašas</span>
        </button>
        <button class="quick-card" @click="activeTab = 'profile'">
          <span class="qc-icon-wrap" aria-hidden="true">
            <svg viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z" clip-rule="evenodd"/></svg>
          </span>
          <span class="qc-label">Profilis</span>
          <span class="qc-sub">El. paštas ir slaptažodis</span>
          <span v-if="!user?.email" class="qc-badge qc-badge-warn">!</span>
        </button>
      </div>
    </template>

    <!-- ── Įvesti valandas ── -->
    <template v-else-if="activeTab === 'hours'">
      <button class="back-btn" @click="activeTab = 'home'">← Atgal</button>
      <HoursForm :editEntry="null" @logged="onHoursLogged" />
    </template>

    <!-- ── Valandų istorija ── -->
    <template v-else-if="activeTab === 'history'">
      <button class="back-btn" @click="activeTab = 'home'">← Atgal</button>
      <LogHistory title="Darbo valandų istorija" :entries="hours" type="hours" @deleted="onHoursDeleted" @edit="startEdit" />
    </template>

    <!-- ── Atostogos ── -->
    <template v-else-if="activeTab === 'vacation'">
      <button class="back-btn" @click="activeTab = 'home'">← Atgal</button>
      <LeaveRequestForm type="vacation" @submitted="refreshLeave" />
      <LeaveRequestList title="Mano atostogų prašymai" :entries="vacationRequests" @cancelled="refreshLeave" />
    </template>

    <!-- ── Nedarbingumas ── -->
    <template v-else-if="activeTab === 'sick'">
      <button class="back-btn" @click="activeTab = 'home'">← Atgal</button>
      <LeaveRequestForm type="sick" @submitted="refreshLeave" />
      <LeaveRequestList title="Mano nedarbingumo prašymai" :entries="sickRequests" @cancelled="refreshLeave" />
    </template>

    <!-- ── Projektai ir užduotys (peržiūra) ── -->
    <template v-else-if="activeTab === 'projects'">
      <button class="back-btn" @click="activeTab = 'home'">← Atgal</button>
      <div class="section-header"><h2>Projektai ir jų užduotys</h2></div>
      <div v-if="projectsLoading" class="loading"><span class="wh-spinner"></span> Kraunama…</div>
      <div v-else>
        <p v-if="!projects.length" class="empty">Projektų dar nėra.</p>
        <ul v-else class="project-list">
          <li v-for="p in projects" :key="p.id" class="project-card">
            <span class="project-name">{{ p.name }}</span>
            <span v-if="p.address" class="project-address">📍 {{ p.address }}</span>
            <span v-else-if="p.latitude != null" class="project-address">
              📍 {{ p.latitude.toFixed(5) }}, {{ p.longitude.toFixed(5) }}
            </span>
            <div v-if="(projectTasksMap[p.id] || []).length" class="ro-tasks-box">
              <div class="ro-tasks-title">Priskirtos užduotys:</div>
              <ul class="ro-tasks-ul">
                <li v-for="t in projectTasksMap[p.id]" :key="t.id">
                  • <strong>{{ t.title }}</strong>
                  <span v-if="t.description" class="ro-task-desc"> — {{ t.description }}</span>
                </li>
              </ul>
            </div>
          </li>
        </ul>
      </div>
    </template>

    <!-- ── Profilis ── -->
    <template v-else-if="activeTab === 'profile'">
      <button class="back-btn" @click="activeTab = 'home'">← Atgal</button>
      <div class="section-header"><h2>Mano profilis</h2></div>

      <div class="profile-card">
        <p v-if="!user?.email" class="profile-warn">
          Jūsų paskyra neturi el. pašto — negalėsite atkurti slaptažodžio. Nustatykite jį žemiau.
        </p>

        <form @submit.prevent="saveProfile" class="profile-form">
          <div class="field">
            <label for="prof-email">El. paštas</label>
            <input id="prof-email" v-model="profileEmail" type="email" placeholder="jusu@pastas.lt" />
          </div>
          <div class="field">
            <label for="prof-first">Vardas</label>
            <input id="prof-first" v-model="profileFirst" type="text" />
          </div>
          <div class="field">
            <label for="prof-last">Pavardė</label>
            <input id="prof-last" v-model="profileLast" type="text" />
          </div>
          <p v-if="profileMsg" class="profile-success">{{ profileMsg }}</p>
          <p v-if="profileError" class="error">{{ profileError }}</p>
          <button type="submit" :disabled="profileSaving">
            {{ profileSaving ? 'Saugoma…' : 'Išsaugoti' }}
          </button>
        </form>
      </div>

      <div class="profile-card" style="margin-top:16px">
        <h3>Keisti slaptažodį</h3>
        <form @submit.prevent="changePassword" class="profile-form">
          <div class="field">
            <label for="pw-cur">Dabartinis slaptažodis</label>
            <input id="pw-cur" v-model="pwCurrent" type="password" autocomplete="current-password" />
          </div>
          <div class="field">
            <label for="pw-new">Naujas slaptažodis</label>
            <input id="pw-new" v-model="pwNew" type="password" autocomplete="new-password" />
          </div>
          <p v-if="pwMsg" class="profile-success">{{ pwMsg }}</p>
          <p v-if="pwError" class="error">{{ pwError }}</p>
          <button type="submit" :disabled="pwSaving">
            {{ pwSaving ? 'Keičiama…' : 'Keisti slaptažodį' }}
          </button>
        </form>
      </div>
    </template>
  </AppLayout>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useAuth } from '../composables/useAuth'
import { useToast } from '../composables/useToast'
import AppLayout from '../components/AppLayout.vue'
import BaseModal from '../components/BaseModal.vue'
import HoursForm from '../components/HoursForm.vue'
import LogHistory from '../components/LogHistory.vue'
import LeaveRequestForm from '../components/LeaveRequestForm.vue'
import LeaveRequestList from '../components/LeaveRequestList.vue'
import API from '../api'

const { user, fetchMe, logout } = useAuth()
const toast = useToast()

const activeTab = ref('home')
const hours = ref([])
const leaveRequests = ref([])
const projects = ref([])
const projectTasksMap = ref({})
const projectsLoading = ref(false)
const editingEntry = ref(null)
const editModalOpen = ref(false)

const navItems = computed(() => [
  { key: 'home', label: 'Pradžia', icon: 'home' },
  { key: 'hours', label: 'Įvesti valandas', icon: 'clock' },
  { key: 'history', label: 'Istorija', icon: 'calendar' },
  { key: 'vacation', label: 'Atostogos', icon: 'calendar', badge: pendingVacation.value || 0 },
  { key: 'sick', label: 'Nedarbingumas', icon: 'calendar', badge: pendingSick.value || 0 },
  { key: 'projects', label: 'Projektai', icon: 'projects' },
  { key: 'profile', label: 'Profilis', icon: 'user' },
])

const roleLinks = computed(() => {
  if (user.value?.role === 'manager') {
    return [{ to: '/manager', label: 'Valdymas' }]
  }
  return []
})

function onTabChange(tab) {
  editingEntry.value = null
  editModalOpen.value = false
  activeTab.value = tab
}

function startEdit(entry) {
  editingEntry.value = entry
  editModalOpen.value = true
}

function cancelEdit() {
  editModalOpen.value = false
  editingEntry.value = null
}

async function onEditSaved() {
  editModalOpen.value = false
  editingEntry.value = null
  await refreshHours()
  toast.success('Darbo laiko įrašas atnaujintas!')
}

async function onHoursDeleted() {
  await refreshHours()
  toast.success('Darbo laiko įrašas ištrintas')
}

const vacationRequests = computed(() => leaveRequests.value.filter(r => r.type === 'vacation'))
const sickRequests     = computed(() => leaveRequests.value.filter(r => r.type === 'sick'))
const pendingVacation  = computed(() => vacationRequests.value.filter(r => r.status === 'pending').length)
const pendingSick      = computed(() => sickRequests.value.filter(r => r.status === 'pending').length)

function isoWeekBounds() {
  const now = new Date()
  const day = now.getDay() === 0 ? 7 : now.getDay()
  const mon = new Date(now)
  mon.setDate(now.getDate() - (day - 1))
  mon.setHours(0, 0, 0, 0)
  const sun = new Date(mon)
  sun.setDate(mon.getDate() + 6)
  sun.setHours(23, 59, 59, 999)
  return [mon, sun]
}

const monthHours = computed(() => {
  const now = new Date()
  const ym = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`
  return hours.value.filter(e => e.date.startsWith(ym)).reduce((s, e) => s + e.hours, 0)
})

const weekHours = computed(() => {
  const [mon, sun] = isoWeekBounds()
  return hours.value.filter(e => {
    const d = new Date(e.date)
    return d >= mon && d <= sun
  }).reduce((s, e) => s + e.hours, 0)
})

async function refreshHours() {
  const params = user.value?.id ? { user_id: user.value.id } : {}
  const res = await API.get('/hours', { params })
  hours.value = res.data
}

async function onHoursLogged() {
  await refreshHours()
  activeTab.value = 'history'
  toast.success('Darbo valandos sėkmingai įvestos!')
}

async function refreshLeave() {
  const res = await API.get('/leave', { params: { user_id: user.value?.id } })
  leaveRequests.value = res.data
}

async function loadProjects() {
  projectsLoading.value = true
  const res = await API.get('/projects')
  const active = res.data.filter(p => !p.is_completed)
  projects.value = active
  const map = {}
  await Promise.all(active.map(async (p) => {
    try {
      const tRes = await API.get(`/projects/${p.id}/tasks`)
      map[p.id] = tRes.data
    } catch {
      map[p.id] = []
    }
  }))
  projectTasksMap.value = map
  projectsLoading.value = false
}

// ── Profile ──
const profileEmail = ref('')
const profileFirst = ref('')
const profileLast  = ref('')
const profileMsg   = ref('')
const profileError = ref('')
const profileSaving = ref(false)

const pwCurrent = ref('')
const pwNew     = ref('')
const pwMsg     = ref('')
const pwError   = ref('')
const pwSaving  = ref(false)

watch(user, (u) => {
  if (u) {
    profileEmail.value = u.email || ''
    profileFirst.value = u.first_name || ''
    profileLast.value  = u.last_name || ''
  }
}, { immediate: true })

async function saveProfile() {
  profileMsg.value   = ''
  profileError.value = ''
  profileSaving.value = true
  try {
    await API.patch('/auth/me', {
      email:      profileEmail.value,
      first_name: profileFirst.value,
      last_name:  profileLast.value,
    })
    await fetchMe()
    profileMsg.value = 'Išsaugota!'
  } catch (e) {
    profileError.value = e.response?.data?.error || 'Nepavyko išsaugoti'
  } finally {
    profileSaving.value = false
  }
}

async function changePassword() {
  pwMsg.value   = ''
  pwError.value = ''
  pwSaving.value = true
  try {
    await API.patch('/auth/me', {
      current_password: pwCurrent.value,
      password:         pwNew.value,
    })
    pwMsg.value = 'Slaptažodis pakeistas!'
    pwCurrent.value = ''
    pwNew.value = ''
  } catch (e) {
    pwError.value = e.response?.data?.error || 'Nepavyko pakeisti'
  } finally {
    pwSaving.value = false
  }
}

onMounted(async () => {
  await fetchMe()
  await Promise.all([refreshHours(), refreshLeave(), loadProjects()])
})
</script>

<style scoped>
.dashboard { min-height: 100svh; display: flex; flex-direction: column; background: var(--bg); }

/* ── Topbar ── */
.topbar {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px clamp(16px, 4vw, 28px);
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  min-height: 52px;
  height: auto;
  flex-shrink: 0;
  flex-wrap: wrap;
  box-shadow: var(--shadow-sm);
}

.app-name {
  font-weight: 700;
  font-size: 15px;
  color: var(--text-h);
  background: none;
  border: none;
  cursor: pointer;
  padding: 0;
  flex: 1;
  min-width: 0;
  font-family: inherit;
  letter-spacing: -0.01em;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.app-name:hover { color: var(--accent); }

.user-area { display: flex; align-items: center; gap: 12px; margin-left: auto; }

.username-btn {
  font-size: 13px;
  color: var(--text);
  font-weight: 500;
  background: none;
  border: none;
  cursor: pointer;
  padding: 0;
  font-family: inherit;
  display: none;
}

@media (min-width: 480px) {
  .username-btn { display: inline; }
}

.username-btn:hover { color: var(--accent); text-decoration: underline; }

.mgr-link {
  font-size: 13px;
  font-weight: 500;
  color: var(--accent);
  text-decoration: none;
  padding: 5px 12px;
  border: 1.5px solid var(--accent-border);
  border-radius: var(--radius-sm);
  background: var(--accent-bg);
  transition: background 0.15s;
}

.mgr-link:hover { background: var(--accent); color: #fff; }

.logout-btn {
  padding: 5px 13px;
  background: transparent;
  border: 1.5px solid var(--border);
  border-radius: var(--radius-sm);
  font-size: 13px;
  font-weight: 500;
  color: var(--text);
  cursor: pointer;
  font-family: inherit;
  transition: border-color 0.15s, color 0.15s;
}

.logout-btn:hover { border-color: var(--danger); color: var(--danger); }

/* ── Hero Banner ── */
.hero-grid {
  display: grid;
  grid-template-columns: 1.15fr 0.85fr;
  gap: 20px;
  align-items: center;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: clamp(18px, 3vw, 28px);
  margin-bottom: 22px;
  box-shadow: var(--shadow-sm);
}

@media (max-width: 768px) {
  .hero-grid {
    grid-template-columns: 1fr;
  }
}

.hero-eyebrow {
  display: inline-block;
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--accent);
  background: var(--accent-bg);
  padding: 3px 10px;
  border-radius: 99px;
  margin-bottom: 10px;
}

.hero-text-col h2 { margin: 0 0 8px; font-size: clamp(20px, 3vw, 26px); }
.hero-sub { font-size: 13.5px; color: var(--text); margin-bottom: 18px; line-height: 1.55; }

.hero-media-col {
  border-radius: var(--radius);
  overflow: hidden;
  border: 1px solid var(--border);
}

.hero-img {
  width: 100%;
  max-width: 100%;
  height: auto;
  aspect-ratio: 560 / 260;
}

/* ── Stats ── */
.stats-row { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }

.stat-card {
  background: var(--muted);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 14px 16px;
  text-align: center;
}

.stat-value {
  font-size: clamp(24px, 5vw, 32px);
  font-weight: 700;
  font-family: var(--heading-font);
  color: var(--accent);
  line-height: 1;
}

.stat-label { font-size: 11px; color: var(--text); margin-top: 6px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em; }

/* ── Nav cards ── */
.quick-nav {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
}

@media (max-width: 768px) {
  .quick-nav { grid-template-columns: repeat(2, 1fr); }
}

@media (max-width: 480px) {
  .quick-nav { grid-template-columns: 1fr; }
}

.quick-card {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 4px;
  padding: 20px 16px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  cursor: pointer;
  font-family: inherit;
  box-shadow: var(--shadow-sm);
  transition: border-color 0.15s, box-shadow 0.15s, transform 0.12s;
}

.quick-card:hover {
  border-color: var(--accent-border);
  box-shadow: var(--shadow-md);
  transform: translateY(-2px);
}

.qc-icon-wrap {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 42px;
  height: 42px;
  border-radius: 10px;
  background: var(--accent-bg);
  color: var(--accent);
  margin-bottom: 6px;
}

.qc-icon-wrap svg { width: 22px; height: 22px; }
.qc-label { font-size: 15px; font-weight: 600; color: var(--text-h); }
.qc-sub { font-size: 12px; color: var(--text); }

.ro-tasks-box { margin-top: 8px; padding-top: 8px; border-top: 1px solid var(--border); }
.ro-tasks-title { font-size: 12px; font-weight: 600; color: var(--text); margin-bottom: 4px; }
.ro-tasks-ul { list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: 4px; font-size: 13px; color: var(--text-h); }
.ro-task-desc { color: var(--text); font-size: 12px; }

.qc-badge {
  position: absolute;
  top: 14px;
  right: 14px;
  background: var(--accent);
  color: #fff;
  font-size: 11px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 99px;
}

/* ── Back button ── */
.back-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 20px;
  padding: 7px 14px;
  background: var(--surface);
  border: 1.5px solid var(--border);
  border-radius: var(--radius-sm);
  font-size: 13px;
  font-weight: 500;
  color: var(--text);
  cursor: pointer;
  font-family: inherit;
  transition: color 0.15s, border-color 0.15s;
}

.back-btn:hover { color: var(--text-h); border-color: var(--text-h); }

/* ── Projects read-only list ── */
.section-header { margin-bottom: 18px; }

.loading { color: var(--text); padding: 32px 0; text-align: center; font-size: 14px; }
.empty { color: var(--text); font-size: 14px; margin: 0; }

.project-list { list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: 8px; }

.project-card {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 14px 18px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  box-shadow: var(--shadow-sm);
}

.project-name { font-size: 14px; font-weight: 600; color: var(--text-h); }
.project-address { font-size: 12px; color: var(--text); }

/* ── Profile ── */
.profile-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: clamp(14px, 3vw, 22px) clamp(16px, 4vw, 24px);
  box-shadow: var(--shadow-sm);
}

.profile-card h3 { margin: 0 0 16px; font-size: 15px; color: var(--text-h); }

.profile-form { display: flex; flex-direction: column; gap: 14px; }

.profile-warn {
  font-size: 13px;
  color: #92400e;
  background: #fef3c7;
  border: 1px solid #fde68a;
  padding: 10px 14px;
  border-radius: var(--radius-sm);
  margin: 0 0 16px;
}

.profile-success {
  color: #166534;
  font-size: 13px;
  background: var(--success-bg);
  padding: 8px 12px;
  border-radius: var(--radius-sm);
  margin: 0;
}

.profile-form input {
  padding: 10px 12px;
  border: 1.5px solid var(--border);
  border-radius: var(--radius-sm);
  background: var(--surface);
  color: var(--text-h);
  font-size: 14px;
  font-family: inherit;
  transition: border-color 0.15s, box-shadow 0.15s;
  width: 100%;
  box-sizing: border-box;
}

.profile-form input:focus {
  outline: none;
  border-color: var(--accent);
  box-shadow: 0 0 0 3px var(--accent-ring);
}

.profile-form button[type="submit"] {
  padding: 10px;
  background: var(--accent);
  color: #fff;
  border: none;
  border-radius: var(--radius-sm);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  font-family: inherit;
  transition: background 0.15s;
}

.profile-form button[type="submit"]:hover { background: var(--accent-hover); }
.profile-form button:disabled { opacity: 0.55; cursor: default; }

.qc-badge-warn { background: #f59e0b; }

.error { color: var(--danger); font-size: 13px; background: var(--danger-bg); padding: 8px 12px; border-radius: var(--radius-sm); margin: 0; }
</style>
