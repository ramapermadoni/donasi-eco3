<script setup>
import { shareLink } from '../utils/share'
import { ref, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { t, lp } from '../i18n'
import Icon from '../components/Icon.vue'
import BottomNav from '../components/BottomNav.vue'
import videos from '../data/videos.json'
import { auth } from '../auth'

// Replace with Frappe: list of videos {src, poster, caption, likes, comments, campaign}
const router = useRouter()
const route = useRoute()
const items = ref(videos.map((v) => ({ ...v, likes: +v.likes || 0, liked: false, saved: false, open: false, tegak: true, mendatar: false })))
const muted = ref(true)
// Lapisan tombol & keterangan diam di tempat; hanya isinya berganti mengikuti video yang tampil.
const aktif = ref(0)
const kini = computed(() => items.value[aktif.value])
const progress = ref(0)
function onTime(i, e) { const el = e.currentTarget; if (!el.paused && el.duration) progress.value = el.currentTime / el.duration }
const root = ref(null)
const els = ref([])
let io = null

function playOnly(i) { els.value.forEach((v, n) => { if (!v) return; if (n === i) { v.muted = muted.value; putar(n) } else v.pause() }) }
// Autoplay bisa ditolak peramban (mis. Mode Daya Rendah iPhone): tampilkan tombol putar, bukan layar hitam saja.
function putar(i) { els.value[i]?.play().catch((e) => { if (e.name === 'NotAllowedError' && items.value[i]) items.value[i].ditahan = true }) }
function toggleMute() { muted.value = !muted.value; els.value.forEach((v) => v && (v.muted = muted.value)) }
const REAL = import.meta.env.VITE_REAL_API !== '0'
const toast = ref('')
function say(m) { toast.value = m; setTimeout(() => (toast.value = ''), 1800) }
const butuhMasuk = ref(false) // lembar ajakan masuk
const komen = ref(null) // lembar komentar: { v, rows, total, text, memuat, kirim }

async function kirim(url, body, method = 'POST') {
  const r = await fetch(url, { method, headers: { 'Content-Type': 'application/json' }, body: body ? JSON.stringify(body) : undefined })
  let d = null
  try { d = await r.json() } catch { /* kosong */ }
  if (!r.ok) throw new Error((d && d.error) || t('akun.errGeneric'))
  return d
}
async function muatState() {
  if (!REAL) return
  try {
    const r = await fetch('/api/video/state')
    if (!r.ok) return
    const d = await r.json()
    items.value.forEach((v) => { const s = d[v.id]; if (s) Object.assign(v, { likes: s.likes, comments: s.comments, liked: s.liked, saved: s.saved }) })
  } catch { /* hitungan bawaan tetap tampil */ }
}
// Suka & simpan: wajib masuk (peramban tamu diajak masuk). Optimis: tampilan berubah dulu, dikembalikan bila server menolak.
async function reaksi(v, jenis) {
  if (REAL && !auth.user) { butuhMasuk.value = true; return }
  const kunci = jenis === 'suka' ? 'liked' : 'saved'
  const lama = { l: v.likes, a: v[kunci] }
  v[kunci] = !v[kunci]
  if (jenis === 'suka') v.likes += v[kunci] ? 1 : -1
  else say(v[kunci] ? t('video.savedToast') : t('video.unsavedToast'))
  if (!REAL) return
  try {
    const r = await kirim('/api/video/toggle', { video: v.id, jenis })
    v[kunci] = r.active
    if (jenis === 'suka') v.likes = r.likes
  } catch (e) { v[kunci] = lama.a; v.likes = lama.l; say(e.message) }
}
const like = (v) => reaksi(v, 'suka')
const simpan = (v) => reaksi(v, 'simpan')
async function bukaKomen(v) {
  komen.value = { v, rows: [], total: v.comments, text: '', memuat: REAL, kirim: false }
  if (!REAL) return
  try {
    const r = await fetch(`/api/video/${encodeURIComponent(v.id)}/comments`)
    const d = await r.json()
    komen.value.rows = d.rows || []
    komen.value.total = d.total ?? v.comments
  } catch { /* daftar kosong */ }
  komen.value.memuat = false
}
async function kirimKomen() {
  const k = komen.value
  const teks = k.text.trim()
  if (!teks || k.kirim) return
  if (REAL && !auth.user) { butuhMasuk.value = true; return }
  k.kirim = true
  try {
    if (REAL) {
      const r = await kirim(`/api/video/${encodeURIComponent(k.v.id)}/comments`, { text: teks })
      k.rows.unshift(r.comment)
      k.v.comments = r.comments
    } else {
      k.rows.unshift({ id: 'l' + Date.now(), name: 'Anda', text: teks, when: t('video.justNow'), mine: true })
      k.v.comments = (+k.v.comments || 0) + 1
    }
    k.text = ''
  } catch (e) { say(e.message) }
  k.kirim = false
}
async function laporKomen(c) {
  if (REAL && !auth.user) { butuhMasuk.value = true; return }
  try {
    if (REAL) await kirim(`/api/video/comments/${encodeURIComponent(c.id)}/report`)
    c.dilapor = true
    say(t('video.reported'))
  } catch (e) { say(e.message) }
}
function keAkun() { butuhMasuk.value = false; komen.value = null; router.push(lp('/akun')) }
async function share(v) {
  const url = location.origin + lp('/video') + '?v=' + encodeURIComponent(v.id)
  await shareLink('donasi', url, () => say(t('video.linkCopied')))
}
// Seperti Reels/TikTok: video tegak memenuhi layar (dipotong sedikit di tepi); video mendatar/persegi utuh di tengah area terlihat.
function ukur(v, e) { const el = e.currentTarget; if (el.videoWidth) { v.tegak = el.videoHeight / el.videoWidth >= 1.3; v.mendatar = el.videoWidth / el.videoHeight >= 1.15 } }
// Layar penuh untuk video mendatar/persegi (seperti TikTok/Reels): putar ke lanskap bila peramban mengizinkan.
async function layarPenuh(i) {
  const el = els.value[i]
  if (!el) return
  try {
    if (el.requestFullscreen) await el.requestFullscreen()
    else if (el.webkitEnterFullscreen) el.webkitEnterFullscreen() // iPhone Safari
    else if (el.webkitRequestFullscreen) el.webkitRequestFullscreen()
    if (el.videoWidth > el.videoHeight && screen.orientation && screen.orientation.lock) screen.orientation.lock('landscape').catch(() => {})
    el.play().catch(() => {})
  } catch (e) { /* peramban menolak: abaikan */ }
}
function tap(i) { const el = els.value[i]; el && (el.paused ? putar(i) : el.pause()) }

onMounted(async () => {
  muatState()
  await nextTick()
  io = new IntersectionObserver((es) => es.forEach((e) => {
    if (!e.isIntersecting || e.intersectionRatio <= 0.6) return
    const i = +e.target.dataset.i
    if (i !== aktif.value) progress.value = 0
    aktif.value = i
    playOnly(i)
  }), { root: root.value, threshold: [0.6] })
  root.value.querySelectorAll('section').forEach((s) => io.observe(s))
  const q = String(route.query.v || '')
  const target = q && root.value.querySelector('#video-' + CSS.escape(q))
  if (target) root.value.scrollTop = target.offsetTop
})
onBeforeUnmount(() => { io && io.disconnect(); els.value.forEach((v) => v && v.pause()) })
</script>

<template>
  <div class="desktop-bg" aria-hidden="true"></div>
  <div class="vd">
    <div class="bg-black">
      <div ref="root" class="h-[100dvh] overflow-y-scroll snap-y snap-mandatory" style="scrollbar-width:none">
        <section v-for="(v, i) in items" :id="'video-' + v.id" :key="v.id" :data-i="i" class="relative h-[100dvh] snap-start flex items-center justify-center max-w-[480px] mx-auto">
          <div class="h-full w-full flex overflow-x-auto snap-x snap-mandatory" style="scrollbar-width:none;overscroll-behavior-x:contain">
            <div class="min-w-full h-full snap-center flex justify-center bg-black" :class="v.mendatar ? 'flex-col items-center' : ''" :style="v.tegak ? '' : 'padding-bottom:calc(5.25rem + env(safe-area-inset-bottom))'">
              <video :ref="(el) => (els[i] = el)" :src="v.src" :poster="v.poster || undefined" class="w-full" :class="v.tegak ? 'h-full object-cover' : v.mendatar ? 'h-auto max-h-full object-contain' : 'h-full object-contain'" muted loop playsinline preload="metadata" @click="tap(i)" @loadedmetadata="ukur(v, $event)" @timeupdate="onTime(i, $event)" @playing="v.ditahan = false"></video>
              <button v-if="v.mendatar" :aria-label="t('video.fullscreen')" class="self-start ml-3 mt-2 inline-flex items-center gap-1.5 px-2.5 py-1 bg-white/15 text-white font-semibold active:scale-95 transition-transform" style="font-size:11px;border-radius:9999px" @click="layarPenuh(i)">
                <Icon name="maximize" style="width:13px;height:13px;stroke-width:2.5" /><span>{{ t('video.fullscreen') }}</span>
              </button>
            </div>
          </div>
          <div v-if="v.ditahan" class="absolute inset-0 flex items-center justify-center pointer-events-none">
            <button data-t="putar" aria-label="Putar video" class="pointer-events-auto w-[72px] h-[72px] rounded-full flex items-center justify-center active:scale-90 transition-transform" style="background:rgba(0,0,0,0.55)" @click="tap(i)">
              <svg viewBox="0 0 24 24" width="34" height="34" fill="#fff" aria-hidden="true"><path d="M8 5v14l11-7z" /></svg>
            </button>
          </div>
        </section>
      </div>
      <div v-if="kini" class="fixed top-0 left-1/2 -translate-x-1/2 w-full max-w-[480px] h-[100dvh] z-10 pointer-events-none">
          <div class="[&>button]:pointer-events-auto absolute right-3 bottom-32 flex flex-col items-center gap-5 z-10">
            <button class="flex flex-col items-center gap-1 text-white active:scale-90 transition-transform" @click="like(kini)">
              <Icon name="heart" class="w-8 h-8 drop-shadow" :style="{ fill: kini.liked ? '#ef4444' : 'rgba(0,0,0,0.3)', stroke: kini.liked ? '#ef4444' : 'white' }" /><span class="text-xs font-semibold drop-shadow">{{ kini.likes }}</span>
            </button>
            <button class="flex flex-col items-center gap-1 text-white active:scale-90 transition-transform" :aria-label="t('video.comments')" @click="bukaKomen(kini)">
              <Icon name="message" class="w-8 h-8 drop-shadow" style="fill:rgba(0,0,0,0.3);stroke:white" /><span class="text-xs font-semibold drop-shadow">{{ kini.comments }}</span>
            </button>
            <button class="flex flex-col items-center gap-1 text-white active:scale-90 transition-transform" @click="simpan(kini)">
              <Icon name="bookmark" class="w-8 h-8 drop-shadow" :style="{ fill: kini.saved ? 'var(--lime)' : 'rgba(0,0,0,0.3)', stroke: kini.saved ? 'var(--lime)' : 'white' }" /><span class="text-xs font-semibold drop-shadow">{{ t('video.save') }}</span>
            </button>
            <button class="flex flex-col items-center gap-1 text-white active:scale-90 transition-transform" @click="share(kini)">
              <Icon name="share" class="w-8 h-8 drop-shadow" style="fill:rgba(0,0,0,0.3);stroke:white" /><span class="text-xs font-semibold drop-shadow">{{ t('video.share') }}</span>
            </button>
          </div>

          <button :aria-label="t('video.tapToUnmute')" class="pointer-events-auto absolute top-4 right-4 z-20 inline-flex items-center gap-1 px-2 py-1 bg-white active:scale-95 transition-transform" :class="{ 'animate-pulse': muted }" style="box-shadow:0 2px 10px rgba(0,0,0,0.3)" @click="toggleMute">
            <Icon :name="muted ? 'micOff' : 'mic'" style="width:13px;height:13px;stroke-width:2.5" :style="{ color: muted ? '#dc2626' : '#16a34a' }" />
            <span class="font-bold" :style="{ fontSize: '11px', color: muted ? '#dc2626' : '#16a34a' }">Audio: {{ muted ? 'OFF' : 'ON' }}</span>
          </button>

          <div class="absolute inset-x-0 bottom-24 z-10 text-white">
            <div class="pl-4 pr-20">
              <router-link v-if="kini.campaignSlug" class="pointer-events-auto mb-3 inline-flex items-center gap-1.5 px-3 py-2 font-bold bg-white text-[#1a1a1a] active:scale-95 transition-transform" style="font-size:12px;box-shadow:0 2px 10px rgba(0,0,0,0.25);border-left:4px solid var(--lime)" :to="lp('/campaigns/' + kini.campaignSlug)">
                <Icon name="shoppingBasket" class="w-4 h-4" style="color:#005399;stroke-width:2.5" /><span class="truncate max-w-[200px]">{{ kini.campaignTitle || t('video.donate') }}</span>
              </router-link>
              <div class="flex items-center gap-2">
                <img src="/logo-donasi.svg" alt="" class="w-9 h-9 rounded-full flex-shrink-0" style="border:2px solid white;background:#fff;box-shadow:0 2px 8px rgba(0,0,0,0.3)" />
                <p class="font-bold drop-shadow" style="font-size:15px">donasi</p>
                <Icon name="badgeCheck" class="flex-shrink-0" style="width:18px;height:18px;fill:#3897f0;stroke:white" />
              </div>
              <p v-if="kini.caption" class="pointer-events-auto drop-shadow mt-2 text-white/85" :class="{ 'line-clamp-2': !kini.open }" style="font-size:12px;line-height:1.5;white-space:pre-line" @click="kini.open = !kini.open">{{ kini.caption }}</p>
            </div>
          </div>
          <div class="absolute inset-x-0 bottom-0 h-56 pointer-events-none" style="background:linear-gradient(180deg, transparent 0%, rgba(0,0,0,0.65) 100%)"></div>
      </div>
      <div class="fixed left-1/2 -translate-x-1/2 w-full max-w-[480px] z-40 px-4 pointer-events-none" style="bottom:calc(5.5rem + env(safe-area-inset-bottom))">
        <div class="h-[3px] rounded-full overflow-hidden" style="background:rgba(255,255,255,0.25)"><div class="h-full" :style="{ width: Math.min(progress * 100, 100) + '%', background: 'var(--lime)' }"></div></div>
      </div>
    </div>
  </div>
  <div v-if="toast" class="toast" style="z-index:80">{{ toast }}</div>

  <div v-if="komen || butuhMasuk" class="fixed inset-0 z-[60]" style="background:rgba(0,0,0,0.5)" @click.self="komen = null; butuhMasuk = false">
    <div class="absolute bottom-0 left-1/2 -translate-x-1/2 w-full max-w-[480px] bg-white rounded-t-2xl flex flex-col" style="max-height:72dvh;padding-bottom:env(safe-area-inset-bottom)">
      <template v-if="butuhMasuk">
        <div class="p-6 text-center">
          <p class="font-bold" style="font-size:16px">{{ t('video.loginTitle') }}</p>
          <p class="mt-2 text-gray-600" style="font-size:13px;line-height:1.5">{{ t('video.loginBody') }}</p>
          <div class="mt-5 grid grid-cols-2 gap-3">
            <button class="py-3 font-bold text-white" style="background:#005399;border-radius:12px" @click="keAkun">{{ t('video.loginBtn') }}</button>
            <button class="py-3 font-bold" style="border:2px solid #005399;color:#005399;border-radius:12px" @click="keAkun">{{ t('video.registerBtn') }}</button>
          </div>
        </div>
      </template>
      <template v-else>
        <div class="flex items-center justify-between px-4 pt-4 pb-2">
          <p class="font-bold" style="font-size:15px">{{ t('video.comments') }} <span class="text-gray-500 font-normal">({{ komen.total }})</span></p>
          <button class="text-gray-500 px-2" style="font-size:22px;line-height:1" aria-label="Tutup" @click="komen = null">×</button>
        </div>
        <div class="flex-1 overflow-y-auto px-4 pb-2" style="min-height:120px">
          <p v-if="komen.memuat" class="py-8 text-center text-gray-400" style="font-size:13px">{{ t('common.loading') }}</p>
          <p v-else-if="!komen.rows.length" class="py-8 text-center text-gray-400" style="font-size:13px">{{ t('video.commentEmpty') }}</p>
          <div v-for="c in komen.rows" :key="c.id" class="py-2.5 border-b border-gray-100">
            <div class="flex items-center gap-2" style="font-size:12px">
              <span class="font-semibold">{{ c.mine ? 'Anda' : c.name }}</span><span class="text-gray-400">{{ c.when }}</span>
              <button v-if="!c.mine && !c.dilapor" class="ml-auto text-gray-400" @click="laporKomen(c)">{{ t('video.report') }}</button>
              <span v-else-if="c.dilapor" class="ml-auto text-gray-400">✓</span>
            </div>
            <p class="mt-1" style="font-size:13.5px;line-height:1.45;white-space:pre-line;word-break:break-word">{{ c.text }}</p>
          </div>
        </div>
        <form class="flex gap-2 p-3 border-t border-gray-100" @submit.prevent="kirimKomen">
          <input v-model="komen.text" maxlength="300" class="flex-1 min-w-0 px-3 py-2.5 bg-gray-100 outline-none" style="border-radius:999px;font-size:16px" :placeholder="t('video.commentPlaceholder')" @focus="REAL && !auth.user && (butuhMasuk = true)" />
          <button type="submit" class="px-4 font-bold text-white disabled:opacity-40" style="background:#005399;border-radius:999px" :disabled="!komen.text.trim() || komen.kirim">{{ t('video.send') }}</button>
        </form>
      </template>
    </div>
  </div>
  <BottomNav hide-fab />
</template>
