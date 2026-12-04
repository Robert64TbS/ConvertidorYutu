<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import type { OutputFormat } from './api/jobs'
import ConversionPanel from './components/ConversionPanel.vue'
import LinkField from './components/LinkField.vue'
import OptionGroup, { type Option } from './components/OptionGroup.vue'
import StepHeading from './components/StepHeading.vue'
import ThemeToggle from './components/ThemeToggle.vue'
import VideoPreview from './components/VideoPreview.vue'
import { useConversion } from './composables/useConversion'
import { useVideoInfo } from './composables/useVideoInfo'

const text = ref('')
const linkField = ref<InstanceType<typeof LinkField>>()
const { info, url, loading, error: infoError } = useVideoInfo(text)
const conversion = useConversion()

const format = ref<OutputFormat>('mp3')
const quality = ref<string | null>(null)

const formatOptions: Option<OutputFormat>[] = [
  { value: 'mp3', label: 'Solo audio', detail: 'MP3 · para escuchar música', icon: 'music' },
  { value: 'mp4', label: 'Video', detail: 'MP4 · con imagen y sonido', icon: 'video' },
]

const qualityOptions = computed<Option<string>[]>(() => {
  if (!info.value) return []
  const isAudio = format.value === 'mp3'
  const list = isAudio ? info.value.audio_qualities : info.value.video_qualities
  const recommended = isAudio ? info.value.default_audio_quality : info.value.default_video_quality
  return list.map((q) => ({ value: q.id, label: q.label, detail: q.detail, recommended: q.id === recommended }))
})

// Al cambiar de video o formato, marcamos la calidad recomendada
watch([info, format], () => {
  if (!info.value) {
    quality.value = null
    return
  }
  quality.value =
    format.value === 'mp3' ? info.value.default_audio_quality : info.value.default_video_quality
})

// Si cambian el enlace o las opciones, el resultado anterior ya no aplica
watch([text, format, quality], () => {
  if (!conversion.busy.value) conversion.reset()
})

const hasInfo = computed(() => info.value !== null)
const jobActive = computed(() => conversion.job.value !== null || conversion.busy.value)

const blockedReason = computed(() => {
  if (!info.value) return 'Primero pega el enlace de un video en el paso 1.'
  if (info.value.too_long) return 'Este video es demasiado largo para convertirlo.'
  if (format.value === 'mp4' && qualityOptions.value.length === 0)
    return 'Este video no tiene una versión en video disponible. Prueba con “Solo audio”.'
  return null
})

const canConvert = computed(() => blockedReason.value === null && !conversion.busy.value)

const step1 = computed(() => (hasInfo.value ? 'done' : 'active'))
const step2 = computed(() => (!hasInfo.value ? 'pending' : jobActive.value ? 'done' : 'active'))
const step3 = computed(() => {
  if (conversion.job.value?.status === 'finished') return 'done'
  return hasInfo.value ? 'active' : 'pending'
})

function convert() {
  if (url.value && canConvert.value) conversion.start(url.value, format.value, quality.value)
}

function startOver() {
  conversion.reset()
  text.value = ''
  format.value = 'mp3'
  linkField.value?.focus()
}
</script>

<template>
  <div class="flex min-h-screen flex-col">
    <header class="border-b border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900">
      <div class="mx-auto flex max-w-5xl items-center justify-between gap-4 px-4 py-3 sm:px-6">
        <div>
          <h1 class="text-xl font-bold">Convertidor YouTube</h1>
          <p class="text-sm text-slate-600 dark:text-slate-400">Guarda el audio o el video en 3 pasos</p>
        </div>
        <ThemeToggle />
      </div>
    </header>

    <main class="mx-auto flex w-full max-w-5xl flex-1 flex-col gap-6 px-4 py-8 sm:px-6">
      <!-- Paso 1 -->
      <section
        class="flex flex-col gap-4 rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 dark:border-slate-800 dark:bg-slate-900"
      >
        <StepHeading
          :number="1"
          title="Pega tu enlace"
          hint="Copia el enlace del video en YouTube y pégalo aquí."
          :state="step1"
        />
        <LinkField ref="linkField" v-model="text" :disabled="conversion.busy.value" :invalid="!!infoError" />
        <p id="enlace-ayuda" class="text-sm text-slate-600 dark:text-slate-400">
          En YouTube, toca <strong>Compartir</strong> y luego <strong>Copiar enlace</strong>. Después, mantén
          presionado aquí (o usa Ctrl + V) y elige <strong>Pegar</strong>.
        </p>
      </section>

      <div class="grid gap-6 md:grid-cols-[1.15fr_1fr]">
        <!-- Vista previa -->
        <div
          class="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 dark:border-slate-800 dark:bg-slate-900"
        >
          <VideoPreview :info="info" :loading="loading" :error="infoError" />
        </div>

        <!-- Pasos 2 y 3 -->
        <div
          class="flex flex-col gap-6 rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 dark:border-slate-800 dark:bg-slate-900"
        >
          <div class="flex flex-col gap-4">
            <StepHeading
              :number="2"
              title="Elige qué quieres"
              hint="Ya dejamos marcada la opción recomendada."
              :state="step2"
            />
            <OptionGroup
              v-model="format"
              legend="¿Qué quieres guardar?"
              name="formato"
              :options="formatOptions"
              :disabled="!hasInfo || conversion.busy.value"
            />
            <OptionGroup
              v-if="qualityOptions.length"
              v-model="quality"
              legend="Calidad"
              name="calidad"
              :options="qualityOptions"
              :columns="qualityOptions.length === 3 ? 3 : 2"
              :disabled="conversion.busy.value"
            />
            <p v-if="hasInfo && format === 'mp4'" class="text-sm text-slate-600 dark:text-slate-400">
              A mayor calidad, el archivo pesa más y tarda más en descargarse.
            </p>
          </div>

          <hr class="border-slate-200 dark:border-slate-800" />

          <div class="flex flex-col gap-4">
            <StepHeading
              :number="3"
              title="Descarga"
              hint="Toca Convertir y, cuando esté listo, Descargar."
              :state="step3"
            />
            <ConversionPanel
              :job="conversion.job.value"
              :error="conversion.error.value"
              :busy="conversion.busy.value"
              :can-convert="canConvert"
              :blocked-reason="blockedReason"
              @convert="convert"
              @reset="startOver"
            />
          </div>
        </div>
      </div>
    </main>

    <footer class="px-4 py-6 text-center text-sm text-slate-600 dark:text-slate-400">
      Usa esta herramienta solo con videos propios, con licencia libre o con permiso de quien los creó.
    </footer>
  </div>
</template>
