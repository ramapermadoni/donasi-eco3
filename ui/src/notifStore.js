// Status notifikasi donor bersama (lonceng + halaman /notifikasi). Sumber: GET /api/notifications (DocType Notifikasi Donor).
import { reactive } from 'vue'

export const notif = reactive({ unread: 0, per: {}, items: [], ready: false })

// Waktu server "2026-12-09 12:00:00.123456" (tanpa zona) -> ISO agar terbaca di semua peramban.
export const waktuIso = (s) => String(s || '').replace(' ', 'T')

export async function muatNotif(limit = 5) {
  try {
    const r = await fetch(`/api/notifications?limit=${limit}`, { credentials: 'same-origin' })
    const d = await r.json()
    notif.unread = d.unread || 0
    notif.per = d.per_kategori || {}
    notif.items = d.items || []
  } catch { /* diam */ }
  notif.ready = true
}

// Tandai dibaca: satu (id), satu kategori, atau semua (tanpa argumen). Memperbarui hitungan lokal lebih dulu (optimistis).
export async function tandaiBaca({ id, kategori } = {}) {
  for (const it of notif.items) {
    if (!it.read && (id ? it.id === id : !kategori || it.kategori === kategori)) {
      it.read = true
      notif.unread = Math.max(0, notif.unread - 1)
      if (notif.per[it.kategori]) notif.per[it.kategori] = Math.max(0, notif.per[it.kategori] - 1)
    }
  }
  try {
    await fetch('/api/notifications', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ id, kategori }) })
  } catch { /* diam */ }
}
