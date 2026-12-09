<script setup>
// Logo + nama sesuai pengaturan Frappe. Tanpa logo kustom: logo kata bawaan (sudah memuat tulisan "donasi").
// inverse = putih (di atas latar gelap/berwarna); besar = versi halaman masuk/daftar.
import { brand, BAWAAN } from '../brandStore'
defineProps({ inverse: Boolean, besar: Boolean })
</script>

<template>
  <span class="inline-flex items-center gap-2 min-w-0" data-t="brand">
    <template v-if="brand.custom">
      <img :src="brand.logo" :alt="brand.name" class="object-contain flex-shrink-0 rounded-lg" :class="besar ? 'h-11 max-w-[140px]' : 'h-7 max-w-[96px]'" :style="inverse ? 'filter: brightness(0) invert(1)' : ''" />
      <span class="font-extrabold truncate" :class="besar ? 'text-[22px]' : 'text-[16px]'" :style="{ color: inverse ? '#fff' : '#005399' }">{{ brand.name }}</span>
    </template>
    <img v-else :src="BAWAAN" :alt="brand.name" :width="besar ? 285 : 171" :height="besar ? 60 : 36" :class="besar ? 'h-11 w-auto' : 'h-7 w-auto'" :style="inverse ? 'filter: brightness(0) invert(1)' : 'color: transparent'" />
  </span>
</template>
