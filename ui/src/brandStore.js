// Merek tampilan (logo, favicon, nama) mengikuti pengaturan Frappe: GET /api/brand (lihat donasionline.brand di server).
// Belum terbaca/gagal/kosong: logo kata bawaan (/logo-donasi.svg), tanpa nama terpisah.
import { reactive } from 'vue'

export const BAWAAN = '/logo-donasi.svg' // logo kata (lebar)
export const IKON = '/logo-donasi-ikon.svg' // ikon persegi: avatar dan favicon bawaan
export const brand = reactive({ name: 'donasi', logo: '', favicon: '', custom: false, ready: false })

function pasangFavicon(url) {
  if (!url) return
  let el = document.querySelector('link[rel~="icon"]')
  if (!el) { el = document.createElement('link'); el.rel = 'icon'; document.head.appendChild(el) }
  el.removeAttribute('type')
  el.href = url
}

export async function muatBrand() {
  try {
    const r = await fetch('/api/brand', { credentials: 'same-origin' })
    if (r.ok) {
      const d = await r.json()
      brand.name = d.name || brand.name
      brand.logo = d.logo || ''
      brand.favicon = d.favicon || ''
      brand.custom = !!d.logo
      pasangFavicon(brand.favicon)
    }
  } catch { /* tetap bawaan */ }
  brand.ready = true
}
