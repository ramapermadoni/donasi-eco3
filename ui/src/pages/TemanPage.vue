<script setup>
import { initial } from '../utils/text'
import { computed } from 'vue'
import { t, isEn } from '../i18n'
import AppFooter from '../components/AppFooter.vue'
import HeroKartu from '../components/HeroKartu.vue'
import Icon from '../components/Icon.vue'
import { reactive, onMounted } from 'vue'
import contoh from '../data/teman.json'
import { logo } from '../utils/payment'
// Mode nyata: donasi Paid dari server (nama disamarkan). Data contoh berisi donatur situs lain, jadi hanya untuk mode demo.
const REAL = import.meta.env.VITE_REAL_API !== '0'
const data = reactive(REAL ? { total: '0', rows: [] } : contoh)
onMounted(async () => {
  if (!REAL) return
  try {
    const r = await fetch('/api/teman?limit=10')
    if (!r.ok) return
    const j = await r.json()
    data.total = String(j.total ?? 0).replace(/\B(?=(\d{3})+(?!\d))/g, '.')
    data.rows = (j.rows || []).map((x) => ({ ...x, logo: x.method ? logo({ code: x.method }) : null }))
  } catch { /* biarkan kosong */ }
})
// Replace with Frappe: paginated list of public donations (masked name, method, amount, time, campaign)

const PER = 10
const page = 1
const totalNum = computed(() => Number(String(data.total).replace(/\D/g, '')) || data.rows.length)
const pages = computed(() => Math.max(1, Math.ceil(totalNum.value / PER)))
// /en menampilkan format angka & waktu gaya Inggris (Rp2,000 · 3m ago)
const money = (v) => (isEn.value ? String(v).replace(/\./g, ',') : v)
const ago = (w) => (isEn.value ? String(w).replace(/^(\d+) mnt lalu$/, '$1m ago').replace(/^(\d+) jam lalu$/, '$1h ago').replace(/^(\d+) hari lalu$/, '$1d ago') : w)
const pageList = computed(() => {
  const e = page, a = pages.value, n = []
  if (a <= 5) for (let i = 1; i <= a; i++) n.push(i)
  else if (e <= 3) n.push(1, 2, 3, 4, '...', a)
  else if (e >= a - 2) n.push(1, '...', a - 3, a - 2, a - 1, a)
  else n.push(1, '...', e - 1, e, e + 1, '...', a)
  return n
})
const isAnon = (r) => !r.name || ['Donatur', 'Teman Sedekah'].includes(r.name)
// Tumpukan inisial donatur terbaru di kartu atas
const wajah = computed(() => data.rows.slice(0, 4))
const who = (r) => (isAnon(r) ? t('teman.anonymousDonor') : r.name)
</script>

<template>
  <div class="pb-28">
    <div class="max-w-[480px] mx-auto">
      <HeroKartu ikon="users" :label="t('teman.title')" :angka="money(data.total)" :keterangan="t('teman.donorsLabel')">
        <div v-if="wajah.length" class="flex -space-x-2 shrink-0" aria-hidden="true">
          <span v-for="(r, n) in wajah" :key="n" class="w-8 h-8 rounded-full border-2 border-white/80 bg-white/90 text-[color:var(--lime-text)] text-[11px] font-bold flex items-center justify-center">{{ isAnon(r) ? '♥' : initial(r.name) }}</span>
        </div>
      </HeroKartu>

      <div class="px-4">
          <div class="mt-4 rounded-3xl bg-white overflow-hidden shadow-sm border border-gray-100">
            <div v-if="data.rows.length === 0" class="py-12 text-center">
              <Icon name="heart" class="w-10 h-10 text-gray-200 mx-auto mb-3" />
              <p style="font-size:13px;color:#9ca3af">{{ t('teman.empty') }}</p>
            </div>
            <!-- Dua baris per donasi: judul kampanye panjang dipotong rapi tanpa mendesak nominal -->
            <ul class="divide-y divide-gray-100">
              <li v-for="(r, n) in data.rows" :key="n" class="flex items-center gap-3 px-4 py-3.5">
                <div class="w-10 h-10 rounded-full flex items-center justify-center shrink-0 text-[13px] font-bold" :class="isAnon(r) ? 'bg-gray-100 text-gray-400' : 'text-white'" :style="isAnon(r) ? null : { background: 'linear-gradient(135deg, var(--lime), var(--lime-dark))' }">
                  <Icon v-if="isAnon(r)" name="heart" class="w-4 h-4" /><template v-else>{{ initial(r.name) }}</template>
                </div>
                <div class="min-w-0 flex-1">
                  <p class="truncate text-[13px] font-bold text-gray-900">{{ who(r) }}</p>
                  <p v-if="r.campaign" class="truncate text-[11px] text-gray-500 mt-0.5">{{ r.campaign }}</p>
                </div>
                <div class="shrink-0 text-right">
                  <p class="text-[13px] font-extrabold text-[color:var(--lime-text)]">{{ money(r.amount) }}</p>
                  <div class="mt-0.5 flex items-center justify-end gap-1.5">
                    <img v-if="r.logo" :src="r.logo" :alt="r.method" class="h-3 max-w-[34px] object-contain" />
                    <span class="text-[10.5px] text-gray-400 whitespace-nowrap">{{ ago(r.when) }}</span>
                  </div>
                </div>
              </li>
            </ul>
          </div>

          <div class="mt-3 text-center">
            <p style="font-size:11px;color:#9ca3af">{{ t('teman.showing', { start: 1, end: data.rows.length, total: money(data.total) }) }}</p>
          </div>

          <div v-if="pages > 1" class="mt-3 flex items-center justify-center gap-1.5">
            <span aria-disabled="true" class="w-8 h-8 flex items-center justify-center rounded-lg border border-gray-200 bg-white text-gray-500 opacity-30"><Icon name="chevronLeft" class="w-4 h-4" /></span>
            <template v-for="(p, i) in pageList" :key="i">
              <span v-if="p === '...'" class="w-8 h-8 flex items-center justify-center text-gray-400" style="font-size:13px">···</span>
              <a v-else class="w-8 h-8 flex items-center justify-center rounded-lg border transition-all" :style="p === page ? 'font-size:13px;font-weight:700;background:linear-gradient(135deg, var(--lime), var(--lime-dark));color:#fff;border-color:var(--lime);box-shadow:0 2px 8px color-mix(in srgb, var(--lime) 30%, transparent)' : 'font-size:13px;font-weight:500;background:white;color:#374151;border-color:#e5e7eb;box-shadow:none'" href="#" @click.prevent>{{ p }}</a>
            </template>
            <a class="w-8 h-8 flex items-center justify-center rounded-lg border border-gray-200 bg-white text-gray-500 hover:bg-gray-50 transition-all" href="#" @click.prevent><Icon name="chevronRight" class="w-4 h-4" /></a>
          </div>
      </div>

      <AppFooter />
    </div>
  </div>
</template>
