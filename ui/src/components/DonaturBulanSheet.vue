<script setup>
// Bottom sheet "List Donatur" per bulan laporan: donasi Paid pada bulan itu (nama disamarkan), dimuat bertahap dari /api/teman?bulan=YYYY-MM.
import { ref, watch, computed } from 'vue'
import Icon from './Icon.vue'
import { initial } from '../utils/text'
import { t, isEn } from '../i18n'

const props = defineProps({ open: Boolean, bulan: String, judul: String })
const emit = defineEmits(['close'])
const PER = 15
const rows = ref([])
const total = ref(0)
const loading = ref(false)
const gagal = ref(false)
let seq = 0

const namaBulan = computed(() => {
  if (!props.bulan) return ''
  const [y, m] = props.bulan.split('-').map(Number)
  return new Date(y, m - 1, 1).toLocaleDateString(isEn.value ? 'en-US' : 'id-ID', { month: 'long', year: 'numeric' })
})
const money = (v) => (isEn.value ? String(v).replace(/\./g, ',') : v)
const ago = (w) => (isEn.value ? String(w).replace(/^(\d+) mnt lalu$/, '$1m ago').replace(/^(\d+) jam lalu$/, '$1h ago').replace(/^(\d+) hari lalu$/, '$1d ago') : w)
const isAnon = (r) => !r.name || ['Donatur', 'Teman Sedekah'].includes(r.name)

async function muat(awal) {
  const id = ++seq
  loading.value = true
  gagal.value = false
  try {
    const r = await fetch('/api/teman?bulan=' + encodeURIComponent(props.bulan) + '&limit=' + PER + '&offset=' + (awal ? 0 : rows.value.length))
    if (!r.ok) throw new Error('http')
    const j = await r.json()
    if (id !== seq) return
    total.value = Number(j.total ?? 0)
    rows.value = awal ? (j.rows || []) : rows.value.concat(j.rows || [])
  } catch {
    if (id === seq) gagal.value = true
  } finally {
    if (id === seq) loading.value = false
  }
}
watch(() => [props.open, props.bulan], ([o]) => { if (o && props.bulan) { rows.value = []; total.value = 0; muat(true) } }, { immediate: true })
</script>

<template>
  <!-- Ke body: wadah halaman menjebak lapisan sehingga sheet tertutup navbar bawah -->
  <Teleport to="body">
    <Transition name="dbs" :duration="320">
      <div v-if="open" class="fixed inset-0 z-[60] flex items-end justify-center" role="dialog" aria-modal="true">
        <div class="dbs-fond absolute inset-0 bg-black/40" @click="emit('close')"></div>
        <div class="dbs-panel relative w-full max-w-[448px] bg-white rounded-t-3xl shadow-2xl max-h-[85vh] flex flex-col">
          <div class="pt-3 flex justify-center"><div class="w-10 h-1 rounded-full bg-gray-300"></div></div>
          <div class="px-5 py-3 flex items-center justify-between gap-3">
            <div class="min-w-0">
              <h3 style="font-size: 15px; font-weight: 700; color: #1a1a1a">{{ t('laporan.donorMonthTitle', { bulan: namaBulan }) }}</h3>
              <p v-if="!loading || rows.length" class="text-[11.5px] text-gray-500">{{ t('laporan.donorMonthCount', { n: total }) }}</p>
            </div>
            <button class="w-8 h-8 shrink-0 rounded-full flex items-center justify-center hover:bg-gray-100" :aria-label="t('penyaluran.close')" @click="emit('close')">
              <svg class="w-4 h-4 text-gray-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12" /></svg>
            </button>
          </div>

          <div class="overflow-y-auto pb-4 min-h-[160px]">
            <div v-if="loading && !rows.length" class="flex justify-center py-12"><Icon name="loader" class="w-6 h-6 animate-spin text-gray-300" /></div>
            <div v-else-if="gagal && !rows.length" class="py-10 text-center px-5">
              <p class="text-[13px] text-gray-500">{{ t('laporan.donorMonthError') }}</p>
              <button class="mt-3 rounded-full px-4 py-1.5 text-[12px] font-bold text-white" style="background: var(--lime)" @click="muat(true)">{{ t('laporan.donorMonthRetry') }}</button>
            </div>
            <div v-else-if="!rows.length" class="py-12 text-center px-5">
              <Icon name="heart" class="w-9 h-9 text-gray-200 mx-auto mb-2" />
              <p class="text-[13px] text-gray-400">{{ t('laporan.donorMonthEmpty') }}</p>
            </div>
            <ul v-else class="divide-y divide-gray-100">
              <li v-for="(r, n) in rows" :key="n" class="flex items-center gap-3 px-5 py-3">
                <div class="w-9 h-9 rounded-full flex items-center justify-center shrink-0 text-[12px] font-bold" :class="isAnon(r) ? 'bg-gray-100 text-gray-400' : 'text-white'" :style="isAnon(r) ? null : { background: 'linear-gradient(135deg, var(--lime), var(--lime-dark))' }">
                  <Icon v-if="isAnon(r)" name="heart" class="w-4 h-4" /><template v-else>{{ initial(r.name) }}</template>
                </div>
                <div class="min-w-0 flex-1">
                  <p class="truncate text-[13px] font-bold text-gray-900">{{ isAnon(r) ? t('teman.anonymousDonor') : r.name }}</p>
                  <p v-if="r.campaign" class="truncate text-[11px] text-gray-500 mt-0.5">{{ r.campaign }}</p>
                </div>
                <div class="shrink-0 text-right">
                  <p class="text-[13px] font-extrabold text-[color:var(--lime-text)]">{{ money(r.amount) }}</p>
                  <p class="text-[10.5px] text-gray-400 whitespace-nowrap mt-0.5">{{ ago(r.when) }}</p>
                </div>
              </li>
            </ul>
            <div v-if="rows.length && rows.length < total" class="px-5 pt-3">
              <button class="w-full rounded-full border border-[#bfd7ee] bg-[#f0f6fc] py-2 text-[12.5px] font-bold text-[color:var(--lime-text)] active:scale-[0.98] transition-transform disabled:opacity-60" :disabled="loading" @click="muat(false)">
                {{ loading ? '…' : t('laporan.donorMonthMore', { n: total - rows.length }) }}
              </button>
              <p v-if="gagal" class="mt-2 text-center text-[11px] text-red-500">{{ t('laporan.donorMonthError') }}</p>
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style>
.dbs-enter-active .dbs-fond, .dbs-leave-active .dbs-fond { transition: opacity 0.28s ease; }
.dbs-enter-active .dbs-panel { transition: transform 0.32s cubic-bezier(0.32, 0.72, 0, 1); }
.dbs-leave-active .dbs-panel { transition: transform 0.24s cubic-bezier(0.4, 0, 1, 1); }
.dbs-enter-from .dbs-fond, .dbs-leave-to .dbs-fond { opacity: 0; }
.dbs-enter-from .dbs-panel, .dbs-leave-to .dbs-panel { transform: translateY(100%); }
@media (prefers-reduced-motion: reduce) {
  .dbs-enter-active .dbs-fond, .dbs-leave-active .dbs-fond, .dbs-enter-active .dbs-panel, .dbs-leave-active .dbs-panel { transition: none; }
}
</style>
