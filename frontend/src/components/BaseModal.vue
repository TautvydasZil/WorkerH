<template>
  <dialog
    ref="dialogEl"
    class="wh-modal"
    :style="{ maxWidth }"
    closedby="any"
    :aria-labelledby="titleId"
    @click="onBackdropClick"
    @close="onNativeClose"
  >
    <div class="wh-modal-box">
      <div class="wh-modal-head">
        <h1 :id="titleId" class="wh-modal-title">{{ title }}</h1>
        <button type="button" class="wh-modal-close" aria-label="Uždaryti langą" @click="close">
          <svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">
            <path d="M6.28 5.22a.75.75 0 00-1.06 1.06L8.94 10l-3.72 3.72a.75.75 0 101.06 1.06L10 11.06l3.72 3.72a.75.75 0 101.06-1.06L11.06 10l3.72-3.72a.75.75 0 00-1.06-1.06L10 8.94 6.28 5.22z" />
          </svg>
        </button>
      </div>
      <div class="wh-modal-body">
        <slot />
      </div>
    </div>
  </dialog>
</template>

<script setup>
import { ref, watch, useId, onMounted } from 'vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  title: { type: String, required: true },
  maxWidth: { type: String, default: '560px' },
})

const emit = defineEmits(['close', 'update:open'])

const dialogEl = ref(null)
const titleId = useId()
const supportsClosedBy = 'closedBy' in HTMLDialogElement.prototype

watch(
  () => props.open,
  (isOpen) => {
    const el = dialogEl.value
    if (!el) return
    if (isOpen && !el.open) {
      el.showModal()
    } else if (!isOpen && el.open) {
      el.close()
    }
  }
)

onMounted(() => {
  if (props.open && dialogEl.value && !dialogEl.value.open) {
    dialogEl.value.showModal()
  }
})

function close() {
  if (dialogEl.value?.open) {
    dialogEl.value.close()
  }
}

function onNativeClose() {
  emit('update:open', false)
  emit('close')
}

function onBackdropClick(event) {
  if (supportsClosedBy) return
  const el = dialogEl.value
  if (!el || event.target !== el) return
  const rect = el.getBoundingClientRect()
  const inside =
    rect.top <= event.clientY &&
    event.clientY <= rect.top + rect.height &&
    rect.left <= event.clientX &&
    event.clientX <= rect.left + rect.width
  if (!inside) el.close()
}

defineExpose({ close })
</script>

<style scoped>
.wh-modal {
  padding: 0;
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  background: var(--surface);
  color: var(--text);
  width: min(94dvw, 100%);
  max-height: 90dvh;
  margin: auto;
  box-shadow: var(--shadow-lg);
  overflow: hidden;
}

.wh-modal[open] {
  display: flex;
  flex-direction: column;
  animation: wh-modal-in 0.2s cubic-bezier(0.16, 1, 0.3, 1);
}

.wh-modal-box {
  display: flex;
  flex-direction: column;
  max-height: 90dvh;
  overflow: hidden;
}

.wh-modal-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 16px 22px;
  border-bottom: 1px solid var(--border);
  background: var(--muted);
  flex-shrink: 0;
}

.wh-modal-title {
  font-size: 17px;
  font-weight: 700;
  color: var(--text-h);
  margin: 0;
}

.wh-modal-close {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  background: var(--surface);
  color: var(--text);
  cursor: pointer;
  transition: border-color 0.15s, color 0.15s, background 0.15s;
}

.wh-modal-close:hover {
  border-color: var(--accent-border);
  color: var(--accent);
  background: var(--accent-bg);
}

.wh-modal-close svg {
  width: 16px;
  height: 16px;
}

.wh-modal-body {
  padding: 20px 22px;
  overflow-y: auto;
}
</style>
