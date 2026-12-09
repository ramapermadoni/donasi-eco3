// Pembantu halaman bernomor untuk tab Beranda (Donatur, Laporan, Penyaluran).
import { ref, watch, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'

/** Nomor halaman disimpan di alamat (?hal=2): refresh, tombol kembali, dan tautan bagikan tetap benar.
 *  Hanya bereaksi bila tab ini yang aktif. `onChange` dipanggil saat nomor berubah karena alamat. */
export function useHalaman({ tab, pages, kartu, onChange }) {
  const route = useRoute()
  const router = useRouter()
  const dariAlamat = () => Math.max(1, parseInt(route.query.hal, 10) || 1)
  const halaman = ref(dariAlamat())
  const bersih = (n) => { const q = { ...route.query }; if (n > 1) q.hal = String(n); else delete q.hal; return q }
  function go(n) {
    const tujuan = Math.min(Math.max(Math.round(n), 1), pages.value)
    if (tujuan !== halaman.value) router.push({ path: route.path, query: bersih(tujuan) })
  }
  /** Ubah nomor tanpa menambah riwayat (mis. filter berubah -> kembali ke halaman 1). */
  function setLokal(n) {
    halaman.value = n
    if (dariAlamat() !== n) router.replace({ path: route.path, query: bersih(n) })
  }
  watch(() => [route.query.tab, route.query.hal], () => {
    if (route.query.tab !== tab) return
    const n = dariAlamat()
    if (n === halaman.value) return
    halaman.value = n
    // gulir ke atas daftar sejak awal, bukan menunggu data (menghindari lompatan saat isi berubah)
    kartu?.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
    onChange?.()
  })
  return { halaman, go, setLokal }
}

/** Tinggi kartu berubah mulus dari yang lama ke yang baru setiap `sumber` (daftar isi) diganti,
 *  supaya bilah halaman di bawahnya tidak melompat. Pemuatan pertama (dari kosong) tidak dianimasikan. */
export function useAnimasiTinggi(kartu, isi, sumber) {
  watch(sumber, async (baru, lama) => {
    const el = kartu.value, dalam = isi.value
    if (!el || !dalam || !lama?.length) return
    const h0 = el.offsetHeight
    await nextTick()
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
    const h1 = dalam.offsetHeight
    if (!h0 || Math.abs(h1 - h0) < 2) return
    el.style.height = h0 + 'px'
    el.getBoundingClientRect() // paksa hitung ulang agar transisi mulai dari h0
    el.style.transition = 'height 0.46s cubic-bezier(0.4, 0, 0.2, 1)'
    el.style.height = h1 + 'px'
    const beres = () => { el.style.height = ''; el.style.transition = ''; el.removeEventListener('transitionend', usai) }
    // transitionend dari anak (mis. efek redup isi) ikut menggelembung ke sini: hanya hitung milik kartu sendiri
    const usai = (e) => { if (e.target === el && e.propertyName === 'height') beres() }
    el.addEventListener('transitionend', usai)
    setTimeout(beres, 700)
  }, { flush: 'pre' })
}
