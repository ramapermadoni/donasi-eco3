// Dialog pesan global (pengganti alert bawaan browser). Pakai: await tampilkanPesan({ judul, pesan, tipe: 'galat' | 'info' | 'peringatan', tombol })
import { ref } from 'vue'

export const dialogAktif = ref(null)
let selesai = null

export function tampilkanPesan({ judul = '', pesan = '', tipe = 'info', tombol = '' } = {}) {
  return new Promise((resolve) => {
    selesai?.()
    selesai = resolve
    dialogAktif.value = { judul, pesan, tipe, tombol }
  })
}

export function tutupPesan() {
  dialogAktif.value = null
  const f = selesai
  selesai = null
  f?.()
}
