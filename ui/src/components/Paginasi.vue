<script setup>
// Pagination bergaya kaca: ‹ (1) 2 3 … 8 › dengan "Ke halaman…" untuk melompat lewat nomor yang diketik.
import { ref, computed, nextTick } from 'vue'
import Icon from './Icon.vue'
import { t } from '../i18n'
const props = defineProps({ page: { type: Number, required: true }, pages: { type: Number, required: true }, busy: Boolean })
const emit = defineEmits(['go'])

// Paling banyak 6 slot agar muat di layar HP
const daftar = computed(() => {
  const p = props.page, n = props.pages
  if (n <= 5) return Array.from({ length: n }, (_, i) => i + 1)
  if (p <= 3) return [1, 2, 3, 4, '…', n]
  if (p >= n - 2) return [1, '…', n - 3, n - 2, n - 1, n]
  return [1, '…', p, '…', n]
})

const buka = ref(false)
const ketik = ref('')
const kolom = ref(null)
async function bukaLompat() {
  buka.value = true
  ketik.value = ''
  await nextTick()
  kolom.value?.focus()
}
function pergi() {
  const n = parseInt(ketik.value, 10)
  buka.value = false
  if (Number.isFinite(n)) emit('go', Math.min(Math.max(n, 1), props.pages)) // di luar jangkauan ditarik ke batas terdekat
}
</script>

<template>
  <nav :aria-label="t('teman.pageLabel')" :aria-busy="busy" class="flex flex-col items-center gap-2">
    <div class="pagin flex items-center justify-between w-full rounded-full p-1.5">
      <button type="button" class="pg-panah" :disabled="page <= 1 || busy" :aria-label="t('teman.pagePrev')" @click="emit('go', page - 1)"><Icon name="chevronLeft" class="w-[18px] h-[18px]" /></button>
      <template v-for="(p, i) in daftar" :key="i">
        <button v-if="p === '…'" type="button" class="pg-nomor pg-titik" :aria-label="t('teman.pageJump')" @click="bukaLompat">…</button>
        <button v-else type="button" class="pg-nomor" :class="{ 'pg-aktif': p === page }" :disabled="busy" :aria-current="p === page ? 'page' : undefined" :aria-label="t('teman.pageLabel') + ' ' + p" @click="p !== page && emit('go', p)">{{ p }}</button>
      </template>
      <button type="button" class="pg-panah" :disabled="page >= pages || busy" :aria-label="t('teman.pageNext')" @click="emit('go', page + 1)"><Icon name="chevronRight" class="w-[18px] h-[18px]" /></button>
    </div>

    <template v-if="pages > 5">
      <Transition name="lompat" mode="out-in">
        <button v-if="!buka" key="tombol" type="button" class="pg-lompat" @click="bukaLompat">{{ t('teman.pageJump') }}</button>
        <form v-else key="form" class="flex items-center gap-2" @submit.prevent="pergi" @keydown.esc="buka = false">
          <input ref="kolom" v-model="ketik" type="text" inputmode="numeric" pattern="[0-9]*" autocomplete="off" :placeholder="'1–' + pages" :aria-label="t('teman.pageInput')" class="pg-input" />
          <button type="submit" class="pg-pergi">{{ t('teman.pageGo') }}</button>
          <button type="button" class="pg-batal" @click="buka = false">{{ t('teman.pageCancel') }}</button>
        </form>
      </Transition>
    </template>
  </nav>
</template>

<style scoped>
.pagin { background: rgba(255, 255, 255, 0.7); -webkit-backdrop-filter: blur(16px) saturate(180%); backdrop-filter: blur(16px) saturate(180%); border: 1px solid #fff; box-shadow: 0 4px 16px rgba(8, 15, 44, 0.1), inset 0 -1px 0 rgba(8, 15, 44, 0.04); }
.pg-panah { width: 40px; height: 40px; border-radius: 9999px; display: flex; align-items: center; justify-content: center; color: var(--lime-text); transition: background-color 0.15s, transform 0.15s, opacity 0.15s; }
.pg-nomor { min-width: 38px; height: 38px; padding: 0 4px; border-radius: 9999px; display: flex; align-items: center; justify-content: center; font-size: 14px; font-weight: 600; color: #4b5563; transition: background-color 0.25s, color 0.25s, transform 0.15s, box-shadow 0.25s; }
.pg-nomor:not(:disabled):not(.pg-aktif):active, .pg-panah:not(:disabled):active { transform: scale(0.92); background: #e1edf8; }
.pg-aktif { color: #fff; font-weight: 800; background: linear-gradient(135deg, var(--lime), var(--lime-dark)); box-shadow: 0 3px 10px color-mix(in srgb, var(--lime) 35%, transparent); }
.pg-titik { color: #9ca3af; letter-spacing: 1px; }
.pg-panah:disabled { opacity: 0.3; }
.pg-lompat { font-size: 12px; font-weight: 700; color: var(--lime-text); padding: 6px 14px; border-radius: 9999px; background: #f0f6fc; border: 1px solid #bfd7ee; }
/* 16px: di iPhone, huruf lebih kecil membuat layar memperbesar sendiri saat kolom disentuh */
.pg-input { width: 96px; height: 40px; text-align: center; font-size: 16px; font-weight: 800; color: var(--lime-text); background: #fff; border: 1px solid #bfd7ee; border-radius: 9999px; outline: none; }
.pg-input::placeholder { font-weight: 500; color: #9ca3af; }
.pg-input:focus { border-color: var(--lime); box-shadow: 0 0 0 3px color-mix(in srgb, var(--lime) 20%, transparent); }
.pg-pergi { height: 40px; padding: 0 18px; border-radius: 9999px; font-size: 13px; font-weight: 800; color: #fff; background: var(--lime); }
.pg-batal { height: 40px; padding: 0 10px; font-size: 12px; font-weight: 600; color: #6b7280; }
.lompat-enter-active, .lompat-leave-active { transition: opacity 0.16s ease, transform 0.16s ease; }
.lompat-enter-from, .lompat-leave-to { opacity: 0; transform: translateY(-4px); }
@media (prefers-reduced-motion: reduce) { .lompat-enter-active, .lompat-leave-active, .pg-nomor { transition: none; } }
</style>
