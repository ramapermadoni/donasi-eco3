<script setup>
import { computed, ref, onMounted } from 'vue'
import { lsGet, lsSet } from '../utils/storage'
import { milikSendiri } from '../utils/milikSendiri'
import { ambilFitur } from '../composables/useFitur'
import { useRoute } from 'vue-router'
import { useRouter } from 'vue-router'
import Icon from './Icon.vue'
import HomePopupMenu from './HomePopupMenu.vue'
import DonasiCepat from './DonasiCepat.vue'
import { t, lp, stripLocale } from '../i18n'
const props = defineProps({ hideTabs: Boolean, hideFab: Boolean })
// sedekah.id hanya menampilkan video mini di beranda dan detail campaign
const route = useRoute()
const path = computed(() => stripLocale(route.path))
const router = useRouter()
// Tombol Donasi: bila menu program (Desk) aktif, menu itu yang terbuka; kalau tidak, panel donasi cepat naik dari bawah.
const cepat = ref(false)
function donasi() {
  if (!window.dispatchEvent(new CustomEvent('dtp:home-popup', { cancelable: true }))) return
  cepat.value = true
}
const showFab = computed(() => !props.hideFab && !tutup.value && !!fabVideo.value && ((path.value === '/' && !route.query.tab) || path.value.startsWith('/campaigns/')))
// Video mini: video terbaru milik lembaga dari server. Tidak tampil bila belum ada, bila masih video contoh situs asal,
// bila gagal dimuat, atau bila sudah ditutup pengguna hari ini.
const TUTUP = 'donasi_video_mini_tutup'
const hariIni = () => new Date().toISOString().slice(0, 10)
const fabVideo = ref('')
const tutup = ref(lsGet(TUTUP) === hariIni())
function tutupVideo() { tutup.value = true; lsSet(TUTUP, hariIni()) }
onMounted(async () => {
  if (tutup.value) return
  if ((await ambilFitur()).videoMini === false) return // saklar Pengaturan Fitur
  try {
    const r = await fetch('/api/video/latest')
    const v = r.ok ? (await r.json()).video : null
    if (v && milikSendiri(v.videoUrl)) fabVideo.value = v.videoUrl
  } catch { /* tanpa video */ }
})
const tabs = [
  { k: 'beranda', i: 'house', h: '/' }, { k: 'program', i: 'layoutGrid', h: '/campaigns' },
  { k: 'video', i: 'play', h: '/video' }, { k: 'akun', i: 'circleUser', h: '/akun' },
]
const on = (h) => (h === '/' ? path.value === '/' : h === '/campaigns' ? path.value.endsWith('/campaigns') : path.value.startsWith(h))
</script>

<template>
  <div>
    <div v-if="showFab" class="fixed left-1/2 -translate-x-1/2 w-full max-w-[448px] z-40 px-3 pointer-events-none bottom-[calc(11rem+env(safe-area-inset-bottom))]">
      <div class="flex justify-end">
        <div class="relative pointer-events-auto">
        <button type="button" aria-label="Tutup video" class="absolute -top-2 -left-2 z-10 w-6 h-6 rounded-full bg-white text-gray-700 flex items-center justify-center" style="box-shadow: 0 2px 6px rgba(0,0,0,0.3)" @click="tutupVideo"><Icon name="x" class="w-3.5 h-3.5" /></button>
        <router-link :to="lp('/video')" aria-label="Video donasi" class="pointer-events-auto block relative overflow-hidden rounded-xl transition-transform active:scale-95 hover:scale-105"
          style="width: 92px; height: 156px; box-shadow: 0 6px 18px rgba(0, 0, 0, 0.3); border: 2px solid white; background: #000">
          <video :src="fabVideo" class="w-full h-full object-cover" autoplay muted loop playsinline preload="metadata" @error="fabVideo = ''"></video>
        </router-link>
        </div>
      </div>
    </div>
    <nav v-if="!hideTabs" class="fixed bottom-0 left-0 right-0 z-50 px-3 pb-3 pt-2 pointer-events-none">
      <div class="max-w-[448px] mx-auto flex items-center gap-2">
        <div :class="{ 'kaca-gelap': path === '/video' }" class="kaca pointer-events-auto flex-1 grid grid-cols-4 h-16 p-1.5 rounded-full">
          <router-link v-for="it in tabs" :key="it.k" :to="lp(it.h)" :aria-current="on(it.h) ? 'page' : undefined"
            class="flex flex-col items-center justify-center gap-0.5 rounded-full transition-all active:scale-95"
            :class="on(it.h) ? 'kaca-aktif' : ''">
            <Icon :name="it.i" class="w-[22px] h-[22px]" :stroke-width="on(it.h) ? 2.5 : 2" />
            <span class="text-[11px] leading-none" :style="{ fontWeight: on(it.h) ? 700 : 500 }">{{ t(`nav.${it.k}`) }}</span>
          </router-link>
        </div>
        <button type="button" data-t="donasi-cepat" class="tombol-donasi pointer-events-auto shrink-0 w-16 h-16 rounded-full flex flex-col items-center justify-center gap-0.5 text-white transition-transform active:scale-95" @click="donasi">
          <Icon name="heart" class="w-6 h-6" />
          <span class="text-[11px] leading-none font-bold">{{ t('nav.donasi') }}</span>
        </button>
      </div>
    </nav>
    <HomePopupMenu v-if="!hideTabs" />
    <DonasiCepat v-if="!hideTabs" v-model="cepat" />
  </div>
</template>

<style>
.kaca {
  background: rgba(255, 255, 255, 0.6);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  backdrop-filter: blur(20px) saturate(180%);
  border: 1px solid rgba(255, 255, 255, 0.7);
  box-shadow: 0 8px 28px rgba(8, 15, 44, 0.18), inset 0 1px 0 rgba(255, 255, 255, 0.9), inset 0 -1px 0 rgba(255, 255, 255, 0.35);
}
.kaca-aktif {
  background: color-mix(in srgb, var(--lime) 14%, rgba(255, 255, 255, 0.7));
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.9), 0 1px 4px rgba(8, 15, 44, 0.08);
}
.kaca > a { color: #4b5563; }
.kaca > a.kaca-aktif { color: var(--lime-text); }
.kaca.kaca-gelap { background: rgba(40, 40, 46, 0.55); border-color: rgba(255, 255, 255, 0.18); box-shadow: 0 8px 28px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.15); }
.kaca.kaca-gelap > a { color: #fff; }
.kaca.kaca-gelap > a.kaca-aktif { background: rgba(255, 255, 255, 0.2); box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.25); }
.tombol-donasi {
  background: linear-gradient(145deg, var(--lime), var(--lime-dark));
  border: 1px solid rgba(255, 255, 255, 0.55);
  box-shadow: 0 8px 24px color-mix(in srgb, var(--lime) 40%, transparent), inset 0 1px 0 rgba(255, 255, 255, 0.45);
}
</style>
