// Aset dari situs asal (contoh) tidak boleh tampil sebagai milik lembaga: video/gambar yang di-hotlink dari domain ini disaring.
const ASING = /(^|\.)(sedekah\.id|dtpeduli\.(org|id|com)|dtp\.id)$/i

export function milikSendiri(url) {
  if (!url) return false
  try { return !ASING.test(new URL(url, location.origin).hostname) } catch { return false }
}
