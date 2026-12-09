// Daftar metode pembayaran dari server (sesuai penyedia yang aktif: Xendit/Pivot menyembunyikan metode yang tak didukung).
// Cadangan sebelum server menjawab / bila gagal: data/payment.json.
import { ref, onMounted } from 'vue'
import payment from '../data/payment.json'

let janji = null // satu permintaan dipakai bersama; dibuang bila gagal supaya bisa dicoba lagi
const muat = () => (janji ||= fetch('/api/payment/methods').then((r) => r.json()).then((j) => j.methods || []).catch(() => { janji = null; return [] }))

export function useMetode() {
  const daftar = ref(payment)
  onMounted(async () => { const m = await muat(); if (m.length) daftar.value = m })
  return daftar
}
