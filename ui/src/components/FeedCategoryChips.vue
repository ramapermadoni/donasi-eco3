<script setup>
// Baris chip kategori (geser horizontal). Dipakai PenyaluranPage dan BeritaPage; pembungkus (batang progres / margin) tetap di halaman.
defineProps({ meta: { type: Object, required: true }, allLabel: String })
const category = defineModel({ type: String })
</script>

<template>
  <div class="flex gap-2 overflow-x-auto px-4 pb-4 -mb-3" style="scrollbar-width: none; -ms-overflow-style: none">
    <button v-for="c in meta.categories" :key="c" class="flex-shrink-0 px-4 py-1.5 rounded-full border transition-all"
      :style="{ fontSize: '12px', fontWeight: category === c ? 700 : 500, background: category === c ? 'var(--lime)' : 'white', color: category === c ? 'white' : '#374151', borderColor: category === c ? 'var(--lime)' : '#e5e7eb', boxShadow: category === c ? '0 2px 8px color-mix(in srgb, var(--lime) 30%, transparent)' : 'none' }"
      @click="category = c">{{ c === 'Semua' ? allLabel : meta.categoryLabels[c] ?? c }}</button>
  </div>
</template>
