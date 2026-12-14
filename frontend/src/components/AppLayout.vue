<template>
  <div class="wh-shell">
    <!-- ── HEADER (Specifinis tamsiai mėlynas navigacijos stilius) ── -->
    <header class="wh-header">
      <div class="wh-header-inner">
        <div class="wh-brand-wrap">
          <button type="button" class="wh-brand-btn" @click="selectTab(defaultTab)">
            <span class="wh-logo-badge" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
                <circle cx="12" cy="12" r="9" />
                <path d="M12 7v5l3.5 2" stroke-linecap="round" stroke-linejoin="round" />
              </svg>
            </span>
            <span class="wh-brand-text">
              <strong>WorkerH</strong>
              <small v-if="subtitle">{{ subtitle }}</small>
            </span>
          </button>
        </div>

        <!-- Desktop horizontal navigation (> 768px) -->
        <nav class="wh-nav-desktop" aria-label="Pagrindinė navigacija">
          <button
            v-for="item in navItems"
            :key="item.key"
            type="button"
            :class="['wh-hdr-link', { 'is-active': activeTab === item.key }]"
            :aria-current="activeTab === item.key ? 'page' : undefined"
            @click="selectTab(item.key)"
          >
            <svg class="wh-nav-svg" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">
              <path v-if="item.icon === 'home'" d="M10.707 2.293a1 1 0 00-1.414 0l-7 7a1 1 0 001.414 1.414L4 10.414V17a1 1 0 001 1h2a1 1 0 001-1v-2a1 1 0 011-1h2a1 1 0 011 1v2a1 1 0 001 1h2a1 1 0 001-1v-6.586l.293.293a1 1 0 001.414-1.414l-7-7z" />
              <path v-else-if="item.icon === 'clock'" fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clip-rule="evenodd" />
              <path v-else-if="item.icon === 'projects'" d="M2 6a2 2 0 012-2h5l2 2h5a2 2 0 012 2v6a2 2 0 01-2 2H4a2 2 0 01-2-2V6z" />
              <path v-else-if="item.icon === 'calendar'" fill-rule="evenodd" d="M6 2a1 1 0 00-1 1v1H4a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V6a2 2 0 00-2-2h-1V3a1 1 0 10-2 0v1H7V3a1 1 0 00-1-1zm0 5a1 1 0 000 2h8a1 1 0 100-2H6z" clip-rule="evenodd" />
              <path v-else-if="item.icon === 'users'" d="M9 6a3 3 0 11-6 0 3 3 0 016 0zM17 6a3 3 0 11-6 0 3 3 0 016 0zM12.93 17c.046-.327.07-.66.07-1a6.97 6.97 0 00-1.5-4.33A5 5 0 0119 16v1h-6.07zM6 11a5 5 0 015 5v1H1v-1a5 5 0 015-5z" />
              <path v-else-if="item.icon === 'mail'" d="M2.003 5.884L10 9.882l7.997-3.998A2 2 0 0016 4H4a2 2 0 00-1.997 1.884z M18 8.118l-8 4-8-4V14a2 2 0 002 2h12a2 2 0 002-2V8.118z" />
              <path v-else-if="item.icon === 'chart'" d="M2 11a1 1 0 011-1h2a1 1 0 011 1v5a1 1 0 01-1 1H3a1 1 0 01-1-1v-5zM8 7a1 1 0 011-1h2a1 1 0 011 1v9a1 1 0 01-1 1H9a1 1 0 01-1-1V7zM14 4a1 1 0 011-1h2a1 1 0 011 1v12a1 1 0 01-1 1h-2a1 1 0 01-1-1V4z" />
              <path v-else fill-rule="evenodd" d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z" clip-rule="evenodd" />
            </svg>
            <span>{{ item.label }}</span>
            <span v-if="item.badge" class="wh-nav-badge">{{ item.badge }}</span>
          </button>

          <router-link
            v-for="rLink in roleLinks"
            :key="rLink.to"
            :to="rLink.to"
            class="wh-hdr-link wh-hdr-route"
          >
            <svg class="wh-nav-svg" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">
              <path fill-rule="evenodd" d="M11.49 3.17c-.38-1.56-2.6-1.56-2.98 0a1.532 1.532 0 01-2.286.948c-1.372-.836-2.942.734-2.106 2.106.54.886.061 2.042-.947 2.287-1.561.379-1.561 2.6 0 2.978a1.532 1.532 0 01.947 2.287c-.836 1.372.734 2.942 2.106 2.106a1.532 1.532 0 012.287.947c.379 1.561 2.6 1.561 2.978 0a1.533 1.533 0 012.287-.947c1.372.836 2.942-.734 2.106-2.106a1.533 1.533 0 01.947-2.287c1.561-.379 1.561-2.6 0-2.978a1.532 1.532 0 01-.947-2.287c.836-1.372-.734-2.942-2.106-2.106a1.532 1.532 0 01-2.287-.947zM10 13a3 3 0 100-6 3 3 0 000 6z" clip-rule="evenodd" />
            </svg>
            <span>{{ rLink.label }}</span>
          </router-link>
        </nav>

        <div class="wh-header-actions">
          <span class="wh-user-badge">
            {{ user?.first_name }} {{ user?.last_name }} · {{ roleLabel(user?.role) }}
          </span>

          <ThemeToggle class="wh-hdr-theme" />

          <button type="button" class="wh-hdr-logout" @click="emit('logout')">
            <svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">
              <path fill-rule="evenodd" d="M3 3a1 1 0 00-1 1v12a1 1 0 102 0V4a1 1 0 00-1-1zm10.293 9.293a1 1 0 001.414 1.414l3-3a1 1 0 000-1.414l-3-3a1 1 0 10-1.414 1.414L14.586 9H7a1 1 0 100 2h7.586l-1.293 1.293z" clip-rule="evenodd" />
            </svg>
            <span>Atsijungti</span>
          </button>

          <!-- Mobile Hamburger Toggle (<= 768px) -->
          <button
            type="button"
            class="wh-hamburger"
            :aria-expanded="mobileMenuOpen"
            aria-controls="wh-mobile-drawer"
            aria-label="Atidaryti navigacijos meniu"
            @click="mobileMenuOpen = !mobileMenuOpen"
          >
            <svg v-if="!mobileMenuOpen" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true">
              <path stroke-linecap="round" d="M4 6h16M4 12h16M4 18h16" />
            </svg>
            <svg v-else viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true">
              <path stroke-linecap="round" d="M6 6l12 12M18 6l-12 12" />
            </svg>
          </button>
        </div>
      </div>

      <!-- Mobile Drawer Menu (<= 768px) -->
      <Transition name="drawer">
        <nav
          v-if="mobileMenuOpen"
          id="wh-mobile-drawer"
          class="wh-nav-mobile"
          aria-label="Mobilioji navigacija"
        >
          <button
            v-for="item in navItems"
            :key="'m-' + item.key"
            type="button"
            :class="['wh-mobile-link', { 'is-active': activeTab === item.key }]"
            :aria-current="activeTab === item.key ? 'page' : undefined"
            @click="selectTab(item.key)"
          >
            <span>{{ item.label }}</span>
            <span v-if="item.badge" class="wh-nav-badge">{{ item.badge }}</span>
          </button>

          <router-link
            v-for="rLink in roleLinks"
            :key="'mr-' + rLink.to"
            :to="rLink.to"
            class="wh-mobile-link"
            @click="mobileMenuOpen = false"
          >
            <span>{{ rLink.label }}</span>
          </router-link>

          <div class="wh-mobile-footer-row">
            <button type="button" class="wh-mobile-action" @click="infoModalOpen = true; mobileMenuOpen = false">
              Apie sistemą
            </button>
            <button type="button" class="wh-mobile-action danger" @click="emit('logout')">
              Atsijungti
            </button>
          </div>
        </nav>
      </Transition>
    </header>

    <!-- ── CONTENT (Pagrindinio tinklelio sritis) ── -->
    <main class="wh-main">
      <div class="wh-main-container">
        <slot />
      </div>
    </main>

    <!-- ── FOOTER (Tamsi struktūrizuota poraštė su atskiru nuorodų ir mygtukų stiliumi) ── -->
    <footer class="wh-footer">
      <div class="wh-footer-grid">
        <div class="wh-footer-col">
          <div class="wh-footer-brand">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
              <circle cx="12" cy="12" r="9" />
              <path d="M12 7v5l3.5 2" stroke-linecap="round" stroke-linejoin="round" />
            </svg>
            <strong>WorkerH</strong>
          </div>
          <p class="wh-footer-desc">
            Įmonės darbuotojų darbo laiko apskaitos, projektų užduočių valdymo bei atostogų ir nedarbingumo tvarkymo sistema.
          </p>
        </div>

        <div class="wh-footer-col">
          <h4 class="wh-footer-heading">Dokumentacija ir Informacija</h4>
          <ul class="wh-footer-links">
            <li>
              <a :href="`${apiBase}/docs`" target="_blank" rel="noopener">
                <svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><path d="M9 4.804A7.968 7.968 0 005.5 4c-1.255 0-2.443.29-3.5.804v10A7.969 7.969 0 015.5 14c1.669 0 3.218.51 4.5 1.385A7.962 7.962 0 0114.5 14c1.255 0 2.443.29 3.5.804v-10A7.968 7.968 0 0014.5 4c-1.255 0-2.443.29-3.5.804V12a1 1 0 11-2 0V4.804z"/></svg>
                Swagger UI (OpenAPI 3.0)
              </a>
            </li>
            <li>
              <a :href="`${apiBase}/openapi.json`" target="_blank" rel="noopener">
                <svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><path fill-rule="evenodd" d="M12.316 3.051a1 1 0 01.633 1.265l-4 12a1 1 0 11-1.898-.632l4-12a1 1 0 011.265-.633zM5.707 6.293a1 1 0 010 1.414L3.414 10l2.293 2.293a1 1 0 11-1.414 1.414l-3-3a1 1 0 010-1.414l3-3a1 1 0 011.414 0zm8.586 0a1 1 0 011.414 0l3 3a1 1 0 010 1.414l-3 3a1 1 0 11-1.414-1.414L16.586 10l-2.293-2.293a1 1 0 010-1.414z" clip-rule="evenodd"/></svg>
                OpenAPI JSON schema
              </a>
            </li>
            <li>
              <button type="button" class="wh-footer-link-btn" @click="infoModalOpen = true">
                <svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a.75.75 0 000 1.5h.253a.25.25 0 01.244.304l-.459 2.066A1.75 1.75 0 0010.747 15H11a.75.75 0 000-1.5h-.253a.25.25 0 01-.244-.304l.459-2.066A1.75 1.75 0 009.253 9H9z" clip-rule="evenodd"/></svg>
                Darbo laiko apskaitos taisyklės
              </button>
            </li>
          </ul>
        </div>

        <div class="wh-footer-col">
          <h4 class="wh-footer-heading">Naudotojas ir būsena</h4>
          <div class="wh-footer-status">
            <span class="wh-status-dot" aria-hidden="true"></span>
            <span>Sistema aktyvi · {{ user?.first_name }} {{ user?.last_name }} ({{ roleLabel(user?.role) }})</span>
          </div>
          <p class="wh-footer-copy">© 2026 WorkerH · KTU IF T120B165</p>
        </div>
      </div>
    </footer>

    <!-- ── MODAL: Darbo laiko apskaitos taisyklės ir sistemos informacija ── -->
    <BaseModal v-model:open="infoModalOpen" title="Apie „WorkerH“ sistemą ir taisykles" maxWidth="540px">
      <div class="jwt-modal-content">
        <p class="jwt-intro">
          Sistema skirta automatizuoti įmonės darbuotojų darbo laiko apskaitą pagal hierarchiją:
          <strong>Projektas → Užduotis → Darbo laikas</strong>.
        </p>

        <ul class="rules-list">
          <li><strong>Darbo laiko įrašai:</strong> nurodoma data, darbo pradžia, pabaiga, pietų pertraukos trukmė ir dienos darbų komentaras. Laikai negali persidengti tarpusavyje.</li>
          <li><strong>Atostogos ir nedarbingumas:</strong> atostogų prašymus patvirtina arba atmeta vadybininkas; patvirtintomis atostogų ar ligos dienomis darbo valandų vesti negalima.</li>
          <li><strong>Paskyros registracija:</strong> nauji naudotojai registruojasi tik per administratoriaus arba vadybininko el. paštu išsiųstą vienkartinį pakvietimą.</li>
        </ul>

        <div class="jwt-modal-actions">
          <button type="button" class="wh-btn-primary" @click="infoModalOpen = false">Supratau</button>
        </div>
      </div>
    </BaseModal>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import ThemeToggle from './ThemeToggle.vue'
import BaseModal from './BaseModal.vue'

const props = defineProps({
  user: { type: Object, default: null },
  subtitle: { type: String, default: '' },
  navItems: { type: Array, default: () => [] },
  activeTab: { type: String, default: 'home' },
  defaultTab: { type: String, default: 'home' },
  roleLinks: { type: Array, default: () => [] },
})

const emit = defineEmits(['update:activeTab', 'logout'])

const mobileMenuOpen = ref(false)
const infoModalOpen = ref(false)
const apiBase = (import.meta.env.VITE_API_BASE || '/api').replace(/\/$/, '')

const roleLabels = { worker: 'Darbuotojas', manager: 'Vadybininkas', admin: 'Administratorius' }
const roleLabel = (r) => roleLabels[r] ?? (r || 'Svečias')

function selectTab(key) {
  emit('update:activeTab', key)
  mobileMenuOpen.value = false
}
</script>

<style scoped>
.wh-shell {
  min-height: 100dvh;
  display: flex;
  flex-direction: column;
  background: var(--bg);
}

/* ── HEADER ── */
.wh-header {
  position: sticky;
  top: 0;
  z-index: 50;
  background: var(--header-bg);
  color: var(--header-text);
  box-shadow: var(--shadow-md);
  border-bottom: 1px solid rgba(255, 255, 255, 0.12);
}

.wh-header-inner {
  max-width: 1200px;
  margin: 0 auto;
  padding: 10px clamp(14px, 3vw, 28px);
  display: flex;
  align-items: center;
  gap: 14px;
}

.wh-brand-btn {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  background: none;
  border: none;
  padding: 0;
  color: #ffffff;
  cursor: pointer;
  text-align: left;
  font-family: var(--heading-font);
}

.wh-logo-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  border-radius: 9px;
  background: rgba(255, 255, 255, 0.16);
  border: 1px solid rgba(255, 255, 255, 0.25);
  color: #ffffff;
  flex-shrink: 0;
}

.wh-logo-badge svg {
  width: 20px;
  height: 20px;
}

.wh-brand-text {
  display: flex;
  flex-direction: column;
  line-height: 1.15;
}

.wh-brand-text strong {
  font-size: 16px;
  letter-spacing: -0.02em;
}

.wh-brand-text small {
  font-size: 11px;
  color: rgba(224, 231, 255, 0.78);
  font-family: var(--sans);
  font-weight: 500;
}

.wh-nav-desktop {
  display: flex;
  align-items: center;
  gap: 4px;
  flex: 1;
  overflow-x: auto;
  padding: 2px 0;
}

.wh-hdr-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 7px 12px;
  border: 1px solid transparent;
  border-radius: var(--radius-sm);
  background: transparent;
  color: rgba(224, 231, 255, 0.85);
  font-size: 13px;
  font-weight: 500;
  font-family: inherit;
  text-decoration: none;
  white-space: nowrap;
  cursor: pointer;
  transition: background 0.15s, color 0.15s, border-color 0.15s;
}

.wh-hdr-link:hover {
  background: rgba(255, 255, 255, 0.12);
  color: #ffffff;
}

.wh-hdr-link.is-active {
  background: rgba(255, 255, 255, 0.2);
  border-color: rgba(255, 255, 255, 0.28);
  color: #ffffff;
  font-weight: 600;
}

.wh-hdr-route {
  border-color: rgba(199, 210, 254, 0.35);
  background: rgba(99, 102, 241, 0.25);
}

.wh-nav-svg {
  width: 15px;
  height: 15px;
  flex-shrink: 0;
}

.wh-nav-badge {
  background: #f59e0b;
  color: #0f172a;
  font-size: 10px;
  font-weight: 700;
  padding: 1px 6px;
  border-radius: 99px;
}

.wh-header-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-left: auto;
}

.wh-user-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 12px;
  border-radius: 99px;
  background: rgba(255, 255, 255, 0.12);
  border: 1px solid rgba(255, 255, 255, 0.22);
  color: #e0e7ff;
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
}

.wh-hdr-theme {
  border-color: rgba(255, 255, 255, 0.25) !important;
  color: #e0e7ff !important;
}

.wh-hdr-logout {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 6px 12px;
  border: 1px solid rgba(255, 255, 255, 0.26);
  border-radius: var(--radius-sm);
  background: rgba(239, 68, 68, 0.16);
  color: #fee2e2;
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
  font-family: inherit;
  transition: background 0.15s, border-color 0.15s;
}

.wh-hdr-logout:hover {
  background: rgba(239, 68, 68, 0.35);
  border-color: rgba(254, 202, 202, 0.6);
}

.wh-hdr-logout svg {
  width: 14px;
  height: 14px;
}

.wh-hamburger {
  display: none;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  padding: 0;
  border: 1px solid rgba(255, 255, 255, 0.28);
  border-radius: var(--radius-sm);
  background: rgba(255, 255, 255, 0.12);
  color: #ffffff;
  cursor: pointer;
}

.wh-hamburger svg {
  width: 20px;
  height: 20px;
}

.wh-nav-mobile {
  display: none;
}

/* Breakpoint 768px: Desktop horizontal vs Mobile Hamburger */
@media (max-width: 768px) {
  .wh-nav-desktop,
  .wh-hdr-logout,
  .wh-user-badge {
    display: none;
  }

  .wh-hamburger {
    display: inline-flex;
  }

  .wh-nav-mobile {
    display: flex;
    flex-direction: column;
    gap: 6px;
    padding: 12px 16px 16px;
    border-top: 1px solid rgba(255, 255, 255, 0.14);
    background: rgba(15, 23, 42, 0.96);
  }

  .wh-mobile-link {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 14px;
    border: 1px solid transparent;
    border-radius: var(--radius-sm);
    background: rgba(255, 255, 255, 0.06);
    color: #e2e8f0;
    text-decoration: none;
    font-size: 14px;
    font-weight: 500;
    font-family: inherit;
    cursor: pointer;
  }

  .wh-mobile-link.is-active {
    background: var(--accent);
    color: #ffffff;
  }

  .wh-mobile-footer-row {
    display: flex;
    gap: 8px;
    margin-top: 6px;
    padding-top: 10px;
    border-top: 1px solid rgba(255, 255, 255, 0.12);
  }

  .wh-mobile-action {
    flex: 1;
    padding: 9px 12px;
    border-radius: var(--radius-sm);
    border: 1px solid rgba(255, 255, 255, 0.22);
    background: transparent;
    color: #e2e8f0;
    font-size: 13px;
    font-weight: 500;
    cursor: pointer;
    font-family: inherit;
  }

  .wh-mobile-action.danger {
    background: rgba(239, 68, 68, 0.2);
    border-color: rgba(248, 113, 113, 0.4);
    color: #fecaca;
  }
}

.drawer-enter-active,
.drawer-leave-active {
  transition: opacity 0.18s ease, transform 0.18s ease;
}
.drawer-enter-from,
.drawer-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

/* ── CONTENT ── */
.wh-main {
  flex: 1;
  width: 100%;
  padding: clamp(16px, 3vw, 28px);
}

.wh-main-container {
  max-width: 1180px;
  margin: 0 auto;
  width: 100%;
}

/* ── FOOTER ── */
.wh-footer {
  background: var(--footer-bg);
  color: var(--footer-text);
  border-top: 3px solid var(--accent);
  padding: 28px clamp(16px, 3vw, 28px);
  margin-top: auto;
}

.wh-footer-grid {
  max-width: 1180px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
}

@media (max-width: 768px) {
  .wh-footer-grid {
    grid-template-columns: 1fr;
    gap: 18px;
  }
}

.wh-footer-brand {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: #ffffff;
  font-family: var(--heading-font);
  font-size: 16px;
  margin-bottom: 8px;
}

.wh-footer-brand svg {
  width: 18px;
  height: 18px;
  color: #818cf8;
}

.wh-footer-desc {
  font-size: 12.5px;
  line-height: 1.6;
  color: #94a3b8;
}

.wh-footer-heading {
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #e2e8f0;
  margin: 0 0 10px;
}

.wh-footer-links {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.wh-footer-links a,
.wh-footer-link-btn {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  color: #94a3b8;
  text-decoration: none;
  background: none;
  border: none;
  padding: 0;
  font-size: 13px;
  font-family: inherit;
  cursor: pointer;
  transition: color 0.15s, transform 0.15s;
}

.wh-footer-links a:hover,
.wh-footer-link-btn:hover {
  color: #818cf8;
  text-decoration: underline;
  transform: translateX(2px);
}

.wh-footer-links svg {
  width: 14px;
  height: 14px;
  flex-shrink: 0;
}

.wh-footer-status {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12.5px;
  color: #cbd5e1;
  margin-bottom: 10px;
}

.wh-status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #22c55e;
  box-shadow: 0 0 0 3px rgba(34, 197, 94, 0.25);
  animation: wh-pulse-dot 2s infinite;
  flex-shrink: 0;
}

.wh-footer-copy {
  font-size: 11.5px;
  color: #64748b;
  margin-top: 12px;
}

/* ── Info / Rules Modal ── */
.jwt-modal-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.jwt-intro {
  font-size: 13px;
  line-height: 1.55;
  color: var(--text);
}

.rules-list {
  margin: 0;
  padding-left: 18px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  font-size: 13px;
  line-height: 1.5;
  color: var(--text);
}

.rules-list li strong {
  color: var(--heading, var(--text));
}

.jwt-modal-actions {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  justify-content: flex-end;
  padding-top: 6px;
}

.wh-btn-primary {
  padding: 9px 16px;
  border-radius: var(--radius-sm);
  border: none;
  background: var(--accent);
  color: #fff;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  font-family: inherit;
}

.wh-btn-primary:hover {
  background: var(--accent-hover);
}

.wh-btn-secondary {
  padding: 9px 16px;
  border-radius: var(--radius-sm);
  border: 1.5px solid var(--border);
  background: transparent;
  color: var(--text);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  font-family: inherit;
}
</style>
