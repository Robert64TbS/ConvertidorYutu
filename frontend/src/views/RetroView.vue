<script setup lang="ts">
import '@fontsource/vt323'
import {
  AudioLines,
  CircleAlert,
  ClipboardPaste,
  Clock,
  Disc3,
  Download,
  History,
  Link,
  ListMusic,
  ListVideo,
  Music,
  Play,
  RotateCcw,
  Scissors,
  Sparkles,
  Upload,
  Video,
  WifiOff,
  X,
} from 'lucide-vue-next'
import { computed, nextTick, ref } from 'vue'
import type { OutputFormat } from '../api/jobs'
import MobileActionBar from '../components/MobileActionBar.vue'
import LcdDisplay from '../components/retro/LcdDisplay.vue'
import RetroBatch from '../components/retro/RetroBatch.vue'
import RetroClipPlayer from '../components/retro/RetroClipPlayer.vue'
import RetroOptionList from '../components/retro/RetroOptionList.vue'
import RetroPlaylist from '../components/retro/RetroPlaylist.vue'
import RetroStep from '../components/retro/RetroStep.vue'
import RetroSwitch from '../components/retro/RetroSwitch.vue'
import RetroWindow from '../components/retro/RetroWindow.vue'
import SkinSwitch from '../components/SkinSwitch.vue'
import { ACCEPTED_FILES } from '../composables/useLocalFile'
import { FORMAT_OPTIONS, type PartChoice, useConverterState } from '../composables/useConverter'
import { formatClock, formatDuration } from '../utils/youtube'

const c = useConverterState()
const input = ref<HTMLInputElement>()
const fileInput = ref<HTMLInputElement>()

const FORMAT_ICONS = { mp3: Music, m4a: AudioLines, mp4: Video }
const formatOptions = FORMAT_OPTIONS.map((o) => ({
  ...o,
  detail: o.badge ? `${o.value.toUpperCase()} · ${o.badge}` : o.value.toUpperCase(),
  icon: FORMAT_ICONS[o.value],
}))

const format = computed({
  get: () => c.format as string | null,
  set: (v) => {
    if (v === 'mp3' || v === 'm4a' || v === 'mp4') c.format = v as OutputFormat
  },
})

const PART_ICONS = { todo: Video, capitulo: ListMusic, parte: Scissors }
const partOptions = computed(() =>
  c.partOptions.map((o) => ({ ...o, detail: undefined, icon: PART_ICONS[o.value] })),
)

const part = computed({
  get: () => c.part as string | null,
  set: (v) => {
    if (v === 'todo' || v === 'capitulo' || v === 'parte') c.part = v as PartChoice
  },
})

// Capítulos como lista de la "minicomponente": cada fila es un capítulo
const chapterOptions = computed(() =>
  c.chapters.map((ch, i) => ({
    value: String(i),
    label: ch.title,
    detail: `${formatClock(ch.start)} – ${formatClock(ch.end)}`,
  })),
)
const chapter = computed({
  get: () => (c.chapterIndex === null ? null : String(c.chapterIndex)),
  set: (v) => {
    if (v !== null) c.selectChapter(Number(v))
  },
})

const durationText = computed(() => formatDuration(c.info?.duration ?? null))
const anySwitch = computed(() => c.canOnlyMusic || c.canNormalize || c.canFade || c.canSplitChapters)

const alertText = computed(() => {
  if (c.loading || c.busy) return null
  return c.jobError ?? (c.job?.status === 'failed' ? c.job.error : null) ?? c.infoError
})

const tabs = [
  { value: 'enlace' as const, label: 'Enlace', icon: Link },
  { value: 'archivo' as const, label: 'Archivo', icon: Upload },
]

function clear() {
  c.text = ''
  input.value?.focus()
}

function onFile(event: Event) {
  const target = event.target as HTMLInputElement
  c.chooseFile(target.files?.[0] ?? null)
  target.value = ''
}

function startOver() {
  c.startOver()
  void nextTick(() => (c.source === 'archivo' ? fileInput.value?.focus() : input.value?.focus()))
}

const field =
  'retro-inset lcd-text h-14 w-full px-3 font-lcd text-2xl outline-none placeholder:text-[#2f7a49] focus-visible:ring-2 focus-visible:ring-[#ffd84a] focus-visible:ring-offset-0 disabled:opacity-60'
const label = 'font-lcd text-xl tracking-wide text-[#c3cddb] uppercase'
const help = 'text-[0.95rem] text-[#c3cddb]'
</script>

<template>
  <div class="retro-page min-h-screen px-3 pt-6 pb-28 text-[#e6ecf5] sm:py-10">
    <!--
      Escritorio: a la izquierda las ventanas donde se elige (pantalla, lista y opciones) y a la derecha
      los controles, que se quedan a la vista al bajar. En el celular, una columna en el orden de los pasos.
    -->
    <div class="mx-auto grid max-w-6xl gap-5 lg:grid-cols-[minmax(0,1fr)_22rem] lg:gap-6">
      <div class="flex min-w-0 flex-col gap-5">
        <!-- Ventana principal: pantalla y origen -->
        <RetroWindow title="Convertidor YouTube" labelledby="ventana-principal">
          <template #actions>
            <SkinSwitch variant="retro" />
          </template>

          <div class="grid gap-4 @xl:grid-cols-[12rem_1fr]">
            <!-- "Portada": miniatura del video -->
            <div class="retro-inset relative flex aspect-video items-center justify-center overflow-hidden @xl:aspect-square">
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
              <span
                v-if="c.info?.creative_commons"
                class="absolute bottom-1 left-1 bg-[#050a06] px-1 font-lcd text-lg leading-none text-[#3dff7a]"
                title="Licencia Creative Commons"
              >
                CC
              </span>
            </div>
            <LcdDisplay />
          </div>

          <hr class="retro-groove" />

          <!-- Paso 1 -->
          <RetroStep
            :number="1"
            :title="c.source === 'archivo' ? 'Sube tu archivo' : 'Pega tu enlace'"
            :hint="
              c.source === 'archivo'
                ? 'Un audio o video de tu celular o computadora.'
                : 'Copia el enlace de un video o de una lista de YouTube y pégalo aquí.'
            "
            :state="c.steps[0]"
          />
          <div role="radiogroup" aria-label="De dónde viene el video" class="grid grid-cols-2 gap-2">
            <button
              v-for="tab in tabs"
              :key="tab.value"
              type="button"
              role="radio"
              :aria-checked="c.source === tab.value"
              :disabled="c.busy"
              class="retro-btn h-12 font-lcd text-2xl tracking-wide uppercase"
              :class="{ 'retro-btn-pressed text-[#3dff7a]': c.source === tab.value }"
              @click="c.source = tab.value"
            >
              <component :is="tab.icon" class="size-5" />
              {{ tab.label }}
            </button>
          </div>

          <template v-if="c.source === 'enlace'">
            <div class="flex gap-2">
              <div class="relative flex-1">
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
                  :class="field"
                  class="pr-14 pl-11"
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
              <button
                v-if="c.canPaste"
                type="button"
                class="retro-btn h-14 px-3 font-lcd text-2xl tracking-wide uppercase"
                :disabled="c.busy"
                @click="c.paste"
              >
                <ClipboardPaste class="size-5" />
                Pegar
              </button>
            </div>
            <p v-if="c.pasteError" role="alert" class="text-[0.95rem] text-[#ffe2a8]">{{ c.pasteError }}</p>
            <p id="enlace-retro-ayuda" :class="help">
              En YouTube, toca <strong class="text-white">Compartir</strong> y luego
              <strong class="text-white">Copiar enlace</strong>. Después toca <strong class="text-white">Pegar</strong>.
            </p>
            <button
              v-if="!c.text && !c.busy"
              type="button"
              class="retro-btn h-12 self-start px-3 font-lcd text-xl tracking-wide uppercase"
              @click="c.tryExample"
            >
              <Sparkles class="size-5" />
              Probar con un ejemplo
            </button>

            <!-- El enlace trae ?t=: se ofrece, no se aplica solo -->
            <div
              v-if="c.startOffer !== null"
              class="flex flex-wrap items-center gap-3 border-2 border-[#1f4e8f] bg-[#0c1a33] p-3"
            >
              <Clock class="size-5 shrink-0 text-[#9fbfff]" />
              <p class="min-w-48 flex-1">
                Tu enlace empieza en <strong class="text-white">{{ c.startOfferText }}</strong>. ¿Convertir solo desde ahí?
              </p>
              <div class="flex gap-2">
                <button type="button" class="retro-btn h-12 px-3 font-lcd text-xl uppercase" @click="c.acceptStartOffer">
                  Sí, desde {{ c.startOfferText }}
                </button>
                <button type="button" class="retro-btn h-12 px-3 font-lcd text-xl uppercase" @click="c.dismissStartOffer">
                  No, todo
                </button>
              </div>
            </div>

            <!-- El video es parte de una lista: se ofrece verla -->
            <div v-if="c.list.offer" class="flex flex-wrap items-center gap-3 border-2 border-[#1f4e8f] bg-[#0c1a33] p-3">
              <ListVideo class="size-5 shrink-0 text-[#9fbfff]" />
              <p class="min-w-48 flex-1">Este video es parte de una lista. ¿Ver todos sus videos y elegir cuáles guardar?</p>
              <button
                type="button"
                class="retro-btn h-12 px-3 font-lcd text-xl uppercase"
                :disabled="c.busy"
                @click="c.list.showList"
              >
                Ver la lista
              </button>
            </div>
            <!-- El video viene de un Mix de YouTube: solo se avisa -->
            <p
              v-else-if="c.list.mixNotice"
              class="flex gap-3 border-2 border-[#1f4e8f] bg-[#0c1a33] p-3"
              role="status"
            >
              <ListVideo class="mt-0.5 size-5 shrink-0 text-[#9fbfff]" />
              {{ c.list.mixNotice }}
            </p>
          </template>

          <template v-else>
            <label
              class="retro-inset flex min-h-24 cursor-pointer flex-col items-center justify-center gap-1 p-3 text-center has-[input:focus-visible]:ring-2 has-[input:focus-visible]:ring-[#ffd84a]"
              :class="{ 'pointer-events-none opacity-60': c.busy }"
            >
              <input
                ref="fileInput"
                type="file"
                class="sr-only"
                :accept="ACCEPTED_FILES"
                :disabled="c.busy"
                aria-describedby="archivo-retro-ayuda"
                @change="onFile"
              />
              <Upload class="size-6 text-[#2f7a49]" />
              <span class="lcd-text font-lcd text-2xl break-all">
                {{ c.file ? c.file.name : 'Toca para elegir un archivo' }}
              </span>
            </label>
            <p id="archivo-retro-ayuda" :class="help">Audio o video: MP3, M4A, WAV, MP4, MOV, MKV o WebM.</p>
          </template>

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
              <strong class="text-white">Una parte</strong> en la lista de opciones para que elijas el tramo.
            </p>
          </div>
        </RetroWindow>

        <!-- Lista de reproducción: elegir qué videos convertir -->
        <RetroWindow v-if="c.listMode && !c.list.error" title="Lista de reproducción" labelledby="ventana-lista">
          <RetroPlaylist />
        </RetroWindow>

        <!-- Lista: formato, calidad, parte y extras -->
        <RetroWindow title="Lista de opciones" labelledby="ventana-opciones">
          <RetroStep
            :number="2"
            title="Elige qué quieres"
            hint="Ya dejamos marcada la opción recomendada."
            :state="c.steps[1]"
          />
          <div class="grid gap-4 @2xl:grid-cols-2">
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
              :empty-text="c.format === 'm4a' ? 'M4A sale con la calidad original' : 'Pega un enlace para ver las calidades'"
            />
          </div>
          <p v-if="c.hasInfo && c.qualityNote" :class="help">{{ c.qualityNote }}</p>

          <p v-if="c.listMode && c.hasInfo" :class="help">
            El formato y la calidad valen para todos los videos marcados. Recortar y “Solo la canción” son para
            videos sueltos.
          </p>

          <!-- Recorte: todo, un capítulo o una parte -->
          <hr v-if="!c.listMode" class="retro-groove" />
          <div v-if="!c.listMode" class="grid gap-4 @2xl:grid-cols-2">
            <RetroOptionList
              id="parte-retro"
              v-model="part"
              label="¿Qué parte quieres?"
              :options="partOptions"
              :disabled="!c.hasInfo || c.busy"
            />
            <RetroOptionList
              v-if="c.hasInfo && c.part === 'capitulo'"
              id="capitulo-retro"
              v-model="chapter"
              label="Capítulos"
              :options="chapterOptions"
              :disabled="c.busy"
            />
            <div v-else-if="c.hasInfo && c.part === 'parte'" class="flex flex-col gap-2">
              <div class="grid grid-cols-2 gap-2">
                <label class="flex flex-col gap-2">
                  <span :class="label">Desde</span>
                  <input
                    v-model="c.startText"
                    type="text"
                    inputmode="decimal"
                    autocomplete="off"
                    placeholder="0:00"
                    :disabled="c.busy"
                    :aria-invalid="!!c.clipError || undefined"
                    aria-describedby="recorte-retro-ayuda recorte-retro-estado"
                    :class="field"
                    class="text-3xl tabular-nums"
                  />
                </label>
                <label class="flex flex-col gap-2">
                  <span :class="label">Hasta</span>
                  <input
                    v-model="c.endText"
                    type="text"
                    inputmode="decimal"
                    autocomplete="off"
                    :placeholder="durationText || '3:30'"
                    :disabled="c.busy"
                    :aria-invalid="!!c.clipError || undefined"
                    aria-describedby="recorte-retro-ayuda recorte-retro-estado"
                    :class="field"
                    class="text-3xl tabular-nums"
                  />
                </label>
              </div>
              <p id="recorte-retro-ayuda" :class="help">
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

          <!-- Nombre de la canción y extras -->
          <template v-if="c.hasInfo && (c.canEditTags || anySwitch)">
            <hr class="retro-groove" />
            <span :class="label">Ajustes opcionales</span>
          </template>
          <div v-if="c.hasInfo && c.canEditTags" class="grid gap-3 @xl:grid-cols-2">
            <label class="flex flex-col gap-2">
              <span :class="label">Título</span>
              <input v-model="c.tagTitle" type="text" maxlength="200" :disabled="c.busy" :class="field" />
            </label>
            <label class="flex flex-col gap-2">
              <span :class="label">Artista</span>
              <input v-model="c.tagArtist" type="text" maxlength="200" :disabled="c.busy" :class="field" />
            </label>
          </div>
          <div v-if="c.hasInfo && anySwitch" class="grid gap-3 @2xl:grid-cols-2">
            <RetroSwitch
              v-if="c.canOnlyMusic"
              id="solo-cancion-retro"
              v-model="c.onlyMusic"
              label="Solo la canción"
              detail="Sin intros, patrocinios ni charlas"
              :disabled="c.busy"
            />
            <RetroSwitch
              v-if="c.canNormalize"
              id="volumen-retro"
              v-model="c.normalize"
              label="Volumen parejo"
              detail="Suena igual que tus otras canciones"
              :disabled="c.busy"
            />
            <RetroSwitch
              v-if="c.canFade"
              id="suave-retro"
              v-model="c.fade"
              label="Entrada y salida suaves"
              detail="Sube y baja en 1 segundo"
              :disabled="c.busy"
            />
            <RetroSwitch
              v-if="c.canSplitChapters"
              id="capitulos-retro"
              v-model="c.splitChapters"
              label="Un archivo por capítulo"
              detail="Te damos un ZIP"
              :disabled="c.busy"
            />
          </div>
        </RetroWindow>

      </div>

      <!-- Controles: convertir y descargar. La columna se estira para que la ventana pueda quedarse fija -->
      <div class="flex flex-col">
        <RetroWindow title="Controles" labelledby="ventana-controles" class="lg:sticky lg:top-6">
          <RetroStep
            :number="3"
            title="Descarga"
            hint="Toca Convertir y, cuando esté listo, Descargar."
            :state="c.steps[2]"
          />

          <div
            v-if="c.connectionLost"
            role="alert"
            class="flex flex-wrap items-center gap-3 border-2 border-[#7a5a1f] bg-[#2a200c] p-3 text-[#ffe2a8]"
          >
            <WifiOff class="size-5 shrink-0" />
            <p class="min-w-48 flex-1">{{ c.jobError }}</p>
            <button type="button" class="retro-btn h-12 px-3 font-lcd text-xl uppercase" @click="c.retryPolling">
              <RotateCcw class="size-5" />
              Reintentar
            </button>
          </div>

          <RetroBatch v-if="c.listMode || c.batch" @reset="startOver" />

          <!-- En el celular, Convertir/Descargar están en la barra fija de abajo -->
          <div v-else class="flex flex-col gap-2 max-sm:hidden">
            <button
              v-if="!c.finished"
              type="button"
              class="retro-btn retro-btn-primary h-14 w-full px-5 font-lcd text-3xl tracking-wide uppercase"
              :disabled="!c.canConvert"
              @click="c.convert"
            >
              <Play class="size-6" :fill="c.canConvert ? 'currentColor' : 'none'" />
              {{ c.job?.status === 'failed' || c.jobError ? 'Reintentar' : 'Convertir' }}
            </button>
            <a
              v-if="c.finished && c.result?.href"
              :href="c.result.href"
              download
              class="retro-btn retro-btn-primary h-14 w-full px-5 font-lcd text-3xl tracking-wide uppercase"
            >
              <Download class="size-6" />
              Descargar
            </a>
            <button
              v-else
              type="button"
              class="retro-btn h-14 w-full px-5 font-lcd text-3xl tracking-wide uppercase"
              disabled
            >
              <Download class="size-6" />
              Descargar
            </button>
          </div>

          <!-- Archivo listo: nombre, escucharlo y volver a empezar -->
          <template v-if="c.listMode || c.batch" />
          <template v-else-if="c.finished && c.result">
            <div class="retro-inset flex flex-col gap-1 p-3">
              <span class="lcd-text font-lcd text-2xl break-words">{{ c.result.fileName }}</span>
              <span :class="help">{{ c.result.meta }}</span>
            </div>
            <video
              v-if="c.result.playable && c.result.isVideo"
              :src="c.result.href ?? undefined"
              controls
              preload="none"
              playsinline
              class="retro-inset aspect-video w-full bg-black"
              aria-label="Ver el video antes de descargarlo"
            />
            <audio
              v-else-if="c.result.playable"
              :src="c.result.href ?? undefined"
              controls
              preload="none"
              class="w-full"
              aria-label="Escuchar el audio antes de descargarlo"
            />
            <p :class="help">
              Se guardará en tu carpeta de <strong class="text-white">Descargas</strong>.
              <template v-if="c.result.expiresText">Disponible hasta las {{ c.result.expiresText }}.</template>
            </p>
            <button
              type="button"
              class="retro-btn h-14 w-full px-5 font-lcd text-2xl tracking-wide uppercase"
              @click="startOver"
            >
              <RotateCcw class="size-5" />
              Otro video
            </button>
          </template>
          <p v-else-if="c.busy && !c.connectionLost" :class="help">
            Puedes cambiar de pestaña: el título dirá cómo va. Si recargas, retomamos donde iba.
          </p>
          <p v-else-if="c.blockedReason" :class="help">{{ c.blockedReason }}</p>
        </RetroWindow>
      </div>

      <!-- Historial de este navegador -->
      <RetroWindow
        v-if="c.history.length"
        title="Tus conversiones"
        labelledby="ventana-historial"
        class="lg:col-span-2"
      >
        <p :class="help" class="flex items-center gap-2">
          <History class="size-5" />
          Se guardan solo en este navegador.
        </p>
        <ul class="retro-inset flex flex-col p-1">
          <li v-for="entry in c.history" :key="entry.id" class="flex flex-wrap items-center gap-3 px-2 py-2">
            <span class="lcd-text w-12 shrink-0 font-lcd text-xl">{{ entry.formatLabel }}</span>
            <span class="flex min-w-0 flex-1 flex-col">
              <span class="truncate">{{ entry.fileName ?? entry.title }}</span>
              <span class="text-sm text-[#9aa6b8]">
                {{ [entry.meta, entry.stateText].filter(Boolean).join(' · ') }}
              </span>
            </span>
            <a
              v-if="entry.href"
              :href="entry.href"
              download
              class="retro-btn h-12 px-3 font-lcd text-xl uppercase"
            >
              <Download class="size-5" />
              Bajar
            </a>
            <button
              v-else-if="entry.url"
              type="button"
              class="retro-btn h-12 px-3 font-lcd text-xl uppercase"
              :disabled="c.busy"
              @click="c.convertAgain(entry.url)"
            >
              <RotateCcw class="size-5" />
              De nuevo
            </button>
          </li>
        </ul>
      </RetroWindow>

      <p class="mx-auto max-w-2xl py-2 text-center text-sm text-balance text-[#9aa6b8] lg:col-span-2">
        Usa esta herramienta solo con videos propios, con licencia libre o con permiso de quien los creó.
      </p>
    </div>

    <MobileActionBar variant="retro" />
  </div>
</template>
