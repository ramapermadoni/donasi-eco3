<script setup>
// Daftar penyaluran per halaman. Data dan filter/urut ada di composables/useFeedList.js (mode halaman);
// nomor halaman di alamat (?hal=) lewat composables/useHalaman.js. Gayanya disamakan dengan tab Donatur dan Laporan.
import { ref, computed } from 'vue'
import FeedCategoryChips from '../components/FeedCategoryChips.vue'
import FeedSheets from '../components/FeedSheets.vue'
import Paginasi from '../components/Paginasi.vue'
import Icon from '../components/Icon.vue'
import HeroKartu from '../components/HeroKartu.vue'
import AppFooter from '../components/AppFooter.vue'
import { useFeedList } from '../composables/useFeedList'
import { useHalaman, useAnimasiTinggi } from '../composables/useHalaman'
import { t, lp } from '../i18n'

const PER = 6
const kartu = ref(null)
const isi = ref(null)
// `feed` dan `hal` saling butuh; keduanya hanya dipakai di dalam fungsi, jadi urutan deklarasi aman
const hal = useHalaman({ tab: 'penyaluran', pages: computed(() => feed.pages.value), kartu, onChange: () => feed.reload() })
const feed = useFeedList({ per: PER, halaman: hal.halaman, resetHalaman: () => hal.setLokal(1), koreksi: (n) => hal.go(n) })
const { items, total, pages, loading, category, location, program, sortKey, meta, filterOpen, sortOpen, activeFilterCount, reset } = feed
const halaman = hal.halaman
useAnimasiTinggi(kartu, isi, () => items.value)
</script>

<template>
  <div class="pb-28">
    <div class="max-w-[480px] mx-auto">
      <HeroKartu ikon="mapPin" :label="t('penyaluran.title')" :angka="loading ? '–' : total" :keterangan="t('penyaluran.distributionNews')">
        <router-link :to="lp('/berita')" class="shrink-0 flex items-center gap-1.5 rounded-full bg-white/15 border border-white/30 px-3.5 py-2 text-[12px] font-bold whitespace-nowrap active:scale-95 transition-transform">
          {{ t('penyaluran.newsInspiration') }}<Icon name="arrowRight" class="w-3.5 h-3.5" />
        </router-link>
      </HeroKartu>

      <div class="px-4 mt-4 mb-3 flex items-center justify-between gap-3">
        <div class="min-w-0">
          <p class="text-[15px] font-extrabold text-gray-900">{{ t('penyaluran.donorGreeting') }}</p>
          <p class="text-[12px] text-gray-500">{{ t('penyaluran.donorGreetingSub') }}</p>
        </div>
        <div class="flex items-center gap-2 shrink-0">
          <button aria-label="Filter" class="w-8 h-8 flex items-center justify-center rounded-full relative bg-white border border-gray-100 shadow-sm" @click="filterOpen = true">
            <svg class="w-3.5 h-3.5 text-gray-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="21" x2="14" y1="4" y2="4" /><line x1="10" x2="3" y1="4" y2="4" /><line x1="21" x2="12" y1="12" y2="12" /><line x1="8" x2="3" y1="12" y2="12" /><line x1="21" x2="16" y1="20" y2="20" /><line x1="12" x2="3" y1="20" y2="20" /><line x1="14" x2="14" y1="2" y2="6" /><line x1="8" x2="8" y1="10" y2="14" /><line x1="16" x2="16" y1="18" y2="22" /></svg>
            <span v-if="activeFilterCount > 0" class="absolute -top-1 -right-1 w-3.5 h-3.5 rounded-full flex items-center justify-center" style="background: var(--lime); font-size: 9px; font-weight: 700; color: #fff">{{ activeFilterCount }}</span>
          </button>
          <button :aria-label="t('penyaluran.sort')" class="w-8 h-8 flex items-center justify-center rounded-full bg-white border border-gray-100 shadow-sm" @click="sortOpen = true">
            <svg class="w-3.5 h-3.5 text-gray-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="3" x2="21" y1="6" y2="6" /><line x1="3" x2="21" y1="12" y2="12" /><line x1="3" x2="21" y1="18" y2="18" /></svg>
          </button>
        </div>
      </div>

      <FeedCategoryChips v-model="category" :meta="meta" :all-label="t('penyaluran.all')" />

      <div class="px-4">
        <div ref="kartu" class="mt-3 rounded-3xl bg-white overflow-hidden shadow-sm border border-gray-100" style="scroll-margin-top: 7.5rem">
          <div ref="isi" class="transition-opacity duration-200" :class="{ 'opacity-40': loading && items.length }" :aria-busy="loading">
          <div v-if="loading && !items.length" class="py-12 flex flex-col items-center gap-3">
            <Icon name="loader" class="w-6 h-6 animate-spin text-gray-300" />
            <p class="text-[13px] text-gray-400">{{ t('penyaluran.loadingData') }}</p>
          </div>
          <div v-else-if="!items.length" class="py-12 px-4 text-center">
            <Icon name="mapPin" class="w-10 h-10 text-gray-200 mx-auto mb-3" />
            <p class="text-[13px] text-gray-400">{{ t('penyaluran.emptyCategory') }}</p>
          </div>
          <ul v-else :key="halaman" class="daftar-masuk divide-y divide-gray-100">
            <li v-for="e in items" :key="e.id">
              <router-link :to="lp('/penyaluran/' + e.slug)" class="flex items-center gap-3 px-4 py-3.5 active:bg-gray-50 transition-colors">
                <div class="w-20 h-20 shrink-0 rounded-2xl overflow-hidden bg-[#f0f6fc] flex items-center justify-center">
                  <img v-if="e.image_url" :src="e.image_url" alt="" class="w-full h-full object-cover" loading="lazy" />
                  <Icon v-else name="mapPin" class="w-6 h-6 text-[color:var(--lime-text)]" />
                </div>
                <div class="min-w-0 flex-1">
                  <p class="text-[13px] font-bold text-gray-900 leading-snug line-clamp-2">{{ e.title }}</p>
                  <p v-if="e.subtitle" class="mt-0.5 text-[11.5px] text-gray-500 truncate">{{ e.subtitle }}</p>
                  <p class="mt-1 text-[10.5px] text-gray-400">{{ e.date_label }}</p>
                </div>
                <Icon name="chevronRight" class="w-4 h-4 text-gray-300 shrink-0" />
              </router-link>
            </li>
          </ul>
          </div>
        </div>
      </div>

      <div class="px-4">
        <p v-if="items.length" class="mt-3 text-center text-[11px] text-gray-400">{{ t('penyaluran.showingRange', { start: (halaman - 1) * PER + 1, end: (halaman - 1) * PER + items.length, total }) }}</p>
        <div v-if="pages > 1" class="mt-3"><Paginasi :page="halaman" :pages="pages" :busy="loading" @go="hal.go" /></div>
      </div>

      <FeedSheets v-model:filter-open="filterOpen" v-model:sort-open="sortOpen" v-model:location="location" v-model:program="program" v-model:sort-key="sortKey" :meta="meta" @reset="reset" />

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
