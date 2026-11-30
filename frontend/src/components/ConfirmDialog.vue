<template>
  <dialog
    ref="dialogEl"
    class="confirm-dialog"
    closedby="any"
    :aria-labelledby="msgId"
    @click="onBackdropClick"
    @close="onNativeClose"
  >
    <div class="dialog-inner">
      <p :id="msgId" class="message">{{ message }}</p>
      <div class="actions">
        <button type="button" class="btn-cancel" autofocus @click="handleCancel">Atšaukti</button>
        <button type="button" class="btn-confirm" @click="handleConfirm">Patvirtinti</button>
      </div>
    </div>
  </dialog>
</template>

<script setup>
import { ref, useId } from 'vue'

const dialogEl = ref(null)
const message = ref('')
const msgId = useId()
let resolveFn = null
const supportsClosedBy = 'closedBy' in HTMLDialogElement.prototype

function show(msg) {
  message.value = msg
  if (dialogEl.value && !dialogEl.value.open) {
    dialogEl.value.showModal()
  }
  return new Promise((r) => {
    resolveFn = r
  })
}

function finish(result) {
  const fn = resolveFn
  resolveFn = null
  if (dialogEl.value?.open) {
    dialogEl.value.close()
  }
  fn?.(result)
}

function handleConfirm() {
  finish(true)
}

function handleCancel() {
  finish(false)
}

function onNativeClose() {
  if (resolveFn) {
    const fn = resolveFn
    resolveFn = null
    fn(false)
  }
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
  if (!inside) finish(false)
}

defineExpose({ show })
</script>

<style scoped>
.confirm-dialog {
  padding: 0;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  width: min(92dvw, 380px);
  margin: auto;
  box-shadow: var(--shadow-lg);
}

.confirm-dialog[open] {
  display: block;
  animation: wh-modal-in 0.18s cubic-bezier(0.16, 1, 0.3, 1);
}

.dialog-inner {
  padding: 26px 26px 22px;
}

.message {
  font-size: 15px;
  color: var(--text-h);
  font-weight: 500;
  margin: 0 0 22px;
  line-height: 1.5;
}

.actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
}

.btn-cancel {
  padding: 8px 18px;
  background: transparent;
  border: 1.5px solid var(--border);
  border-radius: var(--radius-sm);
  font-size: 14px;
  font-weight: 500;
  color: var(--text);
  cursor: pointer;
  font-family: inherit;
  transition: border-color 0.15s, color 0.15s;
}

.btn-cancel:hover { border-color: var(--text-h); color: var(--text-h); }

.btn-confirm {
  padding: 8px 18px;
  background: var(--danger);
  color: #fff;
  border: none;
  border-radius: var(--radius-sm);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  font-family: inherit;
  transition: opacity 0.15s;
}

.btn-confirm:hover { opacity: 0.9; }
</style>
