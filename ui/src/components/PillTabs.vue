<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import Icon from './Icon.vue'
import { t, lp, stripLocale } from '../i18n'
import { ambilFitur } from '../composables/useFitur'
const route = useRoute()
// Jalan Kebaikan (halaman sendiri) hanya tampil bila saklarnya dinyalakan di Pengaturan Fitur
const jalan = ref(false)
onMounted(async () => { jalan.value = !!(await ambilFitur()).jalanKebaikan })
const pil = computed(() => [
  { k: 'donasi', n: 'donasi', i: 'heart' },
  { k: 'penyaluran', n: 'penyaluran', i: 'mapPin' },
  { k: 'laporan', n: 'laporan', i: 'history' },
  { k: 'donatur', n: 'teman', i: 'users' },
  ...(jalan.value ? [{ k: 'jalan', n: 'tabJalanKebaikan', i: 'route' }] : []),
])
const aktif = computed(() => {
  if (stripLocale(route.path).startsWith('/jalankebaikan')) return 'jalan'
  return pil.value.some((p) => p.k === route.query.tab) ? route.query.tab : 'donasi'
})
const ke = (k) => (k === 'jalan' ? lp('/jalankebaikan') : k === 'donasi' ? lp('/') : { path: lp('/'), query: { tab: k } })
</script>

<template>
  <div class="pil-latar sticky top-14 z-30">
    <div class="max-w-[480px] mx-auto px-4 py-2.5">
      <div class="flex gap-2">
        <router-link v-for="p in pil" :key="p.k" :to="ke(p.k)" :aria-label="t(`nav.${p.n}`)" :aria-current="aktif === p.k ? 'true' : undefined"
          class="pil h-10 flex items-center justify-center gap-1.5 rounded-full active:scale-[0.97]" :class="aktif === p.k ? 'pil-aktif' : ''">
          <Icon :name="p.i" class="w-[18px] h-[18px] shrink-0 text-[color:var(--lime-text)]" stroke-width="2.2" />
          <span v-if="aktif === p.k" class="text-[13px] leading-none font-bold text-gray-800 whitespace-nowrap">{{ t(`nav.${p.n}`) }}</span>
        </router-link>
      </div>
    </div>
  </div>
</template>

<style scoped>
.pil-latar { background: rgba(245, 246, 248, 0.7); -webkit-backdrop-filter: blur(16px) saturate(180%); backdrop-filter: blur(16px) saturate(180%); }
.pil { flex: 1 1 0; min-width: 0; background: rgba(255, 255, 255, 0.75); border: 1px solid #fff; box-shadow: 0 2px 10px rgba(8, 15, 44, 0.08), inset 0 -1px 0 rgba(8, 15, 44, 0.04); transition: flex-grow 0.25s ease, background-color 0.25s ease, transform 0.15s; }
.pil-aktif { flex-grow: 2.8; background: #e1edf8; border-color: #b9d4ee; }
</style>
