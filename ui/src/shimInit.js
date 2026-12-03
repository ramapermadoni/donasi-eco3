// HARUS diimpor paling awal di main.js. Modul lain (mis. auth.js memanggil loadMe() saat dimuat) sudah memakai fetch
// ketika dievaluasi; bila shim dipasang belakangan, panggilan itu lolos ke /api/... lama (404), sesi tampak keluar,
// token CSRF tak tersimpan, lalu POST berikutnya ditolak Frappe dengan "Invalid Request".
import { installApiShim } from './apiShim'

if (import.meta.env.VITE_REAL_API !== '0') installApiShim()
