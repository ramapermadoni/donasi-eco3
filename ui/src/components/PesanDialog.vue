<script setup>
import { watch, onBeforeUnmount } from 'vue'
import Icon from './Icon.vue'
import { dialogAktif, tutupPesan } from '../dialog'
import { isEn } from '../i18n'

const WARNA = { galat: ['#fef2f2', '#dc2626'], peringatan: ['#fffbeb', '#d97706'], info: ['#f0f6fc', '#005399'] }
const IKON = { galat: 'alertCircle', peringatan: 'alertCircle', info: 'check' }
const onKey = (e) => { if (e.key === 'Escape' || e.key === 'Enter') tutupPesan() }
watch(dialogAktif, (v) => { if (v) window.addEventListener('keydown', onKey); else window.removeEventListener('keydown', onKey) })
onBeforeUnmount(() => window.removeEventListener('keydown', onKey))
</script>

<template>
  <Teleport to="body">
    <Transition name="pesan">
      <div v-if="dialogAktif" class="pesan-fond fixed inset-0 flex items-center justify-center px-6" style="z-index: 100; background: rgba(8, 15, 44, 0.5)" role="alertdialog" aria-modal="true" :aria-label="dialogAktif.judul" @click="tutupPesan">
        <div class="pesan-kartu w-full max-w-[340px] bg-white rounded-3xl px-6 pt-7 pb-5 text-center" style="box-shadow: 0 20px 60px rgba(8, 15, 44, 0.35)" @click.stop>
          <div class="w-14 h-14 rounded-full flex items-center justify-center mx-auto mb-4" :style="{ background: WARNA[dialogAktif.tipe]?.[0] }">
            <Icon :name="IKON[dialogAktif.tipe] || 'check'" class="w-7 h-7" :style="{ color: WARNA[dialogAktif.tipe]?.[1] }" />
          </div>
          <p v-if="dialogAktif.judul" class="text-[17px] font-extrabold text-gray-900 leading-tight">{{ dialogAktif.judul }}</p>
          <p class="text-[13.5px] text-gray-500 leading-relaxed mt-2" style="white-space: pre-line">{{ dialogAktif.pesan }}</p>
          <button type="button" class="mt-5 w-full py-3.5 rounded-2xl font-bold text-[14px] text-white transition-all active:scale-[0.98]" style="background: linear-gradient(135deg, var(--lime) 0%, var(--lime-dark) 100%)" @click="tutupPesan">{{ dialogAktif.tombol || (isEn ? 'Got it' : 'Mengerti') }}</button>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style>
.pesan-enter-active, .pesan-leave-active { transition: opacity 0.2s ease; }
.pesan-enter-from, .pesan-leave-to { opacity: 0; }
.pesan-enter-active .pesan-kartu { animation: pesan-naik 0.28s cubic-bezier(0.34, 1.4, 0.64, 1); }
@keyframes pesan-naik { from { transform: translateY(16px) scale(0.96); } to { transform: none; } }
@media (prefers-reduced-motion: reduce) { .pesan-enter-active .pesan-kartu { animation: none; } }
</style>
