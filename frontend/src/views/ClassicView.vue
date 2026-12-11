<script setup lang="ts">
import { computed, ref } from 'vue'
import type { OutputFormat } from '../api/jobs'
import ClipFields from '../components/ClipFields.vue'
import ClipPlayer from '../components/ClipPlayer.vue'
import ConversionPanel from '../components/ConversionPanel.vue'
import LinkField from '../components/LinkField.vue'
import OptionGroup, { type Option } from '../components/OptionGroup.vue'
import SkinSwitch from '../components/SkinSwitch.vue'
import StepHeading from '../components/StepHeading.vue'
import ThemeToggle from '../components/ThemeToggle.vue'
import VideoPreview from '../components/VideoPreview.vue'
import { FORMAT_OPTIONS, useConverterState } from '../composables/useConverter'

const c = useConverterState()
const linkField = ref<InstanceType<typeof LinkField>>()

const formatOptions: Option<OutputFormat>[] = FORMAT_OPTIONS.map((o) => ({
  ...o,
  icon: o.value === 'mp3' ? 'music' : 'video',
}))
const qualityOptions = computed<Option<string>[]>(() => c.qualityOptions)

function startOver() {
  c.startOver()
  linkField.value?.focus()
}
</script>

<template>
  <div class="flex min-h-screen flex-col">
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
          title="Pega tu enlace"
          hint="Copia el enlace del video en YouTube y pégalo aquí."
          :state="c.steps[0]"
        />
        <LinkField ref="linkField" v-model="c.text" :disabled="c.busy" :invalid="!!c.infoError" />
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
          <VideoPreview :info="c.info" :loading="c.loading" :error="c.infoError">
            <!-- Al elegir "Solo una parte", la miniatura se cambia por el reproductor -->
            <template v-if="c.part === 'parte'" #media>
              <ClipPlayer />
            </template>
          </VideoPreview>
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
              :state="c.steps[1]"
            />
            <OptionGroup
              v-model="c.format"
              legend="¿Qué quieres guardar?"
              name="formato"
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
            <p v-if="c.hasInfo && c.format === 'mp4'" class="text-sm text-slate-600 dark:text-slate-400">
              A mayor calidad, el archivo pesa más y tarda más en descargarse.
            </p>
            <ClipFields />
          </div>

          <hr class="border-slate-200 dark:border-slate-800" />

          <div class="flex flex-col gap-4">
            <StepHeading
              :number="3"
              title="Descarga"
              hint="Toca Convertir y, cuando esté listo, Descargar."
              :state="c.steps[2]"
            />
            <ConversionPanel
              :job="c.job"
              :error="c.jobError"
              :busy="c.busy"
              :can-convert="c.canConvert"
              :blocked-reason="c.blockedReason"
              @convert="c.convert"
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
