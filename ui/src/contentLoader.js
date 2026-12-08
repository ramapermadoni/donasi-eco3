// Konten halaman depan dari server (kampanye, banner, mitra, video) bila pemilik sudah membersihkan konten contoh.
// Selama belum (replace=false) atau server tak tersedia, UI memakai berkas statis bawaan di ui/src/data.
// Objek statis diubah di tempat (in place) sebelum aplikasi dipasang, jadi halaman tidak perlu diubah.
import { ref } from 'vue'
import sedekah from './data/sedekah'
import mitra from './data/mitra.json'
import videos from './data/videos.json'
import missions from './data/missions'
import { setCampaignEn } from './campaignText'

// true bila konten contoh sudah dibersihkan: halaman detail membaca dari server, bukan dari berkas statis
export const dariServer = ref(false)

const swap = (arr, next) => { arr.splice(0, arr.length, ...next) }

// Misi Jalan Kebaikan: selalu dari server bila ada (jumlah voucher tersisa harus akurat); kosong/galat = berkas statis
async function muatMisi() {
  try {
    const r = await fetch('/api/baik/missions')
    if (!r.ok) return
    const list = await r.json()
    if (Array.isArray(list) && list.length) swap(missions, list.map((m) => ({ ...m, emoji: m.emoji })))
  } catch { /* tetap statis */ }
}

export async function muatKontenServer() {
  await muatMisi()
  try {
    const r = await fetch('/api/content/bundle')
    if (!r.ok) return false
    const b = await r.json()
    if (!b || !b.replace) return false
    swap(sedekah.banners, b.banners || [])
    swap(sedekah.campaigns, b.campaigns || [])
    for (const k of Object.keys(sedekah.details)) delete sedekah.details[k]
    Object.assign(sedekah.details, b.details || {})
    sedekah.featured = b.featured || {}
    sedekah.terbaru = b.terbaru || []
    sedekah.totalCampaigns = b.totalCampaigns || 0
    setCampaignEn(b.en)
    swap(mitra, b.mitra || [])
    swap(videos, b.videos || [])
    dariServer.value = true
    return true
  } catch { return false } // tanpa server (mode demo): tetap statis
}
