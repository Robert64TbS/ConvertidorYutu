<script setup lang="ts">
import { computed, nextTick, ref, watch } from 'vue'
import type { OutputFormat } from '../api/jobs'
import ClipFields from '../components/ClipFields.vue'
import ClipPlayer from '../components/ClipPlayer.vue'
import BatchPanel from '../components/BatchPanel.vue'
import ConversionPanel from '../components/ConversionPanel.vue'
import ExtraOptions from '../components/ExtraOptions.vue'
import FileField from '../components/FileField.vue'
import HistoryList from '../components/HistoryList.vue'
import LinkField from '../components/LinkField.vue'
import MobileActionBar from '../components/MobileActionBar.vue'
import OptionGroup, { type Option } from '../components/OptionGroup.vue'
import PlaylistOffer from '../components/PlaylistOffer.vue'
import PlaylistPicker from '../components/PlaylistPicker.vue'
import SkinSwitch from '../components/SkinSwitch.vue'
import SourceTabs from '../components/SourceTabs.vue'
import StartOffer from '../components/StartOffer.vue'
import StepHeading from '../components/StepHeading.vue'
import ThemeToggle from '../components/ThemeToggle.vue'
import VideoPreview from '../components/VideoPreview.vue'
import { FORMAT_OPTIONS, useConverterState } from '../composables/useConverter'

const c = useConverterState()
const linkField = ref<InstanceType<typeof LinkField>>()
const fileField = ref<InstanceType<typeof FileField>>()
const stepTwo = ref<HTMLElement>()

const FORMAT_ICONS = { mp3: 'music', m4a: 'ondas', mp4: 'video' } as const
const formatOptions: Option<OutputFormat>[] = FORMAT_OPTIONS.map((o) => ({ ...o, icon: FORMAT_ICONS[o.value] }))
const qualityOptions = computed<Option<string>[]>(() => c.qualityOptions)

// En el celular, cuando llegan los datos del video bajamos solos al paso 2
watch(
  () => c.hasInfo,
  async (has, before) => {
    if (!has || before || c.busy || c.finished) return
    if (!window.matchMedia('(max-width: 767px)').matches) return
    await nextTick()
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    stepTwo.value?.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' })
  },
)

function startOver() {
  c.startOver()
  void nextTick(() => (c.source === 'archivo' ? fileField.value?.focus() : linkField.value?.focus()))
}
</script>

<template>
  <!-- pb-28 en el celular: espacio para la barra fija de abajo -->
  <div class="flex min-h-screen flex-col pb-28 sm:pb-0">
    <header class="border-b border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900">
      <div class="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-4 px-4 py-3 sm:px-6">
        <div>
          <h1 class="text-xl font-bold">Convertidor YouTube</h1>
          <p class="text-sm text-slate-600 dark:text-slate-400">Guarda el audio o el video en 3 pasos</p>
        </div>
        <div class="flex items-center gap-3">
          <SkinSwitch variant="clasico" />
          <ThemeToggle />
        </div>
      </div>
    </header>

    <main class="mx-auto flex w-full max-w-5xl flex-1 flex-col gap-6 px-4 py-8 sm:px-6">
      <!-- Paso 1 -->
      <section
        class="flex flex-col gap-4 rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 dark:border-slate-800 dark:bg-slate-900"
      >
        <StepHeading
          :number="1"
          :title="c.source === 'archivo' ? 'Sube tu archivo' : 'Pega tu enlace'"
          :hint="
            c.source === 'archivo'
              ? 'Un audio o video de tu celular o computadora.'
              : 'Copia el enlace de un video o de una lista de YouTube y pégalo aquí.'
          "
          :state="c.steps[0]"
        />
        <SourceTabs v-model="c.source" :disabled="c.busy" />

        <template v-if="c.source === 'enlace'">
          <LinkField
            ref="linkField"
            v-model="c.text"
            :disabled="c.busy"
            :invalid="!!c.infoError"
            :can-paste="c.canPaste"
            @paste="c.paste"
          />
          <p v-if="c.pasteError" role="alert" class="text-sm text-amber-800 dark:text-amber-300">
            {{ c.pasteError }}
          </p>
          <p id="enlace-ayuda" class="text-sm text-slate-600 dark:text-slate-400">
            En YouTube, toca <strong>Compartir</strong> y luego <strong>Copiar enlace</strong>. Después toca
            <strong>Pegar</strong>.
          </p>
          <StartOffer />
          <PlaylistOffer />
        </template>
        <FileField
          v-else
          ref="fileField"
          :file="c.file"
          :disabled="c.busy"
          :invalid="!!c.infoError"
          @choose="c.chooseFile"
        />
      </section>

      <div class="grid gap-6 md:grid-cols-[1.15fr_1fr]">
        <!-- Vista previa -->
        <div
          class="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 dark:border-slate-800 dark:bg-slate-900"
        >
          <PlaylistPicker v-if="c.listMode" />
          <VideoPreview
            v-else
            :info="c.info"
            :loading="c.loading"
            :error="c.infoError"
            :source="c.source"
            @example="c.tryExample"
          >
            <!-- Al elegir "Una parte", la miniatura se cambia por el reproductor -->
            <template v-if="c.part === 'parte'" #media>
              <ClipPlayer />
            </template>
          </VideoPreview>
        </div>

        <!-- Pasos 2 y 3 -->
        <div
          ref="stepTwo"
          class="flex scroll-mt-4 flex-col gap-6 rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 dark:border-slate-800 dark:bg-slate-900"
        >
          <div class="flex flex-col gap-4">
            <StepHeading
              :number="2"
              title="Elige qué quieres"
              hint="Ya dejamos marcada la opción recomendada."
              :state="c.steps[1]"
            />
            <OptionGroup
              v-model="c.format"
              legend="¿Qué quieres guardar?"
              name="formato"
              layout="lista"
              :options="formatOptions"
              :disabled="!c.hasInfo || c.busy"
            />
            <OptionGroup
              v-if="qualityOptions.length"
              v-model="c.quality"
              legend="Calidad"
              name="calidad"
              :options="qualityOptions"
              :columns="qualityOptions.length === 3 ? 3 : 2"
              :disabled="c.busy"
            />
            <p v-if="c.hasInfo && c.qualityNote" class="text-sm text-slate-600 dark:text-slate-400">
              {{ c.qualityNote }}
            </p>
            <p v-if="c.listMode && c.hasInfo" class="text-sm text-slate-600 dark:text-slate-400">
              El formato y la calidad valen para todos los videos marcados. Recortar y “Solo la canción” son
              para videos sueltos.
            </p>
            <ClipFields v-else />
            <ExtraOptions />
          </div>

          <hr class="border-slate-200 dark:border-slate-800" />

          <div class="flex flex-col gap-4">
            <StepHeading
              :number="3"
              title="Descarga"
              hint="Toca Convertir y, cuando esté listo, Descargar."
              :state="c.steps[2]"
            />
            <BatchPanel v-if="c.listMode || c.batch" @reset="startOver" />
            <ConversionPanel v-else @reset="startOver" />
          </div>
        </div>
      </div>

      <HistoryList />
    </main>

    <footer class="px-4 py-6 text-center text-sm text-slate-600 dark:text-slate-400">
      Usa esta herramienta solo con videos propios, con licencia libre o con permiso de quien los creó.
    </footer>

    <MobileActionBar variant="clasico" />
  </div>
</template>
