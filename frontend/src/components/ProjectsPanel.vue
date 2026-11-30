<template>
  <ConfirmDialog ref="confirmDialog" />
  <div class="projects-panel">
    <!-- Top bar & filters -->
    <div class="panel-header">
      <div>
        <h2>Projektai, Užduotys ir Darbo valandos</h2>
        <p class="panel-sub">Trijų lygių hierarchinis valdymas: Projektas → Užduotis → Darbo laikas</p>
      </div>
      <button type="button" class="add-btn" @click="startCreate">
        <svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">
          <path d="M10.75 4.75a.75.75 0 00-1.5 0v4.5h-4.5a.75.75 0 000 1.5h4.5v4.5a.75.75 0 001.5 0v-4.5h4.5a.75.75 0 000-1.5h-4.5v-4.5z" />
        </svg>
        Pridėti projektą
      </button>
    </div>

    <search class="filter-bar">
      <div class="search-field">
        <label for="proj-search" class="visually-hidden">Paieška</label>
        <input
          id="proj-search"
          v-model="searchQuery"
          type="search"
          placeholder="Ieškoti projekto pagal pavadinimą…"
          @input="onFilterChange"
        />
      </div>
      <div class="filter-selects">
        <select v-model="statusFilter" aria-label="Projekto būsena" @change="onFilterChange">
          <option value="">Visi projektai</option>
          <option value="false">Tik aktyvūs</option>
          <option value="true">Tik užbaigti</option>
        </select>
        <select v-model.number="perPage" aria-label="Įrašų puslapyje" @change="onFilterChange">
          <option :value="5">5 / psl.</option>
          <option :value="10">10 / psl.</option>
          <option :value="20">20 / psl.</option>
        </select>
      </div>
    </search>

    <!-- Project list -->
    <div v-if="loadingProjects" class="loading">
      <span class="wh-spinner"></span> Kraunama…
    </div>

    <div v-else>
      <p v-if="!projects.length" class="empty">Pagal pasirinktus filtrus projektų nerasta.</p>

      <ul v-else class="project-list">
        <li v-for="p in projects" :key="p.id" class="project-card-wrap">
          <div :class="['project-card', { completed: p.is_completed }]">
            <div class="project-info">
              <div class="project-title-line">
                <span class="project-name">{{ p.name }}</span>
                <span :class="['proj-status-pill', p.is_completed ? 'done' : 'active']">
                  {{ p.is_completed ? 'Užbaigtas' : 'Aktyvus' }}
                </span>
              </div>
              <span v-if="p.address" class="project-address">📍 {{ p.address }}</span>
              <span v-else-if="p.latitude != null" class="project-address">
                📍 {{ p.latitude.toFixed(5) }}, {{ p.longitude.toFixed(5) }}
              </span>
            </div>

            <div class="project-actions">
              <button type="button" class="tasks-btn" @click="toggleTasks(p.id)">
                Užduotys ({{ (tasksByProject[p.id] || []).length }})
              </button>
              <button type="button" class="summary-btn" @click="openSummaryModal(p.id)">
                Suvestinė
              </button>
              <button type="button" class="complete-btn" @click="toggleComplete(p)">
                {{ p.is_completed ? '↩ Aktyvuoti' : '✓ Užbaigti' }}
              </button>
              <button type="button" class="edit-btn" @click="startEdit(p)">Redaguoti</button>
              <button type="button" class="delete-btn" @click="remove(p.id)">Ištrinti</button>
            </div>
          </div>

          <!-- 2nd level: Tasks inside Project -->
          <div v-if="expandedProjectId === p.id" class="tasks-section">
            <div class="tasks-header">
              <h4>2 lygmuo — Projekto užduotys</h4>
              <button type="button" class="add-task-btn" @click="openTaskModal(p.id)">
                + Nauja užduotis
              </button>
            </div>

            <p v-if="!(tasksByProject[p.id] || []).length" class="empty">
              Šiam projektui dar nepriskirta užduočių.
            </p>

            <ul v-else class="task-list">
              <li v-for="t in (tasksByProject[p.id] || [])" :key="t.id" class="task-wrap">
                <div class="task-item">
                  <div class="task-info">
                    <div class="task-title-row">
                      <span class="task-title">{{ t.title }}</span>
                      <span :class="['task-badge', t.status]">{{ statusLabel(t.status) }}</span>
                    </div>
                    <span v-if="t.description" class="task-desc">{{ t.description }}</span>
                  </div>
                  <div class="task-actions">
                    <button type="button" class="hours-btn" @click="toggleTaskHours(p.id, t.id)">
                      ⏱ Valandos
                    </button>
                    <button type="button" class="edit-btn" @click="openTaskModal(p.id, t)">Redaguoti</button>
                    <button type="button" class="delete-btn" @click="removeTask(p.id, t.id)">Šalinti</button>
                  </div>
                </div>

                <!-- 3rd level: WorkHours inside Task -->
                <div v-if="expandedTaskId === t.id" class="hours-section">
                  <div class="hours-header">
                    <span>3 lygmuo — Užduoties darbo valandos</span>
                    <button type="button" class="add-hours-btn" @click="openHoursModal(p.id, t)">
                      + Pridėti valandas
                    </button>
                  </div>
                  <div v-if="hoursLoadingTaskId === t.id" class="loading-sm">
                    <span class="wh-spinner"></span> Kraunama…
                  </div>
                  <p v-else-if="!(hoursByTask[t.id] || []).length" class="empty">
                    Šiai užduočiai darbo laiko įrašų dar nėra.
                  </p>
                  <ul v-else class="hours-list">
                    <li v-for="h in hoursByTask[t.id]" :key="h.id" class="hours-row">
                      <div class="hours-meta">
                        <strong>{{ h.date }}</strong>
                        <span class="hours-pill">{{ h.hours }} val.</span>
                        <span v-if="h.start_time && h.end_time" class="hours-time">
                          {{ h.start_time }}–{{ h.end_time }}
                        </span>
                        <span v-if="h.notes" class="hours-notes">{{ h.notes }}</span>
                      </div>
                      <div class="task-actions">
                        <button type="button" class="edit-btn" @click="openHoursModal(p.id, t, h)">Redaguoti</button>
                        <button type="button" class="delete-btn" @click="removeTaskHours(p.id, t.id, h.id)">Šalinti</button>
                      </div>
                    </li>
                  </ul>
                </div>
              </li>
            </ul>
          </div>
        </li>
      </ul>

      <!-- Pagination bar -->
      <div v-if="totalPages > 1" class="pagination-bar">
        <span class="page-info">
          Puslapis {{ page }} iš {{ totalPages }} (Iš viso: {{ totalItems }})
        </span>
        <div class="page-btns">
          <button type="button" class="page-btn" :disabled="page <= 1" @click="goToPage(page - 1)">
            ← Ankstesnis
          </button>
          <button type="button" class="page-btn" :disabled="page >= totalPages" @click="goToPage(page + 1)">
            Kitas →
          </button>
        </div>
      </div>
    </div>

    <!-- ── MODAL 1: Projektas (Create / Edit) ── -->
    <BaseModal
      v-model:open="projectModalOpen"
      :title="editId ? 'Redaguoti projektą' : 'Naujas projektas'"
      maxWidth="620px"
    >
      <form class="modal-form" @submit.prevent="saveProject">
        <div class="field">
          <label for="proj-name">Pavadinimas *</label>
          <input id="proj-name" v-model="form.name" type="text" required minlength="2" placeholder="Projekto pavadinimas" />
        </div>

        <div class="field">
          <label for="proj-address-text">Adreso aprašymas (rankinis arba iš žemėlapio)</label>
          <textarea
            id="proj-address-text"
            v-model="manualAddress"
            rows="2"
            placeholder="Pvz., Studentų g. 50, Kaunas"
          ></textarea>
        </div>

        <div v-if="editId" class="checkbox-field">
          <input id="proj-completed-chk" v-model="form.is_completed" type="checkbox" />
          <label for="proj-completed-chk">Projektas jau užbaigtas</label>
        </div>

        <div class="field">
          <label>Vieta žemėlapyje</label>
          <MapPicker v-model="form.location" />
        </div>

        <p v-if="formError" class="error">{{ formError }}</p>
        <div class="form-actions">
          <button type="button" class="cancel-btn" @click="projectModalOpen = false">Atšaukti</button>
          <button type="submit" :disabled="saving">
            {{ saving ? 'Saugoma…' : (editId ? 'Išsaugoti pakeitimus' : 'Sukurti projektą') }}
          </button>
        </div>
      </form>
    </BaseModal>

    <!-- ── MODAL 2: Užduotis (Create / Edit su radio + textarea) ── -->
    <BaseModal
      v-model:open="taskModalOpen"
      :title="editTaskId ? 'Redaguoti užduotį' : 'Nauja projekto užduotis'"
      maxWidth="520px"
    >
      <form class="modal-form" @submit.prevent="saveTask">
        <div class="field">
          <label for="task-title">Užduoties pavadinimas *</label>
          <input id="task-title" v-model="taskForm.title" type="text" required minlength="2" placeholder="Pvz., Elektros instaliacija" />
        </div>

        <fieldset class="radio-fieldset">
          <legend>Užduoties būsena</legend>
          <div class="radio-group">
            <label class="radio-option">
              <input v-model="taskForm.status" type="radio" name="task-status" value="todo" />
              <span>Suplanuota</span>
            </label>
            <label class="radio-option">
              <input v-model="taskForm.status" type="radio" name="task-status" value="in_progress" />
              <span>Vykdoma</span>
            </label>
            <label class="radio-option">
              <input v-model="taskForm.status" type="radio" name="task-status" value="done" />
              <span>Atlikta</span>
            </label>
          </div>
        </fieldset>

        <div class="field">
          <label for="task-desc">Išsamus darbų aprašymas</label>
          <textarea id="task-desc" v-model="taskForm.description" rows="3" placeholder="Aprašykite atliktinus darbus…"></textarea>
        </div>

        <p v-if="taskError" class="error">{{ taskError }}</p>
        <div class="form-actions">
          <button type="button" class="cancel-btn" @click="taskModalOpen = false">Atšaukti</button>
          <button type="submit" :disabled="taskSaving">
            {{ taskSaving ? 'Saugoma…' : (editTaskId ? 'Išsaugoti užduotį' : 'Pridėti užduotį') }}
          </button>
        </div>
      </form>
    </BaseModal>

    <!-- ── MODAL 3: Darbo laikas užduotyje (3 lygmuo Create / Edit) ── -->
    <BaseModal
      v-model:open="hoursModalOpen"
      :title="editHoursId ? 'Redaguoti darbo valandas' : 'Įvesti darbo valandas užduočiai'"
      maxWidth="500px"
    >
      <form class="modal-form" @submit.prevent="saveTaskHours">
        <p class="modal-context">
          Užduotis: <strong>{{ hoursModalTaskTitle }}</strong>
        </p>

        <div class="field">
          <label for="hrs-date">Data *</label>
          <input id="hrs-date" v-model="hoursForm.date" type="date" required />
        </div>

        <div class="two-cols">
          <div class="field">
            <label for="hrs-start">Darbo pradžia *</label>
            <input id="hrs-start" v-model="hoursForm.start_time" type="time" required />
          </div>
          <div class="field">
            <label for="hrs-end">Darbo pabaiga *</label>
            <input id="hrs-end" v-model="hoursForm.end_time" type="time" required />
          </div>
        </div>

        <div class="field">
          <label for="hrs-lunch">Pietų pertrauka (min.)</label>
          <input id="hrs-lunch" v-model.number="hoursForm.lunch_break" type="number" min="0" max="480" />
        </div>

        <div class="field">
          <label for="hrs-notes">Pastabos</label>
          <textarea id="hrs-notes" v-model="hoursForm.notes" rows="2" placeholder="Atlikti darbai ar pastabos…"></textarea>
        </div>

        <p v-if="hoursError" class="error">{{ hoursError }}</p>
        <div class="form-actions">
          <button type="button" class="cancel-btn" @click="hoursModalOpen = false">Atšaukti</button>
          <button type="submit" :disabled="hoursSaving">
            {{ hoursSaving ? 'Saugoma…' : (editHoursId ? 'Išsaugoti valandas' : 'Įvesti valandas') }}
          </button>
        </div>
      </form>
    </BaseModal>

    <!-- ── MODAL 4: Sudėtinis resursas (/api/projects/{id}/summary) ── -->
    <BaseModal
      v-model:open="summaryModalOpen"
      title="Projekto suvestinė (3 esybių resursas)"
      maxWidth="600px"
    >
      <div v-if="summaryLoading" class="loading-sm">
        <span class="wh-spinner"></span> Kraunama suvestinė…
      </div>
      <div v-else-if="summaryData" class="summary-content">
        <div class="summary-proj-head">
          <h3>{{ summaryData.project.name }}</h3>
          <p v-if="summaryData.project.address" class="summary-addr">📍 {{ summaryData.project.address }}</p>
        </div>

        <div class="summary-grid">
          <div class="sum-box">
            <span class="sum-val">{{ summaryData.statistics.total_tasks }}</span>
            <span class="sum-lbl">Užduočių</span>
          </div>
          <div class="sum-box">
            <span class="sum-val">{{ summaryData.statistics.total_hours_logged }}</span>
            <span class="sum-lbl">Išdirbta val.</span>
          </div>
          <div class="sum-box">
            <span class="sum-val">{{ summaryData.statistics.total_time_entries }}</span>
            <span class="sum-lbl">Laiko įrašų</span>
          </div>
        </div>

        <h4>Užduočių išklotinė</h4>
        <ul v-if="summaryData.tasks_breakdown.length" class="sum-task-list">
          <li v-for="tb in summaryData.tasks_breakdown" :key="tb.id" class="sum-task-row">
            <span>{{ tb.title }}</span>
            <strong>{{ tb.logged_hours }} val.</strong>
          </li>
        </ul>
        <p v-else class="empty">Užduočių šiame projekte nėra.</p>
      </div>
    </BaseModal>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import MapPicker from './MapPicker.vue'
import API from '../api'
import ConfirmDialog from './ConfirmDialog.vue'
import BaseModal from './BaseModal.vue'
import { useToast } from '../composables/useToast'

const toast = useToast()
const confirmDialog = ref(null)

// Projects list + filter + pagination
const projects = ref([])
const tasksByProject = ref({})
const hoursByTask = ref({})
const expandedProjectId = ref(null)
const expandedTaskId = ref(null)
const hoursLoadingTaskId = ref(null)
const loadingProjects = ref(true)

const searchQuery = ref('')
const statusFilter = ref('')
const page = ref(1)
const perPage = ref(10)
const totalItems = ref(0)
const totalPages = ref(1)

// Project modal state
const projectModalOpen = ref(false)
const editId = ref(null)
const saving = ref(false)
const formError = ref('')
const manualAddress = ref('')
const form = ref({ name: '', is_completed: false, location: null })

// Task modal state
const taskModalOpen = ref(false)
const taskFormProjectId = ref(null)
const editTaskId = ref(null)
const taskSaving = ref(false)
const taskError = ref('')
const taskForm = ref({ title: '', description: '', status: 'todo' })

// 3rd-level WorkHours modal state
const hoursModalOpen = ref(false)
const hoursModalProjectId = ref(null)
const hoursModalTaskId = ref(null)
const hoursModalTaskTitle = ref('')
const editHoursId = ref(null)
const hoursSaving = ref(false)
const hoursError = ref('')
const todayStr = new Date().toISOString().split('T')[0]
const hoursForm = ref({ date: todayStr, start_time: '08:00', end_time: '17:00', lunch_break: 60, notes: '' })

// Summary modal state
const summaryModalOpen = ref(false)
const summaryLoading = ref(false)
const summaryData = ref(null)

function statusLabel(s) {
  return { todo: 'Suplanuota', in_progress: 'Vykdoma', done: 'Atlikta' }[s] || s
}

async function loadProjects() {
  loadingProjects.value = true
  try {
    const params = { page: page.value, per_page: perPage.value }
    if (searchQuery.value.trim()) params.search = searchQuery.value.trim()
    if (statusFilter.value !== '') params.is_completed = statusFilter.value

    const res = await API.get('/projects', { params })
    projects.value = Array.isArray(res.data) ? res.data : (res.data.items || [])
    totalItems.value = Number(res.headers['x-total-count'] || projects.value.length)
    totalPages.value = Number(res.headers['x-total-pages'] || 1)
    await Promise.all(projects.value.map((p) => loadTasksForProject(p.id)))
  } catch (e) {
    toast.error(e.response?.data?.error || 'Nepavyko užkrauti projektų')
  } finally {
    loadingProjects.value = false
  }
}

function onFilterChange() {
  page.value = 1
  loadProjects()
}

function goToPage(newPage) {
  page.value = newPage
  loadProjects()
}

async function loadTasksForProject(projectId) {
  try {
    const res = await API.get(`/projects/${projectId}/tasks`)
    tasksByProject.value = { ...tasksByProject.value, [projectId]: res.data }
  } catch {
    tasksByProject.value = { ...tasksByProject.value, [projectId]: [] }
  }
}

async function loadHoursForTask(projectId, taskId) {
  hoursLoadingTaskId.value = taskId
  try {
    const res = await API.get(`/projects/${projectId}/tasks/${taskId}/hours`)
    hoursByTask.value = { ...hoursByTask.value, [taskId]: res.data }
  } catch {
    hoursByTask.value = { ...hoursByTask.value, [taskId]: [] }
  } finally {
    hoursLoadingTaskId.value = null
  }
}

function toggleTasks(projectId) {
  if (expandedProjectId.value === projectId) {
    expandedProjectId.value = null
    expandedTaskId.value = null
  } else {
    expandedProjectId.value = projectId
    loadTasksForProject(projectId)
  }
}

function toggleTaskHours(projectId, taskId) {
  if (expandedTaskId.value === taskId) {
    expandedTaskId.value = null
  } else {
    expandedTaskId.value = taskId
    loadHoursForTask(projectId, taskId)
  }
}

// ── Project CRUD ──
function startCreate() {
  editId.value = null
  form.value = { name: '', is_completed: false, location: null }
  manualAddress.value = ''
  formError.value = ''
  projectModalOpen.value = true
}

function startEdit(p) {
  editId.value = p.id
  manualAddress.value = p.address || ''
  form.value = {
    name: p.name,
    is_completed: !!p.is_completed,
    location: p.latitude != null ? { lat: p.latitude, lng: p.longitude, address: p.address } : null,
  }
  formError.value = ''
  projectModalOpen.value = true
}

async function saveProject() {
  formError.value = ''
  saving.value = true
  try {
    const payload = {
      name: form.value.name,
      latitude: form.value.location?.lat ?? null,
      longitude: form.value.location?.lng ?? null,
      address: manualAddress.value.trim() || form.value.location?.address || null,
    }
    if (editId.value) {
      payload.is_completed = form.value.is_completed
      await API.put(`/projects/${editId.value}`, payload)
      toast.success('Projektas atnaujintas')
    } else {
      await API.post('/projects', payload)
      toast.success('Projektas sukurtas')
    }
    projectModalOpen.value = false
    await loadProjects()
  } catch (e) {
    formError.value = e.response?.data?.error || 'Nepavyko išsaugoti'
  } finally {
    saving.value = false
  }
}

async function toggleComplete(p) {
  await API.patch(`/projects/${p.id}/complete`)
  toast.info(p.is_completed ? 'Projektas vėl aktyvus' : 'Projektas pažymėtas kaip užbaigtas')
  await loadProjects()
}

async function remove(id) {
  const ok = await confirmDialog.value.show('Ar tikrai norite ištrinti šį projektą ir visas jo užduotis?')
  if (!ok) return
  await API.delete(`/projects/${id}`)
  toast.success('Projektas pašalintas')
  await loadProjects()
}

// ── Task CRUD ──
function openTaskModal(projectId, task = null) {
  taskFormProjectId.value = projectId
  editTaskId.value = task ? task.id : null
  taskForm.value = task
    ? { title: task.title, description: task.description || '', status: task.status || 'todo' }
    : { title: '', description: '', status: 'todo' }
  taskError.value = ''
  taskModalOpen.value = true
}

async function saveTask() {
  taskError.value = ''
  taskSaving.value = true
  const pid = taskFormProjectId.value
  try {
    const payload = {
      title: taskForm.value.title,
      description: taskForm.value.description,
      status: taskForm.value.status,
    }
    if (editTaskId.value) {
      await API.put(`/projects/${pid}/tasks/${editTaskId.value}`, payload)
      toast.success('Užduotis atnaujinta')
    } else {
      await API.post(`/projects/${pid}/tasks`, payload)
      toast.success('Užduotis sukurta')
    }
    taskModalOpen.value = false
    await loadTasksForProject(pid)
  } catch (e) {
    taskError.value = e.response?.data?.error || 'Nepavyko išsaugoti užduoties'
  } finally {
    taskSaving.value = false
  }
}

async function removeTask(projectId, taskId) {
  const ok = await confirmDialog.value.show('Ar tikrai norite pašalinti šią užduotį?')
  if (!ok) return
  await API.delete(`/projects/${projectId}/tasks/${taskId}`)
  toast.success('Užduotis pašalinta')
  await loadTasksForProject(projectId)
}

// ── WorkHours (3rd level) CRUD ──
function openHoursModal(projectId, task, entry = null) {
  hoursModalProjectId.value = projectId
  hoursModalTaskId.value = task.id
  hoursModalTaskTitle.value = task.title
  editHoursId.value = entry ? entry.id : null
  hoursForm.value = entry
    ? {
        date: entry.date,
        start_time: entry.start_time || '08:00',
        end_time: entry.end_time || '17:00',
        lunch_break: entry.lunch_break ?? 0,
        notes: entry.notes || '',
      }
    : { date: todayStr, start_time: '08:00', end_time: '17:00', lunch_break: 60, notes: '' }
  hoursError.value = ''
  hoursModalOpen.value = true
}

async function saveTaskHours() {
  hoursError.value = ''
  hoursSaving.value = true
  const pid = hoursModalProjectId.value
  const tid = hoursModalTaskId.value
  try {
    if (editHoursId.value) {
      await API.put(`/projects/${pid}/tasks/${tid}/hours/${editHoursId.value}`, hoursForm.value)
      toast.success('Darbo laiko įrašas atnaujintas')
    } else {
      await API.post(`/projects/${pid}/tasks/${tid}/hours`, hoursForm.value)
      toast.success('Darbo valandos pridėtos')
    }
    hoursModalOpen.value = false
    await loadHoursForTask(pid, tid)
  } catch (e) {
    hoursError.value = e.response?.data?.error || 'Nepavyko išsaugoti darbo valandų'
  } finally {
    hoursSaving.value = false
  }
}

async function removeTaskHours(projectId, taskId, entryId) {
  const ok = await confirmDialog.value.show('Ar tikrai norite ištrinti šį darbo laiko įrašą?')
  if (!ok) return
  await API.delete(`/projects/${projectId}/tasks/${taskId}/hours/${entryId}`)
  toast.success('Darbo laiko įrašas pašalintas')
  await loadHoursForTask(projectId, taskId)
}

// ── Composite Summary Modal ──
async function openSummaryModal(projectId) {
  summaryModalOpen.value = true
  summaryLoading.value = true
  summaryData.value = null
  try {
    const res = await API.get(`/projects/${projectId}/summary`)
    summaryData.value = res.data
  } catch (e) {
    toast.error(e.response?.data?.error || 'Nepavyko gauti suvestinės')
    summaryModalOpen.value = false
  } finally {
    summaryLoading.value = false
  }
}

onMounted(loadProjects)
</script>

<style scoped>
.projects-panel { display: flex; flex-direction: column; gap: 16px; }

.panel-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

.panel-header h2 { margin: 0; }
.panel-sub { font-size: 13px; color: var(--text); margin-top: 2px; }

.add-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 9px 16px;
  background: var(--accent);
  color: #fff;
  border: none;
  border-radius: var(--radius-sm);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
  font-family: inherit;
  transition: background 0.15s, transform 0.1s;
}

.add-btn svg { width: 16px; height: 16px; }
.add-btn:hover { background: var(--accent-hover); transform: translateY(-1px); }

.add-task-btn, .add-hours-btn {
  padding: 6px 12px;
  background: var(--accent);
  color: #fff;
  border: none;
  border-radius: var(--radius-sm);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  font-family: inherit;
}

.add-task-btn:hover, .add-hours-btn:hover { background: var(--accent-hover); }

.filter-bar {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 10px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 12px 14px;
  box-shadow: var(--shadow-sm);
}

@media (max-width: 768px) {
  .filter-bar { grid-template-columns: 1fr; }
}

.search-field input { width: 100%; }
.filter-selects { display: flex; gap: 8px; flex-wrap: wrap; }

.visually-hidden {
  position: absolute;
  clip-path: inset(50%);
  overflow: hidden;
  width: 1px;
  height: 1px;
  white-space: nowrap;
}

.project-list { list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: 10px; }

.project-card-wrap {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
  transition: border-color 0.15s;
}

.project-card-wrap:hover { border-color: var(--accent-border); }

.project-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 14px 18px;
  flex-wrap: wrap;
}

.project-card.completed { background: var(--muted); }
.project-card.completed .project-name { text-decoration: line-through; color: var(--text); }

.project-info { display: flex; flex-direction: column; gap: 4px; flex: 1; min-width: 220px; }
.project-title-line { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.project-name { font-size: 15px; font-weight: 600; color: var(--text-h); }
.project-address { font-size: 12px; color: var(--text); }
.project-actions { display: flex; gap: 7px; flex-wrap: wrap; }

.proj-status-pill {
  font-size: 11px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 99px;
}
.proj-status-pill.active { background: var(--accent-bg); color: var(--accent); }
.proj-status-pill.done { background: var(--success-bg); color: #166534; }

.tasks-btn, .summary-btn, .edit-btn, .delete-btn, .hours-btn {
  padding: 5px 11px;
  background: transparent;
  border: 1.5px solid var(--border);
  border-radius: var(--radius-sm);
  font-size: 12px;
  font-weight: 500;
  color: var(--text);
  cursor: pointer;
  font-family: inherit;
  transition: border-color 0.15s, color 0.15s, background 0.15s;
}

.tasks-btn { border-color: var(--accent-border); color: var(--accent); background: var(--accent-bg); }
.tasks-btn:hover { background: var(--accent); color: #fff; }
.summary-btn:hover, .hours-btn:hover { border-color: var(--accent); color: var(--accent); background: var(--accent-bg); }
.edit-btn:hover { border-color: var(--accent); color: var(--accent); }
.delete-btn:hover { border-color: var(--danger); color: var(--danger); }

.complete-btn {
  padding: 5px 11px;
  background: transparent;
  border: 1.5px solid #16a34a;
  border-radius: var(--radius-sm);
  font-size: 12px;
  font-weight: 500;
  color: #16a34a;
  cursor: pointer;
  font-family: inherit;
}

.complete-btn:hover { background: #16a34a; color: #fff; }

/* Tasks & Hours nested levels */
.tasks-section {
  border-top: 1px solid var(--border);
  background: var(--muted);
  padding: 14px 18px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.tasks-header { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px; }
h4 { margin: 0; font-size: 13px; color: var(--text-h); }

.task-list { list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: 8px; }

.task-wrap {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  overflow: hidden;
}

.task-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 10px 14px;
  flex-wrap: wrap;
}

.task-info { display: flex; flex-direction: column; gap: 3px; flex: 1; min-width: 180px; }
.task-title-row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.task-title { font-size: 13.5px; font-weight: 600; color: var(--text-h); }
.task-desc { font-size: 12px; color: var(--text); }
.task-actions { display: flex; gap: 6px; flex-wrap: wrap; }

.task-badge { font-size: 11px; font-weight: 600; padding: 2px 8px; border-radius: 99px; }
.task-badge.todo { background: var(--muted); color: var(--text); border: 1px solid var(--border); }
.task-badge.in_progress { background: var(--accent-bg); color: var(--accent); }
.task-badge.done { background: var(--success-bg); color: #166534; }

.hours-section {
  border-top: 1px dashed var(--border);
  background: var(--bg);
  padding: 12px 14px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.hours-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-h);
  flex-wrap: wrap;
  gap: 8px;
}

.hours-list { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 6px; }
.hours-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 8px 10px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 6px;
  font-size: 12.5px;
  flex-wrap: wrap;
}
.hours-meta { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.hours-pill { background: var(--accent-bg); color: var(--accent); font-weight: 600; padding: 1px 8px; border-radius: 99px; font-size: 11px; }
.hours-time { color: var(--text); font-family: var(--mono); font-size: 11.5px; }
.hours-notes { color: var(--text); font-style: italic; }

/* Pagination */
.pagination-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 14px;
  padding: 10px 14px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  flex-wrap: wrap;
}

.page-info { font-size: 12.5px; color: var(--text); font-weight: 500; }
.page-btns { display: flex; gap: 8px; }
.page-btn {
  padding: 6px 12px;
  border-radius: var(--radius-sm);
  border: 1.5px solid var(--border);
  background: var(--surface);
  color: var(--text-h);
  font-size: 12.5px;
  font-weight: 500;
  cursor: pointer;
  font-family: inherit;
}
.page-btn:disabled { opacity: 0.45; cursor: default; }

/* Modal forms & controls */
.modal-form { display: flex; flex-direction: column; gap: 14px; }
.modal-context { font-size: 13px; color: var(--text); background: var(--muted); padding: 8px 12px; border-radius: var(--radius-sm); }

.field { display: flex; flex-direction: column; gap: 5px; }
.two-cols { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }
@media (max-width: 480px) { .two-cols { grid-template-columns: 1fr; } }

label { font-size: 13px; font-weight: 500; color: var(--text-h); }

input, select, textarea {
  padding: 9px 12px;
  border: 1.5px solid var(--border);
  border-radius: var(--radius-sm);
  background: var(--surface);
  color: var(--text-h);
  font-size: 14px;
  font-family: inherit;
  transition: border-color 0.15s, box-shadow 0.15s;
}

textarea { resize: vertical; min-height: 60px; }

input:focus, select:focus, textarea:focus {
  outline: none;
  border-color: var(--accent);
  box-shadow: 0 0 0 3px var(--accent-ring);
}

.checkbox-field {
  display: flex;
  align-items: center;
  gap: 8px;
}

.checkbox-field input {
  width: 16px;
  height: 16px;
  accent-color: var(--accent);
}

.radio-fieldset {
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 10px 14px;
  margin: 0;
}

.radio-fieldset legend {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-h);
  padding: 0 6px;
}

.radio-group {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}

.radio-option {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 13.5px;
  cursor: pointer;
}

.radio-option input {
  width: 16px;
  height: 16px;
  accent-color: var(--accent);
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 4px;
}

button[type="submit"] {
  padding: 9px 18px;
  background: var(--accent);
  color: #fff;
  border: none;
  border-radius: var(--radius-sm);
  font-size: 13.5px;
  font-weight: 600;
  cursor: pointer;
  font-family: inherit;
}

button[type="submit"]:hover { background: var(--accent-hover); }

.cancel-btn {
  padding: 9px 16px;
  background: transparent;
  border: 1.5px solid var(--border);
  border-radius: var(--radius-sm);
  font-size: 13.5px;
  font-weight: 500;
  color: var(--text);
  cursor: pointer;
  font-family: inherit;
}

/* Summary modal */
.summary-content { display: flex; flex-direction: column; gap: 14px; }
.summary-proj-head h3 { margin: 0 0 4px; }
.summary-addr { font-size: 12.5px; color: var(--text); }
.summary-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
.sum-box { background: var(--muted); border: 1px solid var(--border); border-radius: var(--radius-sm); padding: 12px; text-align: center; display: flex; flex-direction: column; gap: 3px; }
.sum-val { font-size: 22px; font-weight: 700; color: var(--accent); font-family: var(--heading-font); }
.sum-lbl { font-size: 11px; text-transform: uppercase; color: var(--text); font-weight: 600; }
.sum-task-list { list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: 6px; }
.sum-task-row { display: flex; justify-content: space-between; padding: 8px 12px; background: var(--muted); border-radius: 6px; font-size: 13px; }

.loading, .loading-sm { display: flex; align-items: center; justify-content: center; gap: 8px; padding: 24px 0; font-size: 13.5px; color: var(--text); }
.empty { color: var(--text); font-size: 13px; margin: 0; }
.error { color: var(--danger); font-size: 13px; background: var(--danger-bg); padding: 8px 12px; border-radius: var(--radius-sm); margin: 0; }
</style>
