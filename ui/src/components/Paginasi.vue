<script setup>
// Pagination bergaya kaca: « ‹ Halaman [ 3 ] dari 8 › ». Nomor bisa diketik langsung (Enter atau pindah fokus).
import { ref, watch } from 'vue'
import Icon from './Icon.vue'
import { t } from '../i18n'
const props = defineProps({ page: { type: Number, required: true }, pages: { type: Number, required: true }, busy: Boolean })
const emit = defineEmits(['go'])
const ketik = ref(String(props.page))
watch(() => props.page, (p) => { ketik.value = String(p) })
function kirim() {
  const n = parseInt(ketik.value, 10)
  const tujuan = Number.isFinite(n) ? Math.min(Math.max(n, 1), props.pages) : props.page
  ketik.value = String(tujuan) // angka di luar jangkauan dikembalikan ke batas terdekat
  if (tujuan !== props.page) emit('go', tujuan)
}
</script>

<template>
  <nav :aria-label="t('teman.pageLabel')" class="pagin flex items-center justify-between rounded-full p-1.5" :aria-busy="busy">
    <button type="button" class="pg-tombol" :disabled="page <= 1 || busy" :aria-label="t('teman.pageFirst')" @click="emit('go', 1)"><Icon name="chevronsLeft" class="w-[18px] h-[18px]" /></button>
    <button type="button" class="pg-tombol" :disabled="page <= 1 || busy" :aria-label="t('teman.pagePrev')" @click="emit('go', page - 1)"><Icon name="chevronLeft" class="w-[18px] h-[18px]" /></button>
    <label class="flex items-center gap-1.5 text-[12px] font-semibold text-gray-600 whitespace-nowrap">
      {{ t('teman.pageLabel') }}
      <input v-model="ketik" type="text" inputmode="numeric" pattern="[0-9]*" autocomplete="off" :aria-label="t('teman.pageInput')" :disabled="busy"
        class="pg-input" @keydown.enter.prevent="kirim" @blur="kirim" @focus="$event.target.select()" />
      {{ t('teman.pageOf', { n: pages }) }}
    </label>
    <button type="button" class="pg-tombol" :disabled="page >= pages || busy" :aria-label="t('teman.pageNext')" @click="emit('go', page + 1)"><Icon name="chevronRight" class="w-[18px] h-[18px]" /></button>
    <button type="button" class="pg-tombol" :disabled="page >= pages || busy" :aria-label="t('teman.pageLast')" @click="emit('go', pages)"><Icon name="chevronsRight" class="w-[18px] h-[18px]" /></button>
  </nav>
</template>

<style scoped>
.pagin { background: rgba(255, 255, 255, 0.7); -webkit-backdrop-filter: blur(16px) saturate(180%); backdrop-filter: blur(16px) saturate(180%); border: 1px solid #fff; box-shadow: 0 4px 16px rgba(8, 15, 44, 0.1), inset 0 -1px 0 rgba(8, 15, 44, 0.04); }
.pg-tombol { width: 40px; height: 40px; border-radius: 9999px; display: flex; align-items: center; justify-content: center; color: var(--lime-text); transition: background-color 0.15s, transform 0.15s, opacity 0.15s; }
.pg-tombol:not(:disabled):active { transform: scale(0.92); background: #e1edf8; }
.pg-tombol:disabled { opacity: 0.3; }
/* 16px: di iPhone, huruf lebih kecil membuat layar memperbesar sendiri saat kolom disentuh */
.pg-input { width: 52px; height: 38px; text-align: center; font-size: 16px; font-weight: 800; color: var(--lime-text); background: #f0f6fc; border: 1px solid #bfd7ee; border-radius: 9999px; outline: none; }
.pg-input:focus { border-color: var(--lime); box-shadow: 0 0 0 3px color-mix(in srgb, var(--lime) 20%, transparent); }
</style>
