<script setup lang="ts">
import { computed, nextTick, ref, watch } from 'vue'
import type { OutputFormat } from '../api/jobs'
import ClipFields from '../components/ClipFields.vue'
import ClipPlayer from '../components/ClipPlayer.vue'
import BatchPanel from '../components/BatchPanel.vue'
import ChoiceSummary from '../components/ChoiceSummary.vue'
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

const card =
  'flex flex-col gap-6 rounded-2xl border border-slate-200 bg-white p-5 sm:p-7 dark:border-slate-800 dark:bg-slate-900'

function startOver() {
  c.startOver()
  void nextTick(() => (c.source === 'archivo' ? fileField.value?.focus() : linkField.value?.focus()))
}
</script>

<template>
  <!-- pb-28 en el celular: espacio para la barra fija de abajo -->
  <div class="flex min-h-screen flex-col pb-28 sm:pb-0">
    <header class="border-b border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900">
      <div class="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-x-6 gap-y-3 px-4 py-4 sm:px-6">
        <div>
          <h1 class="text-xl font-bold tracking-tight">Convertidor YouTube</h1>
          <p class="text-sm text-slate-600 dark:text-slate-400">Guarda el audio o el video en 3 pasos</p>
        </div>
        <div class="flex items-center gap-3">
          <SkinSwitch variant="clasico" />
          <ThemeToggle />
        </div>
      </div>
    </header>

    <!--
      Distribución (ver DESIGN.md): en escritorio, a la izquierda lo que se elige (pasos 1 y 2)
      y a la derecha lo que se confirma (vista previa y paso 3, que se queda a la vista al bajar).
      En el celular todo va en una columna, en el orden de los pasos.
    -->
    <main class="mx-auto w-full max-w-6xl flex-1 px-4 py-6 sm:px-6 sm:py-10">
      <div class="layout" :class="{ 'layout-lista': c.listMode }">
        <!-- Paso 1 -->
        <section :class="card" class="area-uno">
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
          <div class="flex flex-col gap-3">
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
            </template>
            <FileField
              v-else
              ref="fileField"
              :file="c.file"
              :disabled="c.busy"
              :invalid="!!c.infoError"
              @choose="c.chooseFile"
            />
          </div>
          <template v-if="c.source === 'enlace'">
            <StartOffer />
            <PlaylistOffer />
          </template>
        </section>

        <!-- Vista previa del video, o la lista con sus casillas -->
        <section v-if="c.listMode" :class="card" class="area-vista">
          <PlaylistPicker />
        </section>
        <aside v-else :class="card" class="area-vista">
          <VideoPreview
            :info="c.info"
            :loading="c.loading"
            :error="c.infoError"
            :source="c.source"
            @example="c.tryExample"
          />
        </aside>

        <!-- Paso 2 -->
        <section ref="stepTwo" :class="card" class="area-dos scroll-mt-4">
          <StepHeading
            :number="2"
            title="Elige qué quieres"
            hint="Ya dejamos marcada la opción recomendada."
            :state="c.steps[1]"
          />
          <div class="flex flex-col divide-y divide-slate-200 dark:divide-slate-800">
            <div class="flex flex-col gap-5 pb-6">
              <OptionGroup
                v-model="c.format"
                legend="¿Qué quieres guardar?"
                name="formato"
                layout="lista"
                :options="formatOptions"
                :disabled="!c.hasInfo || c.busy"
              />
              <div v-if="qualityOptions.length || (c.hasInfo && c.qualityNote)" class="flex flex-col gap-2">
                <OptionGroup
                  v-if="qualityOptions.length"
                  v-model="c.quality"
                  legend="Calidad"
                  name="calidad"
                  :options="qualityOptions"
                  :disabled="c.busy"
                />
                <p v-if="c.hasInfo && c.qualityNote" class="text-sm text-slate-600 dark:text-slate-400">
                  {{ c.qualityNote }}
                </p>
              </div>
            </div>

            <p v-if="c.listMode && c.hasInfo" class="pt-6 text-sm text-slate-600 dark:text-slate-400">
              El formato y la calidad valen para todos los videos marcados. Recortar y “Solo la canción” son para
              videos sueltos.
            </p>
            <div v-else-if="!c.listMode" class="flex flex-col gap-4 py-6 last:pb-0">
              <ClipFields />
              <!-- Al elegir "Una parte" aparece el reproductor, junto a los campos Desde y Hasta -->
              <ClipPlayer v-if="c.hasInfo && c.part === 'parte'" />
            </div>
            <ExtraOptions class="pt-6" />
          </div>
        </section>

        <!-- Paso 3 -->
        <section :class="card" class="area-tres">
          <StepHeading
            :number="3"
            title="Descarga"
            hint="Toca Convertir y, cuando esté listo, Descargar."
            :state="c.steps[2]"
          />
          <ChoiceSummary />
          <BatchPanel v-if="c.listMode || c.batch" @reset="startOver" />
          <ConversionPanel v-else @reset="startOver" />
        </section>

        <HistoryList class="area-historial" />
      </div>
    </main>

    <footer class="mx-auto max-w-2xl px-4 py-8 text-center text-sm text-balance text-slate-600 dark:text-slate-400">
      Usa esta herramienta solo con videos propios, con licencia libre o con permiso de quien los creó.
    </footer>

    <MobileActionBar variant="clasico" />
  </div>
</template>

<style scoped>
/* Una columna en el celular y la tablet, en el orden de los pasos */
.layout {
  display: grid;
  gap: 1.5rem;
  grid-template-columns: minmax(0, 1fr);
  grid-template-areas: 'uno' 'vista' 'dos' 'tres' 'historial';
}

/* Escritorio: elegir a la izquierda, confirmar a la derecha */
@media (min-width: 64rem) {
  .layout {
    column-gap: 2rem;
    align-items: start;
    grid-template-columns: minmax(0, 1fr) 23rem;
    grid-template-areas:
      'uno vista'
      'dos tres'
      'historial historial';
  }

  /* La lista necesita ancho: va a la izquierda y el paso 3 ocupa toda la derecha */
  .layout-lista {
    grid-template-areas:
      'uno tres'
      'vista tres'
      'dos tres'
      'historial historial';
  }

  .area-tres {
    position: sticky;
    top: 1.5rem;
  }
}

.area-uno {
  grid-area: uno;
}
.area-vista {
  grid-area: vista;
}
.area-dos {
  grid-area: dos;
}
.area-tres {
  grid-area: tres;
}
.area-historial {
  grid-area: historial;
}
</style>
