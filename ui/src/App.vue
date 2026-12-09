<template>
  <div class="desktop-bg" aria-hidden="true"></div>
  <router-view />
  <PesanDialog />
</template>

<script setup>
import PesanDialog from './components/PesanDialog.vue'
</script>
