<script setup>
// Kartu judul biru bergaya kaca, dipakai tab Donatur dan Laporan agar seragam.
import Icon from './Icon.vue'
defineProps({ ikon: String, label: String, angka: [String, Number], keterangan: String })
</script>

<template>
  <div class="px-4 pt-3">
    <div class="hero relative overflow-hidden rounded-3xl p-5 text-white">
      <div class="absolute -top-10 -right-8 w-40 h-40 rounded-full bg-sky-300/40 blur-2xl"></div>
      <div class="absolute -bottom-12 -left-8 w-36 h-36 rounded-full bg-indigo-400/40 blur-2xl"></div>
      <div class="relative">
        <span class="inline-flex items-center gap-1.5 rounded-full bg-white/15 border border-white/25 px-3 py-1 text-[11px] font-bold"><Icon :name="ikon" class="w-3.5 h-3.5" />{{ label }}</span>
        <div class="mt-3 flex items-end justify-between gap-3">
          <div class="min-w-0">
            <p class="text-[44px] leading-none font-extrabold tracking-tight">{{ angka }}</p>
            <p class="mt-1.5 text-[13px] text-white/80">{{ keterangan }}</p>
          </div>
          <slot />
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.hero { background: linear-gradient(135deg, var(--lime) 0%, var(--lime-dark) 100%); box-shadow: 0 10px 30px color-mix(in srgb, var(--lime) 30%, transparent), inset 0 1px 0 rgba(255, 255, 255, 0.3); }
</style>
