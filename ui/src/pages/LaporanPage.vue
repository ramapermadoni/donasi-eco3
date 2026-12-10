<script setup>
import { ref, computed, onMounted } from 'vue'
import Icon from '../components/Icon.vue'
import HeroKartu from '../components/HeroKartu.vue'
import AppFooter from '../components/AppFooter.vue'
import Paginasi from '../components/Paginasi.vue'
import DonaturBulanSheet from '../components/DonaturBulanSheet.vue'
import { useHalaman, useAnimasiTinggi } from '../composables/useHalaman'
import { t } from '../i18n'

// Data dari DocType Laporan Donasi, per halaman: { items: [{ id, judul, url_laporan, url_donatur }], total }
const PER = 8
const reports = ref([])
const total = ref(0)
const loading = ref(true)
const kartu = ref(null)
const isi = ref(null)
const pages = computed(() => Math.max(1, Math.ceil(total.value / PER)))
const { halaman, go } = useHalaman({ tab: 'laporan', pages, kartu, onChange: () => muat() })
useAnimasiTinggi(kartu, isi, () => reports.value)
const openUrl = (u) => window.open(u, '_blank')
// List Donatur: URL sendiri dibuka bila diisi; bila tidak, bottom sheet donatur bulan laporan (kolom Periode)
const sheet = ref({ open: false, bulan: '', judul: '' })
const bukaDonatur = (r) => (r.url_donatur ? openUrl(r.url_donatur) : (sheet.value = { open: true, bulan: r.bulan, judul: r.judul }))

async function muat() {
  loading.value = true
  try {
    const r = await fetch('/api/laporan?limit=' + PER + '&offset=' + (halaman.value - 1) * PER)
    const j = await r.json()
    reports.value = Array.isArray(j.items) ? j.items : []
    total.value = Number(j.total ?? 0)
    if (!reports.value.length && total.value > 0 && halaman.value > pages.value) return go(pages.value) // halaman melampaui data
  } catch { /* biarkan yang lama */ } finally { loading.value = false }
}
onMounted(muat)
</script>

<template>
  <div class="pb-28">
    <div class="max-w-[480px] mx-auto">
      <HeroKartu ikon="history" :label="t('laporan.monthlyReports')" :angka="loading && !reports.length ? '–' : total" :keterangan="t('laporan.available')">
        <div class="w-12 h-12 shrink-0 rounded-2xl bg-white/15 border border-white/25 flex items-center justify-center" aria-hidden="true"><Icon name="file" class="w-6 h-6" /></div>
      </HeroKartu>

      <div class="px-4">
        <div ref="kartu" class="mt-4 rounded-3xl bg-white overflow-hidden shadow-sm border border-gray-100" style="scroll-margin-top: 7.5rem">
          <div ref="isi" class="transition-opacity duration-200" :class="{ 'opacity-40': loading && reports.length }" :aria-busy="loading">
            <div v-if="loading && !reports.length" class="flex justify-center py-12"><Icon name="loader" class="w-6 h-6 animate-spin text-gray-300" /></div>
            <div v-else-if="!reports.length" class="py-12 text-center">
              <Icon name="file" class="w-10 h-10 text-gray-200 mx-auto mb-3" />
              <p class="text-[13px] text-gray-400">{{ t('laporan.empty') }}</p>
            </div>
            <ul v-else :key="halaman" class="daftar-masuk divide-y divide-gray-100">
              <li v-for="r in reports" :key="r.id" class="flex gap-3 px-4 py-3.5">
                <div class="w-10 h-10 rounded-2xl shrink-0 flex items-center justify-center text-white" style="background: linear-gradient(135deg, var(--lime), var(--lime-dark))"><Icon name="file" class="w-[18px] h-[18px]" /></div>
                <div class="min-w-0 flex-1">
                  <p class="text-[13px] font-bold text-gray-900 leading-snug">{{ r.judul }}</p>
                  <div class="mt-2 flex flex-wrap gap-2">
                    <button v-if="r.url_laporan" type="button" class="flex items-center gap-1.5 rounded-full px-3 py-1.5 text-[11.5px] font-bold text-white active:scale-95 transition-transform" style="background: var(--lime)" @click="openUrl(r.url_laporan)"><Icon name="download" class="w-3.5 h-3.5" />{{ t('laporan.report') }}</button>
                    <button v-if="r.url_donatur || r.bulan" type="button" class="flex items-center gap-1.5 rounded-full px-3 py-1.5 text-[11.5px] font-bold text-[color:var(--lime-text)] bg-[#f0f6fc] border border-[#bfd7ee] active:scale-95 transition-transform" @click="bukaDonatur(r)"><Icon name="users" class="w-3.5 h-3.5" />{{ t('laporan.donorList') }}</button>
                  </div>
                </div>
              </li>
            </ul>
          </div>
        </div>
        <p v-if="reports.length" class="mt-3 text-center text-[11px] text-gray-400">{{ t('laporan.showingRange', { start: (halaman - 1) * PER + 1, end: (halaman - 1) * PER + reports.length, total }) }}</p>
        <div v-if="pages > 1" class="mt-3"><Paginasi :page="halaman" :pages="pages" :busy="loading" @go="go" /></div>
        <p class="mt-4 px-2 text-center text-[11px] leading-relaxed text-gray-500">{{ t('laporan.note') }}</p>
      </div>

      <DonaturBulanSheet :open="sheet.open" :bulan="sheet.bulan" :judul="sheet.judul" @close="sheet.open = false" />
      <AppFooter />
    </div>
  </div>
</template>

<style scoped>
/* Isi halaman baru muncul memudar sambil naik sedikit */
.daftar-masuk { animation: daftarMasuk 0.34s cubic-bezier(0.32, 0.72, 0, 1) both; }
@keyframes daftarMasuk { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
@media (prefers-reduced-motion: reduce) { .daftar-masuk { animation: none; } }
</style>
