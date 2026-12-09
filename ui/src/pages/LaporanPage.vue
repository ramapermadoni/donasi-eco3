<script setup>
import { ref, onMounted } from 'vue'
import Icon from '../components/Icon.vue'
import HeroKartu from '../components/HeroKartu.vue'
import AppFooter from '../components/AppFooter.vue'
import { t } from '../i18n'

// Data dari DocType Laporan Donasi: [{ id, judul, url_laporan, url_donatur }]
const reports = ref([])
const loading = ref(true)
const openUrl = (u) => window.open(u, '_blank')
onMounted(() => {
  fetch('/api/laporan').then((r) => r.json()).then((d) => { reports.value = Array.isArray(d) ? d : [] })
    .catch(() => {}).finally(() => { loading.value = false })
})
</script>

<template>
  <div class="pb-28">
    <div class="max-w-[480px] mx-auto">
      <HeroKartu ikon="history" :label="t('laporan.monthlyReports')" :angka="loading ? '–' : reports.length" :keterangan="t('laporan.available')">
        <div class="w-12 h-12 shrink-0 rounded-2xl bg-white/15 border border-white/25 flex items-center justify-center" aria-hidden="true"><Icon name="file" class="w-6 h-6" /></div>
      </HeroKartu>

      <div class="px-4">
        <div v-if="loading" class="flex justify-center py-10"><Icon name="loader" class="w-6 h-6 animate-spin text-gray-300" /></div>
        <div v-else class="mt-4 rounded-3xl bg-white overflow-hidden shadow-sm border border-gray-100">
          <div v-if="reports.length === 0" class="py-12 text-center">
            <Icon name="file" class="w-10 h-10 text-gray-200 mx-auto mb-3" />
            <p class="text-[13px] text-gray-400">{{ t('laporan.empty') }}</p>
          </div>
          <ul class="divide-y divide-gray-100">
            <li v-for="r in reports" :key="r.id" class="flex gap-3 px-4 py-3.5">
              <div class="w-10 h-10 rounded-2xl shrink-0 flex items-center justify-center text-white" style="background: linear-gradient(135deg, var(--lime), var(--lime-dark))"><Icon name="file" class="w-[18px] h-[18px]" /></div>
              <div class="min-w-0 flex-1">
                <p class="text-[13px] font-bold text-gray-900 leading-snug">{{ r.judul }}</p>
                <div class="mt-2 flex flex-wrap gap-2">
                  <button v-if="r.url_laporan" type="button" class="flex items-center gap-1.5 rounded-full px-3 py-1.5 text-[11.5px] font-bold text-white active:scale-95 transition-transform" style="background: var(--lime)" @click="openUrl(r.url_laporan)"><Icon name="download" class="w-3.5 h-3.5" />{{ t('laporan.report') }}</button>
                  <button v-if="r.url_donatur" type="button" class="flex items-center gap-1.5 rounded-full px-3 py-1.5 text-[11.5px] font-bold text-[color:var(--lime-text)] bg-[#f0f6fc] border border-[#bfd7ee] active:scale-95 transition-transform" @click="openUrl(r.url_donatur)"><Icon name="users" class="w-3.5 h-3.5" />{{ t('laporan.donorList') }}</button>
                </div>
              </div>
            </li>
          </ul>
        </div>
        <p class="mt-3 px-2 text-center text-[11px] leading-relaxed text-gray-500">{{ t('laporan.note') }}</p>
      </div>

      <AppFooter />
    </div>
  </div>
</template>
