<script setup>
// Donasi cepat: panel dari bawah yang bisa dibuka dari halaman mana pun lewat tombol Donasi di navbar.
// Isinya pilihan program + formulir donasi yang sama dengan beranda (DonateForm mode sheet); alur bayar tidak diubah.
import { ref, computed, watch, onBeforeUnmount } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import Icon from './Icon.vue'
import DonateForm from './DonateForm.vue'
import { donate, submitting } from '../donate'
import { isEn, stripLocale, lp } from '../i18n'
import { shortRb } from '../utils/format'

const open = defineModel({ type: Boolean, default: false })
const route = useRoute()
const router = useRouter()

const UMUM = 'sedekah' // kampanye umum (sama dengan formulir beranda)
const ZAKAT = 'zakat', WAKAF = 'wakaf' // kartu tetap; kampanyenya kampanye sistem dengan id tetap
const JENIS_ZAKAT = [
  { id: 'zakatcamp-penghasilan-01', title: 'Zakat Penghasilan', id_label: 'Penghasilan', en_label: 'Income' },
  { id: 'zakatcamp-maal-000000001', title: 'Zakat Maal', id_label: 'Maal', en_label: 'Wealth' },
  { id: 'zakatcamp-emas-000000001', title: 'Zakat Emas & Perak', id_label: 'Emas & Perak', en_label: 'Gold & Silver' },
  { id: 'zakatcamp-investasi-0001', title: 'Zakat Investasi', id_label: 'Investasi', en_label: 'Investment' },
  { id: 'zakatcamp-perniagaan-001', title: 'Zakat Perniagaan', id_label: 'Perniagaan', en_label: 'Trade' },
]
const WAKAF_TETAP = { id: 'wakafcamp-umum-000000001', title: 'Wakaf Umum' }
const BATAS_PROGRAM = 12
const pilih = ref(UMUM)
const jenisZakat = ref(JENIS_ZAKAT[0].id)
const daftar = ref([])
const termuat = ref(false)

// Di halaman detail program, program itu langsung terpilih
const slugHalaman = computed(() => {
  const m = stripLocale(route.path).match(/^\/campaigns\/([^/]+)/)
  return m ? decodeURIComponent(m[1]) : ''
})

async function muat() {
  if (termuat.value) return
  try {
    const r = await fetch('/api/campaigns/feed?limit=' + BATAS_PROGRAM)
    daftar.value = r.ok ? (await r.json()).campaigns || [] : []
  } catch { daftar.value = [] }
  termuat.value = true
}

function keProgram() { open.value = false; router.push(lp('/campaigns')) }
const pct = (c) => (c.target_amount ? Math.min(100, Math.round(((c.raised_amount || 0) / c.target_amount) * 100)) : 0)
const L = computed(() => (isEn.value
  ? { title: 'Quick donation', sub: 'Pick a program, set the amount, then pay.', umum: 'General Sedekah', umumSub: 'Distributed where it is needed most', zakat: 'Zakat', zakatSub: 'Fulfil your obligation', wakaf: 'Waqf', wakafSub: 'Gifts that keep giving', jenis: 'Type of zakat', hitung: 'Not sure of the amount? Calculate zakat', semua: 'See all programs', program: 'Program', close: 'Close', raised: 'raised' }
  : { title: 'Donasi Cepat', sub: 'Pilih program, atur nominal, lalu bayar.', umum: 'Sedekah Umum', umumSub: 'Disalurkan ke yang paling membutuhkan', zakat: 'Zakat', zakatSub: 'Tunaikan kewajiban', wakaf: 'Wakaf', wakafSub: 'Amal yang terus mengalir', jenis: 'Jenis zakat', hitung: 'Belum tahu nominalnya? Hitung zakat', semua: 'Lihat semua program', program: 'Program', close: 'Tutup', raised: 'terkumpul' }))

watch(open, (v) => {
  document.documentElement.style.overflow = v ? 'hidden' : ''
  if (v) {
    pilih.value = slugHalaman.value || UMUM
    muat()
    window.addEventListener('keydown', onKey)
  } else window.removeEventListener('keydown', onKey)
})
function onKey(e) { if (e.key === 'Escape') open.value = false }
onBeforeUnmount(() => { document.documentElement.style.overflow = ''; window.removeEventListener('keydown', onKey) })

// Pindah halaman (mis. setelah donasi dibuat) menutup panel
watch(() => route.fullPath, () => { open.value = false })

async function kirim(payload) {
  const awal = route.fullPath
  const tetap = pilih.value === ZAKAT ? JENIS_ZAKAT.find((j) => j.id === jenisZakat.value) : pilih.value === WAKAF ? WAKAF_TETAP : null
  await donate(payload, pilih.value, null, tetap)
  // donate() pindah ke halaman pembayaran bila berhasil; bila gagal panel tetap terbuka agar isian tidak hilang
  if (router.currentRoute.value.fullPath !== awal) open.value = false
}
</script>

<template>
  <Teleport to="body">
    <Transition name="cepat" :duration="340">
      <div v-if="open" class="cepat fixed inset-0 flex items-end justify-center" style="z-index: 70" role="dialog" aria-modal="true" :aria-label="L.title">
        <div class="cepat-fond absolute inset-0" @click="open = false"></div>
        <div class="cepat-panel relative w-full max-w-[448px] flex flex-col rounded-t-[28px] bg-white" style="max-height: 92vh">
          <!-- kepala: pegangan, judul, tutup -->
          <div class="shrink-0 px-5 pt-3 pb-3 rounded-t-[28px] relative overflow-hidden" style="background: linear-gradient(135deg, var(--lime-dark) 0%, var(--lime) 100%)">
            <div class="absolute -right-8 -top-10 w-36 h-36 rounded-full" style="background: rgba(255, 255, 255, 0.12)"></div>
            <div class="absolute right-10 top-6 w-14 h-14 rounded-full" style="background: rgba(255, 255, 255, 0.1)"></div>
            <div class="flex justify-center mb-3 relative"><div class="w-10 h-1 rounded-full bg-white/50"></div></div>
            <div class="flex items-start justify-between gap-3 relative">
              <div class="flex items-center gap-3 min-w-0">
                <span class="w-11 h-11 rounded-2xl flex items-center justify-center shrink-0" style="background: rgba(255, 255, 255, 0.2); box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.4)"><Icon name="heart" class="w-6 h-6 text-white" /></span>
                <div class="min-w-0">
                  <p class="text-[17px] font-extrabold text-white leading-tight">{{ L.title }}</p>
                  <p class="text-[12px] text-white/80 leading-snug mt-0.5">{{ L.sub }}</p>
                </div>
              </div>
              <button type="button" :aria-label="L.close" class="w-8 h-8 rounded-full flex items-center justify-center shrink-0 transition-transform active:scale-90" style="background: rgba(255, 255, 255, 0.2)" @click="open = false"><Icon name="x" class="w-4 h-4 text-white" /></button>
            </div>
          </div>

          <div class="overflow-y-auto flex-1 px-4 pt-4 pb-6" style="-webkit-overflow-scrolling: touch; overscroll-behavior: contain">
            <p class="text-[12px] font-semibold text-gray-700 mb-2">{{ L.program }}</p>
            <div class="cepat-baris flex gap-2.5 -mx-4 px-4 pb-2 mb-3 overflow-x-auto" style="scroll-snap-type: x proximity">
              <button type="button" class="cepat-kartu" :class="{ aktif: pilih === UMUM }" :aria-pressed="pilih === UMUM" @click="pilih = UMUM">
                <span class="block w-full h-[68px] rounded-xl flex items-center justify-center" style="background: linear-gradient(135deg, var(--lime-dark), var(--lime))"><Icon name="heart" class="w-7 h-7 text-white" /></span>
                <span class="cepat-judul">{{ L.umum }}</span>
                <span class="cepat-sub">{{ L.umumSub }}</span>
                <span v-if="pilih === UMUM" class="cepat-cek"><Icon name="check" class="w-3 h-3 text-white" /></span>
              </button>
              <button type="button" class="cepat-kartu" :class="{ aktif: pilih === ZAKAT }" :aria-pressed="pilih === ZAKAT" @click="pilih = ZAKAT">
                <span class="block w-full h-[68px] rounded-xl flex items-center justify-center" style="background: linear-gradient(135deg, #0f766e, #14b8a6)"><Icon name="sparkles" class="w-7 h-7 text-white" /></span>
                <span class="cepat-judul">{{ L.zakat }}</span>
                <span class="cepat-sub">{{ L.zakatSub }}</span>
                <span v-if="pilih === ZAKAT" class="cepat-cek"><Icon name="check" class="w-3 h-3 text-white" /></span>
              </button>
              <button type="button" class="cepat-kartu" :class="{ aktif: pilih === WAKAF }" :aria-pressed="pilih === WAKAF" @click="pilih = WAKAF">
                <span class="block w-full h-[68px] rounded-xl flex items-center justify-center" style="background: linear-gradient(135deg, #b45309, #f59e0b)"><Icon name="gift" class="w-7 h-7 text-white" /></span>
                <span class="cepat-judul">{{ L.wakaf }}</span>
                <span class="cepat-sub">{{ L.wakafSub }}</span>
                <span v-if="pilih === WAKAF" class="cepat-cek"><Icon name="check" class="w-3 h-3 text-white" /></span>
              </button>
              <template v-if="!termuat">
                <div v-for="i in 2" :key="i" class="cepat-kartu cepat-kerangka" aria-hidden="true"></div>
              </template>
              <button v-for="c in daftar" :key="c.id" type="button" class="cepat-kartu" :class="{ aktif: pilih === c.slug }" :aria-pressed="pilih === c.slug" @click="pilih = c.slug">
                <span class="block w-full h-[68px] rounded-xl overflow-hidden bg-gray-100">
                  <img v-if="c.image_url" :src="c.image_url" :alt="c.title" loading="lazy" class="w-full h-full object-cover" />
                </span>
                <span class="cepat-judul">{{ c.title }}</span>
                <span class="cepat-bar"><span :style="{ width: pct(c) + '%' }"></span></span>
                <span class="cepat-sub">Rp{{ shortRb(c.raised_amount || 0) }} {{ L.raised }}</span>
                <span v-if="pilih === c.slug" class="cepat-cek"><Icon name="check" class="w-3 h-3 text-white" /></span>
              </button>
              <button v-if="termuat && daftar.length >= BATAS_PROGRAM" type="button" class="cepat-kartu cepat-semua" @click="keProgram">
                <Icon name="layoutGrid" class="w-6 h-6" />
                <span class="text-[12px] font-bold text-center leading-tight">{{ L.semua }}</span>
                <Icon name="arrowRight" class="w-4 h-4" />
              </button>
            </div>

            <div v-if="pilih === ZAKAT" class="cepat-jenis mb-3">
              <p class="text-[12px] font-semibold text-gray-700 mb-2">{{ L.jenis }}</p>
              <div class="flex flex-wrap gap-2">
                <button v-for="j in JENIS_ZAKAT" :key="j.id" type="button" class="cepat-chip" :class="{ aktif: jenisZakat === j.id }" :aria-pressed="jenisZakat === j.id" @click="jenisZakat = j.id">{{ isEn ? j.en_label : j.id_label }}</button>
              </div>
              <router-link :to="lp('/kalkulatorzakat')" class="inline-flex items-center gap-1 mt-2.5 text-[12px] font-semibold text-[color:var(--lime-text)]" @click="open = false">{{ L.hitung }} <Icon name="arrowRight" class="w-3.5 h-3.5" /></router-link>
            </div>

            <DonateForm sheet :submitting="submitting" @submit="kirim" />
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style>
.cepat-fond { background: rgba(8, 15, 44, 0.5); }
.cepat-panel { box-shadow: 0 -12px 48px rgba(8, 15, 44, 0.28); padding-bottom: env(safe-area-inset-bottom); }
.cepat-enter-active .cepat-fond, .cepat-leave-active .cepat-fond { transition: opacity 0.3s ease; }
.cepat-enter-active .cepat-panel { transition: transform 0.34s cubic-bezier(0.32, 0.72, 0, 1); }
.cepat-leave-active .cepat-panel { transition: transform 0.26s cubic-bezier(0.4, 0, 1, 1); }
.cepat-enter-from .cepat-fond, .cepat-leave-to .cepat-fond { opacity: 0; }
.cepat-enter-from .cepat-panel, .cepat-leave-to .cepat-panel { transform: translateY(100%); }
.cepat-semua { align-items: center; justify-content: center; gap: 8px; color: var(--lime-text); background: #f0f6fc; border-style: dashed; border-color: var(--lime-dark); min-height: 150px; }
.cepat-chip { padding: 7px 13px; border-radius: 99px; font-size: 12px; font-weight: 600; color: #374151; border: 1.5px solid #e5e7eb; background: #fafafa; transition: all 0.2s; }
.cepat-chip:active { transform: scale(0.96); }
.cepat-chip.aktif { border-color: var(--lime-dark); background: #f0f6fc; color: var(--lime-text); font-weight: 700; }
/* tombol bayar menempel di bawah panel supaya selalu terlihat */
.cepat .donate-cta { position: sticky; bottom: 0; z-index: 2; box-shadow: 0 0 0 8px #fff, 0 28px 0 8px #fff, 0 -10px 18px 4px #fff !important; }
.cepat-baris { scrollbar-width: none; scroll-padding-inline: 16px; }
.cepat-baris::-webkit-scrollbar { display: none; }
.cepat-kartu {
  position: relative; flex: 0 0 132px; scroll-snap-align: start; text-align: left;
  display: flex; flex-direction: column; gap: 4px; padding: 6px 6px 9px;
  border: 1.5px solid #e5e7eb; border-radius: 16px; background: #fafafa;
  transition: border-color 0.2s, background 0.2s, transform 0.15s, box-shadow 0.2s;
}
.cepat-kartu:active { transform: scale(0.97); }
.cepat-kartu.aktif { border-color: var(--lime-dark); background: #f0f6fc; box-shadow: 0 4px 14px color-mix(in srgb, var(--lime) 25%, transparent); }
.cepat-judul { font-size: 12px; font-weight: 700; color: #111827; line-height: 1.3; padding: 2px 3px 0; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; min-height: 2.6em; }
.cepat-sub { font-size: 10.5px; color: #6b7280; padding: 0 3px; line-height: 1.3; }
.cepat-bar { display: block; height: 4px; margin: 0 3px; border-radius: 99px; background: #e5e7eb; overflow: hidden; }
.cepat-bar > span { display: block; height: 100%; border-radius: 99px; background: linear-gradient(90deg, var(--lime-dark), var(--lime)); }
.cepat-cek { position: absolute; top: 12px; right: 12px; width: 20px; height: 20px; border-radius: 99px; display: flex; align-items: center; justify-content: center; background: var(--lime-dark); box-shadow: 0 2px 6px rgba(0, 0, 0, 0.25); }
.cepat-kerangka { min-height: 150px; background: linear-gradient(90deg, #f3f4f6, #e9ecf0, #f3f4f6); background-size: 200% 100%; animation: cepat-kilau 1.2s infinite linear; border-color: transparent; }
@keyframes cepat-kilau { to { background-position: -200% 0; } }
@media (prefers-reduced-motion: reduce) {
  .cepat-enter-active .cepat-fond, .cepat-leave-active .cepat-fond, .cepat-enter-active .cepat-panel, .cepat-leave-active .cepat-panel, .cepat-kartu { transition: none; }
  .cepat-kerangka { animation: none; }
}
</style>
