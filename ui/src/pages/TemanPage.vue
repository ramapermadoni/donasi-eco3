<script setup>
import { initial } from '../utils/text'
import { computed, reactive, ref, watch, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { t, isEn } from '../i18n'
import AppFooter from '../components/AppFooter.vue'
import HeroKartu from '../components/HeroKartu.vue'
import Icon from '../components/Icon.vue'
import Paginasi from '../components/Paginasi.vue'
import contoh from '../data/teman.json'
import { logo } from '../utils/payment'
// Mode nyata: donasi Paid dari server (nama disamarkan). Data contoh berisi donatur situs lain, jadi hanya untuk mode demo.
const REAL = import.meta.env.VITE_REAL_API !== '0'
const PER = 10
const route = useRoute()
const router = useRouter()
const data = reactive(REAL ? { total: '0', rows: [] } : contoh)
const terbaru = ref(REAL ? [] : contoh.rows) // inisial di kartu atas: selalu donatur terbaru, bukan isi halaman yang dibuka
const loading = ref(false)
const daftar = ref(null) // kartu daftar (tingginya dianimasikan)
const isi = ref(null) // isi kartu (tinggi alaminya)
// Nomor halaman disimpan di alamat (?hal=2): refresh, tombol kembali, dan tautan bagikan tetap benar
const dariAlamat = () => Math.max(1, parseInt(route.query.hal, 10) || 1)
const halaman = ref(dariAlamat())
const totalNum = computed(() => Number(String(data.total).replace(/\D/g, '')) || data.rows.length)
const pages = computed(() => Math.max(1, Math.ceil(totalNum.value / PER)))

// Tinggi kartu berubah mulus dari yang lama ke yang baru, supaya bilah halaman di bawahnya tidak melompat
function animarTinggi(h0) {
  const el = daftar.value, dalam = isi.value
  if (!el || !dalam || !h0 || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  const h1 = dalam.offsetHeight
  if (Math.abs(h1 - h0) < 2) return
  el.style.height = h0 + 'px'
  el.getBoundingClientRect() // paksa hitung ulang agar transisi mulai dari h0
  el.style.transition = 'height 0.46s cubic-bezier(0.4, 0, 0.2, 1)'
  el.style.height = h1 + 'px'
  const beres = () => { el.style.height = ''; el.style.transition = ''; el.removeEventListener('transitionend', usai) }
  // transitionend dari anak (mis. efek redup isi) ikut menggelembung ke sini: hanya hitung milik kartu sendiri
  const usai = (e) => { if (e.target === el && e.propertyName === 'height') beres() }
  el.addEventListener('transitionend', usai)
  setTimeout(beres, 700)
}
async function muat(gulir = false) {
  if (!REAL) return
  loading.value = true
  // gulir ke atas daftar sejak awal, bukan menunggu data (menghindari lompatan saat isi berubah)
  if (gulir) daftar.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  try {
    const r = await fetch('/api/teman?limit=' + PER + '&offset=' + (halaman.value - 1) * PER)
    if (!r.ok) return
    const j = await r.json()
    const h0 = daftar.value?.offsetHeight
    data.total = String(j.total ?? 0).replace(/\B(?=(\d{3})+(?!\d))/g, '.')
    data.rows = (j.rows || []).map((x) => ({ ...x, logo: x.method ? logo({ code: x.method }) : null }))
    if (halaman.value === 1) terbaru.value = data.rows
    if (!data.rows.length && totalNum.value > 0 && halaman.value > pages.value) return go(pages.value) // halaman melampaui data
    await nextTick()
    if (gulir) animarTinggi(h0)
  } catch { /* biarkan yang lama */ } finally { loading.value = false }
}
function go(n) {
  const tujuan = Math.min(Math.max(Math.round(n), 1), pages.value)
  if (tujuan === halaman.value) return
  router.push({ path: route.path, query: { ...route.query, hal: tujuan > 1 ? String(tujuan) : undefined } })
}
// Alamat berubah (tombol halaman, kembali/maju, atau kembali ke tab ini): ikuti, tapi hanya saat tab Donatur yang aktif
watch(() => [route.query.tab, route.query.hal], () => {
  if (route.query.tab !== 'donatur') return
  const n = dariAlamat()
  if (n !== halaman.value) { halaman.value = n; muat(true) }
})
onMounted(() => muat())
// /en menampilkan format angka & waktu gaya Inggris (Rp2,000 · 3m ago)
const money = (v) => (isEn.value ? String(v).replace(/\./g, ',') : v)
const ago = (w) => (isEn.value ? String(w).replace(/^(\d+) mnt lalu$/, '$1m ago').replace(/^(\d+) jam lalu$/, '$1h ago').replace(/^(\d+) hari lalu$/, '$1d ago') : w)
const isAnon = (r) => !r.name || ['Donatur', 'Teman Sedekah'].includes(r.name)
// Tumpukan inisial donatur terbaru di kartu atas
const wajah = computed(() => terbaru.value.slice(0, 4))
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
          <div ref="daftar" class="mt-4 rounded-3xl bg-white overflow-hidden shadow-sm border border-gray-100" style="scroll-margin-top: 7.5rem">
            <div ref="isi" class="transition-opacity duration-200" :class="{ 'opacity-40': loading }" :aria-busy="loading">
            <div v-if="data.rows.length === 0" class="py-12 text-center">
              <Icon name="heart" class="w-10 h-10 text-gray-200 mx-auto mb-3" />
              <p style="font-size:13px;color:#9ca3af">{{ t('teman.empty') }}</p>
            </div>
            <!-- Dua baris per donasi: judul kampanye panjang dipotong rapi tanpa mendesak nominal -->
            <ul :key="halaman" class="daftar-masuk divide-y divide-gray-100">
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
          </div>

          <p data-t="menampilkan" class="mt-3 text-center text-[11px] text-gray-400">{{ data.rows.length ? t('teman.showing', { start: (halaman - 1) * PER + 1, end: (halaman - 1) * PER + data.rows.length, total: money(data.total) }) : '' }}</p>

          <div v-if="pages > 1" class="mt-3"><Paginasi :page="halaman" :pages="pages" :busy="loading" @go="go" /></div>
      </div>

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
