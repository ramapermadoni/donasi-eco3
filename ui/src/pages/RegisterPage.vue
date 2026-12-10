<script setup>
const demoMode = import.meta.env.VITE_REAL_API === '0'
import { ref, reactive, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import Icon from '../components/Icon.vue'
import BrandLogo from '../components/BrandLogo.vue'
import OtpInput from '../components/OtpInput.vue'
import { t, tr, lp, bcp } from '../i18n'
import { pad2 } from '../utils/format'
import { register, sendOtp, verifyOtp } from '../auth'

const router = useRouter()

const months = computed(() => Array.from({ length: 12 }, (_, i) => new Date(2000, i, 1).toLocaleDateString(bcp(), { month: 'long' })))
const years = Array.from({ length: 80 }, (_, i) => new Date().getFullYear() - 10 - i)

const step = ref(3) // 3 data · 4 otp (langkah survei tujuan/sumber dibuang)
const f = reactive({ name: '', whatsapp: '', email: '', day: '', month: '', year: '', city: '', job: '' })
const errs = reactive({})
const apiErr = ref('')
const busy = ref(false)

/* city autocomplete — /wilayah.json is the list from sedekah.id/api/wilayah; swap for your Frappe endpoint */
const cities = ref([])
const cityLoading = ref(false)
const cityOpen = ref(false)
const cityQ = ref('')
const cityBox = ref(null)
const matches = computed(() => cities.value.filter((c) => cityQ.value.length >= 2 && (c.name.toLowerCase().includes(cityQ.value.toLowerCase()) || (c.province || '').toLowerCase().includes(cityQ.value.toLowerCase()))).slice(0, 30))
async function loadCities() {
  if (cities.value.length) return
  cityLoading.value = true
  try { cities.value = await (await fetch('/wilayah.json')).json() } catch { cities.value = [] } finally { cityLoading.value = false }
}
function pickCity(c) { f.city = c.name; cityQ.value = c.name; cityOpen.value = false; errs.city = '' }
const onDoc = (e) => { if (cityBox.value && !cityBox.value.contains(e.target)) cityOpen.value = false }
onMounted(() => document.addEventListener('mousedown', onDoc))
onBeforeUnmount(() => { document.removeEventListener('mousedown', onDoc); clearInterval(tick) })

const birthdate = computed(() => (f.day && f.month && f.year ? `${f.year}-${pad2(f.month)}-${pad2(f.day)}` : ''))
const normPhone = (v) => { const d = v.replace(/\D/g, ''); return d.startsWith('62') ? d : '62' + d.replace(/^0+/, '') }

function back() { step.value === 3 ? router.push(lp('/akun')) : (step.value = 3, apiErr.value = '', code.value = '', otpErr.value = '') }

async function submit() {
  Object.keys(errs).forEach((k) => delete errs[k])
  if (!f.name.trim()) errs.name = t('register.errName')
  if (!f.whatsapp.trim()) errs.whatsapp = t('register.errWhatsappRequired')
  else if (f.whatsapp.replace(/\D/g, '').length < 10) errs.whatsapp = t('register.errWhatsappInvalid')
  if (f.email.trim() && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(f.email)) errs.email = t('register.errEmailInvalid')
  if (!birthdate.value) errs.birthdate = t('register.errBirthdate')
  if (!f.city) errs.city = t('register.errCity')
  if (Object.keys(errs).length) return
  busy.value = true; apiErr.value = ''
  try {
    phone.value = await register({ name: f.name.trim(), phone: normPhone(f.whatsapp), email: f.email || null, birthdate: birthdate.value, city: f.city, job: f.job || null })
    await sendOtp(phone.value, { allowNew: true, skip: true })
    step.value = 4; startTimer()
  } catch (e) { apiErr.value = e.message || t('register.errGeneric') } finally { busy.value = false }
}

/* otp */
const phone = ref('')
const code = ref('')
const otpErr = ref('')
const secs = ref(0)
let tick = null
function startTimer() { secs.value = 60; clearInterval(tick); tick = setInterval(() => { if (--secs.value <= 0) clearInterval(tick) }, 1000) }
async function verify() {
  if (code.value.length !== 6) { otpErr.value = t('register.errOtpLen'); return }
  busy.value = true; otpErr.value = ''
  try { await verifyOtp(phone.value, code.value); router.push(lp('/akun')) } catch (e) { otpErr.value = e.message } finally { busy.value = false }
}
async function resend() { if (secs.value > 0) return; await sendOtp(phone.value, { allowNew: true }); startTimer() }

function next() { step.value === 3 ? submit() : verify() }
onMounted(loadCities)
</script>

<template>
  <div class="desktop-bg" aria-hidden="true"></div>
  <div class="frame">
    <div class="min-h-screen flex flex-col relative overflow-hidden" style="background: linear-gradient(180deg, #f0f6fc 0%, #f0f6fc 30%, #ffffff 70%)">
      <div class="flex-1 flex flex-col items-center justify-center px-4 py-6 relative z-10" style="padding-bottom: 24px">
        <div class="w-full max-w-[400px]">
          <div class="text-center mb-6">
            <div class="flex justify-center mb-5"><BrandLogo besar /></div>
            <h1 style="font-size: 24px; font-weight: 900; color: #1a1a1a; letter-spacing: -0.5px">{{ t('register.topTitle') }}</h1>
            <p style="font-size: 13px; color: #6b7280; margin-top: 6px; line-height: 1.5">{{ step === 3 ? t('register.fillData') : t('register.enterOtp') }}</p>
          </div>

          <div class="bg-white rounded-3xl p-6" style="box-shadow: 0 12px 40px color-mix(in srgb, var(--lime) 15%, transparent), 0 1px 3px rgba(0, 0, 0, 0.04); border: 1px solid #f0f6fc">
            <form v-if="step === 3" class="fields" @submit.prevent="submit">
              <p class="help" style="margin: 0">{{ t('register.requiredNote') }}</p>
              <div><label class="fl">{{ t('register.fullName') }} <span class="req">*</span></label><input class="input" v-model="f.name" autocomplete="name" :placeholder="t('register.fullNamePlaceholder')" /><p v-if="errs.name" class="ak-err">{{ errs.name }}</p></div>
              <div><label class="fl">{{ t('register.whatsapp') }} <span class="req">*</span></label><input class="input" type="tel" inputmode="numeric" autocomplete="tel" v-model="f.whatsapp" :placeholder="t('register.whatsappPlaceholder')" /><p v-if="errs.whatsapp" class="ak-err">{{ errs.whatsapp }}</p></div>
              <div><label class="fl">Email <span class="opt">{{ t('register.emailOptional') }}</span></label><input class="input" type="email" v-model="f.email" :placeholder="t('register.emailPlaceholder')" /><p v-if="errs.email" class="ak-err">{{ errs.email }}</p></div>
              <div>
                <label class="fl">{{ t('register.birthdate') }} <span class="req">*</span></label>
                <div class="ak-dob">
                  <select class="input" :aria-label="t('register.birthDayAria')" v-model="f.day"><option value="">{{ t('register.birthDay') }}</option><option v-for="d in 31" :key="d" :value="d">{{ d }}</option></select>
                  <select class="input" :aria-label="t('register.birthMonthAria')" v-model="f.month"><option value="">{{ t('register.birthMonth') }}</option><option v-for="(m, i) in months" :key="m" :value="i + 1">{{ m }}</option></select>
                  <select class="input" :aria-label="t('register.birthYearAria')" v-model="f.year"><option value="">{{ t('register.birthYear') }}</option><option v-for="y in years" :key="y" :value="y">{{ y }}</option></select>
                </div>
                <p v-if="errs.birthdate" class="ak-err">{{ errs.birthdate }}</p>
              </div>
              <div ref="cityBox" style="position: relative">
                <label class="fl">{{ t('register.city') }} <span class="req">*</span></label>
                <input class="input" v-model="cityQ" :placeholder="cityLoading ? t('register.cityLoading') : t('register.cityPlaceholder')" @focus="cityOpen = true; loadCities()" @input="f.city = ''; cityOpen = true" />
                <div v-if="cityOpen" class="rg-dd">
                  <p v-if="cityQ.length < 2">{{ t('register.cityMinChars') }}</p>
                  <p v-else-if="!matches.length">{{ t('register.cityNotFound') }}</p>
                  <button type="button" v-for="c in matches" :key="c.name + c.province" @click="pickCity(c)">{{ c.name }}<small>{{ c.province }}</small></button>
                </div>
                <p v-if="errs.city" class="ak-err">{{ errs.city }}</p>
              </div>
              <div><label class="fl">{{ t('register.job') }} <span class="opt">{{ t('register.emailOptional') }}</span></label><input class="input" v-model="f.job" :placeholder="t('register.jobPlaceholder')" /></div>
              <div v-if="apiErr" class="bg-red-50 border border-red-200 rounded-xl px-4 py-3"><p style="font-size: 13px; color: #dc2626; text-align: center; margin: 0">{{ apiErr }}</p></div>
              <button type="submit" :disabled="busy" class="w-full py-3.5 rounded-2xl text-[#fff] font-bold transition-all disabled:opacity-50 disabled:cursor-not-allowed active:scale-[0.98]" style="background: linear-gradient(135deg, var(--lime) 0%, var(--lime-dark) 100%); font-size: 15px">{{ busy ? t('register.processing') : t('register.registerNow') }}</button>
            </form>

            <form v-else class="space-y-4" @submit.prevent="verify">
              <p class="ak-sent" style="text-align: center" v-html="tr('register.otpSentTo', { phone }).replace('<br>', ' ')"></p>
              <OtpInput v-model="code" @complete="verify" />
              <p class="help" style="text-align: center">{{ t('akun.cwVerifiedHint') }}<template v-if="demoMode"> · demo: isi 6 angka apa saja</template></p>
              <div v-if="otpErr" class="bg-red-50 border border-red-200 rounded-xl px-4 py-3"><p style="font-size: 13px; color: #dc2626; text-align: center; margin: 0">{{ otpErr }}</p></div>
              <button type="submit" :disabled="busy" class="w-full py-3.5 rounded-2xl text-[#fff] font-bold transition-all disabled:opacity-50 disabled:cursor-not-allowed active:scale-[0.98]" style="background: linear-gradient(135deg, var(--lime) 0%, var(--lime-dark) 100%); font-size: 15px">{{ busy ? t('register.verifying') : t('register.verifyEnter') }}</button>
              <button type="button" class="ak-link" :disabled="secs > 0" @click="resend">{{ secs > 0 ? t('register.resendIn', { secs }) : t('register.resendOtp') }}</button>
            </form>

            <p class="text-center" style="font-size: 13px; color: #6b7280; margin-top: 20px">
              <template v-if="step === 3">{{ t('akun.alreadyMember') }} <router-link :to="lp('/akun')" class="font-bold hover:underline" style="color: var(--lime-text)">{{ t('akun.signIn') }}</router-link></template>
              <button v-else type="button" class="font-bold hover:underline" style="color: var(--lime-text)" @click="back">{{ t('register.back') }}</button>
            </p>
          </div>

          <div class="mt-5 text-center"><router-link :to="lp('/')" class="hover:underline" style="font-size: 13px; color: #6b7280">{{ t('akun.browseGuest').replace(' →', '') }} <span style="font-family: Arial, Helvetica, sans-serif">→</span></router-link></div>
        </div>
      </div>
    </div>
  </div>
</template>

