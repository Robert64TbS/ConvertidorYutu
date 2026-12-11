<script setup lang="ts">
import '@fontsource/vt323'
import { CircleAlert, Disc3, Download, Link, Music, Play, RotateCcw, Scissors, Video, X } from 'lucide-vue-next'
import { computed, ref } from 'vue'
import { fileUrl } from '../api/jobs'
import LcdDisplay from '../components/retro/LcdDisplay.vue'
import RetroClipPlayer from '../components/retro/RetroClipPlayer.vue'
import RetroOptionList from '../components/retro/RetroOptionList.vue'
import RetroStep from '../components/retro/RetroStep.vue'
import RetroWindow from '../components/retro/RetroWindow.vue'
import SkinSwitch from '../components/SkinSwitch.vue'
import { FORMAT_OPTIONS, PART_OPTIONS, useConverterState } from '../composables/useConverter'
import { formatDuration } from '../utils/youtube'

const c = useConverterState()
const input = ref<HTMLInputElement>()

const formatOptions = FORMAT_OPTIONS.map((o) => ({
  ...o,
  detail: o.value.toUpperCase(),
  icon: o.value === 'mp3' ? Music : Video,
}))

const format = computed({
  get: () => c.format as string | null,
  set: (v) => {
    if (v === 'mp3' || v === 'mp4') c.format = v
  },
})

const partOptions = PART_OPTIONS.map((o) => ({
  ...o,
  detail: undefined,
  icon: o.value === 'todo' ? Video : Scissors,
}))

const part = computed({
  get: () => c.part as string | null,
  set: (v) => {
    if (v === 'todo' || v === 'parte') c.part = v
  },
})

const durationText = computed(() => formatDuration(c.info?.duration ?? null))

const href = computed(() => (c.job ? fileUrl(c.job) : null))
const alertText = computed(() => {
  if (c.loading || c.busy) return null
  return c.jobError ?? (c.job?.status === 'failed' ? c.job.error : null) ?? c.infoError
})

function clear() {
  c.text = ''
  input.value?.focus()
}

function startOver() {
  c.startOver()
  input.value?.focus()
}
</script>

<template>
  <div class="retro-page min-h-screen px-3 py-6 text-[#e6ecf5] sm:py-10">
    <div class="mx-auto flex max-w-4xl flex-col gap-5">
      <!-- Ventana principal: pantalla y enlace -->
      <RetroWindow title="Convertidor YouTube" labelledby="ventana-principal">
        <template #actions>
          <SkinSwitch variant="retro" />
        </template>

        <div class="grid gap-3 sm:grid-cols-[11rem_1fr]">
          <!-- "Portada": miniatura del video -->
          <div class="retro-inset flex aspect-video items-center justify-center overflow-hidden sm:aspect-square">
            <img
              v-if="c.info?.thumbnail"
              :src="c.info.thumbnail"
              alt=""
              referrerpolicy="no-referrer"
              class="size-full object-cover"
            />
            <Disc3
              v-else
              class="size-16 text-[#2f7a49]"
              :class="{ 'animate-spin': c.loading }"
              :stroke-width="1.5"
            />
          </div>
          <LcdDisplay />
        </div>

        <!-- Paso 1 -->
        <RetroStep
          :number="1"
          title="Pega tu enlace"
          hint="Copia el enlace del video en YouTube y pégalo aquí."
          :state="c.steps[0]"
        />
        <div class="relative">
          <label for="enlace-retro" class="sr-only">Enlace del video de YouTube</label>
          <Link class="pointer-events-none absolute top-1/2 left-3 size-5 -translate-y-1/2 text-[#2f7a49]" />
          <input
            id="enlace-retro"
            ref="input"
            v-model="c.text"
            type="text"
            inputmode="url"
            autocomplete="off"
            autocapitalize="off"
            spellcheck="false"
            placeholder="https://www.youtube.com/watch?v=..."
            :disabled="c.busy"
            :aria-invalid="!!c.infoError || undefined"
            aria-describedby="enlace-retro-ayuda"
            class="retro-inset lcd-text h-14 w-full pr-14 pl-11 font-lcd text-2xl outline-none placeholder:text-[#2f7a49] focus-visible:ring-2 focus-visible:ring-[#ffd84a] focus-visible:ring-offset-0 disabled:opacity-60"
          />
          <button
            v-if="c.text && !c.busy"
            type="button"
            class="retro-btn absolute top-1/2 right-2 size-10 -translate-y-1/2"
            aria-label="Borrar enlace"
            title="Borrar enlace"
            @click="clear"
          >
            <X class="size-5" />
          </button>
        </div>
        <p id="enlace-retro-ayuda" class="text-[0.95rem] text-[#c3cddb]">
          En YouTube, toca <strong class="text-white">Compartir</strong> y luego
          <strong class="text-white">Copiar enlace</strong>. Después, mantén presionado aquí (o usa Ctrl + V) y elige
          <strong class="text-white">Pegar</strong>.
        </p>

        <div
          v-if="alertText"
          role="alert"
          class="flex gap-3 border-2 border-[#7a2a2a] bg-[#2a0f12] p-3 text-[#ffc9c2]"
        >
          <CircleAlert class="mt-0.5 size-5 shrink-0" />
          <p>{{ alertText }}</p>
        </div>
        <div
          v-else-if="c.info?.too_long"
          role="alert"
          class="flex gap-3 border-2 border-[#7a5a1f] bg-[#2a200c] p-3 text-[#ffe2a8]"
        >
          <CircleAlert class="mt-0.5 size-5 shrink-0" />
          <p>
            Este video es muy largo para convertirlo completo: el máximo es {{ c.maxMinutes }} minutos. Ya marcamos
            <strong class="text-white">Solo una parte</strong> en la lista de opciones para que elijas el tramo.
          </p>
        </div>

      </RetroWindow>

      <!-- Lista: formato y calidad -->
      <RetroWindow title="Lista de opciones" labelledby="ventana-opciones">
        <RetroStep
          :number="2"
          title="Elige qué quieres"
          hint="Ya dejamos marcada la opción recomendada."
          :state="c.steps[1]"
        />
        <div class="grid gap-4 sm:grid-cols-2">
          <RetroOptionList
            id="formato-retro"
            v-model="format"
            label="¿Qué quieres guardar?"
            :options="formatOptions"
            :disabled="!c.hasInfo || c.busy"
          />
          <RetroOptionList
            id="calidad-retro"
            v-model="c.quality"
            label="Calidad"
            :options="c.qualityOptions"
            :disabled="c.busy"
            empty-text="Pega un enlace para ver las calidades"
          />
        </div>
        <p v-if="c.hasInfo && c.format === 'mp4'" class="text-[0.95rem] text-[#c3cddb]">
          A mayor calidad, el archivo pesa más y tarda más en descargarse.
        </p>

        <!-- Recorte: todo el video o solo una parte -->
        <div class="grid gap-4 sm:grid-cols-2">
          <RetroOptionList
            id="parte-retro"
            v-model="part"
            label="¿Qué parte quieres?"
            :options="partOptions"
            :disabled="!c.hasInfo || c.busy"
          />
          <div v-if="c.hasInfo && c.part === 'parte'" class="flex flex-col gap-2">
            <div class="grid grid-cols-2 gap-2">
              <label class="flex flex-col gap-2">
                <span class="font-lcd text-xl tracking-wide text-[#c3cddb] uppercase">Desde</span>
                <input
                  v-model="c.startText"
                  type="text"
                  inputmode="decimal"
                  autocomplete="off"
                  placeholder="0:00"
                  :disabled="c.busy"
                  :aria-invalid="!!c.clipError || undefined"
                  aria-describedby="recorte-retro-ayuda recorte-retro-estado"
                  class="retro-inset lcd-text h-14 w-full px-3 font-lcd text-3xl tabular-nums outline-none placeholder:text-[#2f7a49] focus-visible:ring-2 focus-visible:ring-[#ffd84a] disabled:opacity-60"
                />
              </label>
              <label class="flex flex-col gap-2">
                <span class="font-lcd text-xl tracking-wide text-[#c3cddb] uppercase">Hasta</span>
                <input
                  v-model="c.endText"
                  type="text"
                  inputmode="decimal"
                  autocomplete="off"
                  :placeholder="durationText || '3:30'"
                  :disabled="c.busy"
                  :aria-invalid="!!c.clipError || undefined"
                  aria-describedby="recorte-retro-ayuda recorte-retro-estado"
                  class="retro-inset lcd-text h-14 w-full px-3 font-lcd text-3xl tabular-nums outline-none placeholder:text-[#2f7a49] focus-visible:ring-2 focus-visible:ring-[#ffd84a] disabled:opacity-60"
                />
              </label>
            </div>
            <p id="recorte-retro-ayuda" class="text-[0.95rem] text-[#c3cddb]">
              Escribe minutos y segundos, por ejemplo <strong class="text-white">1:30</strong>.
              <template v-if="durationText">El video dura {{ durationText }}.</template>
              <template v-if="c.info?.too_long"> Puedes guardar hasta {{ c.maxMinutes }} minutos.</template>
            </p>
            <div id="recorte-retro-estado" aria-live="polite">
              <p v-if="c.clipError" class="flex gap-2 border-2 border-[#7a2a2a] bg-[#2a0f12] p-2 text-[#ffc9c2]">
                <CircleAlert class="mt-0.5 size-5 shrink-0" />
                {{ c.clipError }}
              </p>
              <p v-else-if="c.clip" class="font-lcd text-2xl text-[#3dff7a]">Tu parte dura {{ c.clipLengthText }}</p>
            </div>
          </div>
        </div>
        <RetroClipPlayer v-if="c.hasInfo && c.part === 'parte'" />
      </RetroWindow>

      <!-- Controles: convertir y descargar -->
      <RetroWindow title="Controles" labelledby="ventana-controles">
        <!-- Paso 3: controles -->
        <RetroStep
          :number="3"
          title="Descarga"
          hint="Toca Convertir y, cuando esté listo, Descargar."
          :state="c.steps[2]"
        />
        <div class="flex flex-wrap gap-2">
          <button
            v-if="!c.finished"
            type="button"
            class="retro-btn retro-btn-primary h-14 min-w-44 flex-1 px-5 font-lcd text-3xl tracking-wide uppercase sm:flex-none"
            :disabled="!c.canConvert"
            @click="c.convert"
          >
            <Play class="size-6" :fill="c.canConvert ? 'currentColor' : 'none'" />
            {{ c.job?.status === 'failed' || c.jobError ? 'Reintentar' : 'Convertir' }}
          </button>
          <a
            v-if="c.finished && href"
            :href="href"
            download
            class="retro-btn retro-btn-primary h-14 min-w-44 flex-1 px-5 font-lcd text-3xl tracking-wide uppercase sm:flex-none"
          >
            <Download class="size-6" />
            Descargar
          </a>
          <button
            v-else
            type="button"
            class="retro-btn h-14 min-w-44 flex-1 px-5 font-lcd text-3xl tracking-wide uppercase sm:flex-none"
            disabled
          >
            <Download class="size-6" />
            Descargar
          </button>
          <button
            v-if="c.finished"
            type="button"
            class="retro-btn h-14 flex-1 px-5 font-lcd text-2xl tracking-wide uppercase sm:flex-none"
            @click="startOver"
          >
            <RotateCcw class="size-5" />
            Otro video
          </button>
        </div>
        <p v-if="c.finished" class="text-[0.95rem] text-[#c3cddb]">
          Se guardará en tu carpeta de <strong class="text-white">Descargas</strong>. El archivo estará disponible por
          30 minutos.
        </p>
        <p v-else-if="c.busy" class="text-[0.95rem] text-[#c3cddb]">Puede tardar un minuto. No cierres esta página.</p>
        <p v-else-if="c.blockedReason" class="text-[0.95rem] text-[#c3cddb]">{{ c.blockedReason }}</p>
      </RetroWindow>

      <p class="text-center text-sm text-[#9aa6b8]">
        Usa esta herramienta solo con videos propios, con licencia libre o con permiso de quien los creó.
      </p>
    </div>
  </div>
</template>
