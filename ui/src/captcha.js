// Cloudflare Turnstile (anti-bot untuk tamu). Widget hanya tampil bila Cloudflare meminta interaksi; selain itu tak terlihat.
// Site key diambil dari server (captcha.config); secret key hanya ada di server.
let scriptP = null

function loadScript() {
  if (window.turnstile) return Promise.resolve()
  if (!scriptP) {
    scriptP = new Promise((resolve, reject) => {
      const s = document.createElement('script')
      s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit'
      s.async = true
      s.onload = () => resolve()
      s.onerror = () => { scriptP = null; reject(new Error('Verifikasi keamanan tidak dapat dimuat. Periksa koneksi lalu coba lagi.')) }
      document.head.appendChild(s)
    })
  }
  return scriptP
}

// Mengembalikan token sekali-pakai untuk satu permintaan tulis.
export async function solveCaptcha(siteKey) {
  await loadScript()
  return new Promise((resolve, reject) => {
    const box = document.createElement('div')
    box.style.cssText = 'position:fixed;left:50%;bottom:16px;transform:translateX(-50%);z-index:99998'
    document.body.appendChild(box)
    let done = false
    const finish = (fn, v) => {
      if (done) return
      done = true
      clearTimeout(timer)
      try { window.turnstile.remove(id) } catch { /* abaikan */ }
      box.remove()
      fn(v)
    }
    const timer = setTimeout(() => finish(reject, new Error('Verifikasi keamanan kedaluwarsa. Coba lagi.')), 60000)
    const id = window.turnstile.render(box, {
      sitekey: siteKey,
      appearance: 'interaction-only',
      callback: (t) => finish(resolve, t),
      'error-callback': () => finish(reject, new Error('Verifikasi keamanan gagal. Muat ulang halaman lalu coba lagi.')),
      'timeout-callback': () => finish(reject, new Error('Verifikasi keamanan kedaluwarsa. Coba lagi.')),
    })
  })
}
