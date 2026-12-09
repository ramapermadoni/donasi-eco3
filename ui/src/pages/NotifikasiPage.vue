<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { t, lp } from '../i18n'
import { auth } from '../auth'
import AppHeader from '../components/AppHeader.vue'
import Icon from '../components/Icon.vue'
import BottomNav from '../components/BottomNav.vue'
import { notif, muatNotif, tandaiBaca, waktuIso } from '../notifStore'
import { timeAgo } from '../utils/time'

const router = useRouter()
const PAGE = 20
const KAT = ['', 'transaksi', 'kabar', 'doa', 'info']
const IKON = { transaksi: 'shoppingBasket', kabar: 'file', doa: 'sparkles', info: 'bell' }
const WARNA = { transaksi: '#16a34a', kabar: '#2563eb', doa: '#9333ea', info: '#6b7280' }
const kat = ref('')
const items = ref([])
const more = ref(false)
const loading = ref(false)
const loaded = ref(false)

async function muat(reset) {
  if (loading.value) return
  loading.value = true
  const start = reset ? 0 : items.value.length
  try {
    const q = new URLSearchParams({ start, limit: PAGE })
    if (kat.value) q.set('kategori', kat.value)
    const r = await fetch('/api/notifications?' + q, { credentials: 'same-origin' })
    const d = await r.json()
    items.value = reset ? d.items || [] : [...items.value, ...(d.items || [])]
    more.value = !!d.has_more
    notif.unread = d.unread || 0
    notif.per = d.per_kategori || {}
  } catch { /* diam */ }
  loading.value = false
  loaded.value = true
}
function pilih(k) { if (k === kat.value) return; kat.value = k; loaded.value = false; muat(true) }
const unreadOf = (k) => (k ? notif.per[k] || 0 : notif.unread)

async function buka(it) {
  if (!it.read) { it.read = true; tandaiBaca({ id: it.id }) }
  if (it.tautan) router.push(lp(it.tautan))
}
async function semua() {
  await tandaiBaca({ kategori: kat.value || undefined })
  items.value.forEach((i) => { i.read = true })
}
function back() { window.history.length > 1 ? router.back() : router.push(lp('/')) }
const kosong = computed(() => loaded.value && !items.value.length)

onMounted(() => { if (auth.user) muat(true); else loaded.value = true })
watch(() => auth.user, (u) => { if (u) muat(true) })
</script>

<template>
  <div class="frame">
    <AppHeader />
    <main class="pb-28 max-w-[480px] mx-auto">
      <div class="flex items-center gap-3 px-4 py-3 sticky top-0 bg-white z-10 border-b border-gray-100">
        <a class="w-8 h-8 flex items-center justify-center rounded-full hover:bg-gray-100" :aria-label="t('notif.back')" :href="lp('/')" @click.prevent="back"><Icon name="chevronLeft" class="w-5 h-5 text-gray-700" /></a>
        <span class="flex-1" style="font-size:15px;font-weight:800;color:#1a1a1a">{{ t('notif.title') }}</span>
        <button v-if="auth.user && unreadOf(kat) > 0" data-t="notif-tandai-semua" class="text-[12px] font-semibold" style="color:var(--lime-text)" @click="semua">{{ t('notif.markAll') }}</button>
      </div>

      <div v-if="!auth.user && loaded" class="px-6 py-16 text-center">
        <Icon name="bell" class="w-10 h-10 mx-auto mb-3 text-gray-200" />
        <p class="text-[13px] text-gray-500 mb-4">{{ t('notif.loginNeed') }}</p>
        <router-link :to="lp('/akun')" class="inline-block px-5 py-2.5 rounded-xl text-[13px] font-bold text-white" style="background:var(--lime-text)">{{ t('notif.login') }}</router-link>
      </div>

      <template v-else-if="auth.user">
        <div class="flex gap-2 overflow-x-auto px-4 pt-3 pb-3 -mb-1" role="tablist" data-t="notif-tab">
          <button v-for="k in KAT" :key="k || 'semua'" role="tab" :aria-selected="kat === k" :data-t="'notif-tab-' + (k || 'semua')"
            class="shrink-0 flex items-center gap-1.5 rounded-full px-3.5 py-1.5 text-[12.5px] font-semibold transition-colors"
            :style="kat === k ? 'background:#1a1a1a;color:#fff' : 'background:#f3f4f6;color:#4b5563'" @click="pilih(k)">
            {{ k ? t('notif.' + k) : t('notif.all') }}
            <span v-if="unreadOf(k) > 0" class="min-w-[16px] h-4 px-1 rounded-full text-[10px] font-bold text-white flex items-center justify-center" style="background:#ff3b30">{{ unreadOf(k) > 99 ? '99+' : unreadOf(k) }}</span>
          </button>
        </div>

        <ul v-if="items.length" class="px-4 pt-1 space-y-2.5" data-t="notif-list">
          <li v-for="it in items" :key="it.id">
            <div class="rounded-2xl p-3.5 flex gap-3 cursor-pointer" :data-t="'notif-item-' + it.kategori" role="button" tabindex="0"
              :style="{ background: it.read ? '#fff' : '#f7fbef', border: '1px solid ' + (it.read ? '#eee' : '#dbeabc') }" @click="buka(it)" @keydown.enter="buka(it)">
              <div class="w-9 h-9 rounded-xl flex items-center justify-center shrink-0" :style="{ background: WARNA[it.kategori] + '1a' }">
                <Icon :name="IKON[it.kategori] || 'bell'" class="w-4 h-4" :style="{ color: WARNA[it.kategori] }" />
              </div>
              <div class="min-w-0 flex-1">
                <div class="flex items-start gap-2">
                  <p class="flex-1 text-[13px] leading-snug text-gray-900" :class="it.read ? 'font-medium' : 'font-bold'">{{ it.judul }}</p>
                  <span v-if="!it.read" class="mt-1.5 w-2 h-2 rounded-full shrink-0" style="background:#ff3b30" aria-hidden="true"></span>
                </div>
                <p v-if="it.isi" class="text-[12px] text-gray-500 leading-snug mt-1 line-clamp-3">{{ it.isi }}</p>
                <div class="flex items-center gap-2 mt-2">
                  <span class="text-[10.5px] text-gray-400">{{ timeAgo(waktuIso(it.waktu)) }}</span>
                  <span v-if="it.aksi_label" data-t="notif-aksi" class="ml-auto text-[11.5px] font-bold px-3 py-1 rounded-full text-white" style="background:var(--lime-text)">{{ it.aksi_label }}</span>
                </div>
              </div>
            </div>
          </li>
        </ul>

        <div v-else-if="kosong" class="px-6 py-16 text-center" data-t="notif-kosong">
          <Icon name="bell" class="w-10 h-10 mx-auto mb-3 text-gray-200" />
          <p class="text-[13px] text-gray-400">{{ kat ? t('notif.emptyKat') : t('notif.empty') }}</p>
        </div>

        <div v-if="more" class="px-4 pt-4">
          <button data-t="notif-muat-lagi" class="w-full py-3 rounded-xl text-[13px] font-bold border border-gray-200 bg-white text-gray-700 disabled:opacity-60" :disabled="loading" @click="muat(false)">{{ t('notif.more') }}</button>
        </div>
      </template>
    </main>
    <BottomNav />
  </div>
</template>
