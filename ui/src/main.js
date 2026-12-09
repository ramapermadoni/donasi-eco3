import './shimInit' // pertama: pasang adaptor API sebelum modul lain memanggil fetch
import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import './style.css'
import { tangkapPenanda } from './donate'

import { muatKontenServer } from './contentLoader'
import { muatBrand } from './brandStore'

tangkapPenanda()

// konten dari server (bila contoh sudah dibersihkan) harus siap sebelum halaman dibuat
const siap = import.meta.env.VITE_REAL_API !== '0' ? muatKontenServer() : Promise.resolve(false)
if (import.meta.env.VITE_REAL_API !== '0') muatBrand() // logo/favicon/nama mengikuti Frappe; tak menahan tampilan awal
siap.finally(() => createApp(App).use(router).mount('#app'))

// iPhone/iPad memperbesar layar saat kotak isian berhuruf < 16px diketuk; batasi skala (cubit-zoom iOS tetap bisa).
if (/iPhone|iPad|iPod/.test(navigator.userAgent)) document.querySelector('meta[name="viewport"]')?.setAttribute('content', 'width=device-width, initial-scale=1, maximum-scale=1')
