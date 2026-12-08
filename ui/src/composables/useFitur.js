// Saklar Pengaturan Fitur dari server. Belum terbaca atau gagal: semua mati (sama dengan bawaan server).
export async function ambilFitur() {
  try {
    const r = await fetch('/api/fitur')
    if (r.ok) return await r.json()
  } catch { /* abaikan */ }
  return {}
}
