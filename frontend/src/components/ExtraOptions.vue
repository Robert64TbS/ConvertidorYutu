<script setup lang="ts">
import { computed } from 'vue'
import { useConverterState } from '../composables/useConverter'
import AppSwitch from './AppSwitch.vue'

/** Paso 2, skin clásica: etiquetas del audio y ajustes opcionales. Solo aparece lo que aplica. */
const c = useConverterState()

const anySwitch = computed(() => c.canOnlyMusic || c.canNormalize || c.canFade || c.canSplitChapters)
const inputClass =
  'h-12 w-full rounded-xl border border-borde-fuerte bg-superficie px-4 text-base text-texto focus:border-primario disabled:opacity-60'
</script>

<template>
  <div v-if="c.hasInfo && (c.canEditTags || anySwitch)" class="flex flex-col gap-3">
    <h3 class="font-semibold text-texto">Ajustes opcionales</h3>
    <!-- Título y artista: se guardan en el archivo y en su nombre -->
    <details v-if="c.canEditTags" class="group rounded-xl border border-borde">
      <summary
        class="flex min-h-14 cursor-pointer list-none items-center justify-between gap-3 px-4 py-2 font-medium text-texto"
      >
        <span>Nombre de la canción: <span class="font-normal text-texto-suave">{{ [c.tagArtist, c.tagTitle].filter(Boolean).join(' - ') }}</span></span>
        <span class="text-sm text-primario-texto group-open:hidden">Cambiar</span>
      </summary>
      <div class="grid gap-3 px-4 pb-4 sm:grid-cols-2">
        <label class="flex flex-col gap-1">
          <span class="text-sm font-medium text-texto">Título</span>
          <input v-model="c.tagTitle" type="text" maxlength="200" :disabled="c.busy" :class="inputClass" />
        </label>
        <label class="flex flex-col gap-1">
          <span class="text-sm font-medium text-texto">Artista</span>
          <input v-model="c.tagArtist" type="text" maxlength="200" :disabled="c.busy" :class="inputClass" />
        </label>
      </div>
    </details>

    <!-- Cada ajuste en su propio recuadro, para que no se lean como uno solo -->
    <div v-if="anySwitch" class="@container">
      <div class="grid gap-3 @xl:grid-cols-2">
        <AppSwitch
          v-if="c.canOnlyMusic"
          id="solo-cancion"
          v-model="c.onlyMusic"
          label="Solo la canción"
          detail="Quitamos intros, patrocinios y charlas sin música"
          :disabled="c.busy"
        />
        <AppSwitch
          v-if="c.canNormalize"
          id="volumen-parejo"
          v-model="c.normalize"
          label="Volumen parejo"
          detail="Para que no suene más fuerte o más bajo que tus otras canciones"
          :disabled="c.busy"
        />
        <AppSwitch
          v-if="c.canFade"
          id="entrada-suave"
          v-model="c.fade"
          label="Entrada y salida suaves"
          detail="El sonido sube y baja en 1 segundo, sin cortes bruscos"
          :disabled="c.busy"
        />
        <AppSwitch
          v-if="c.canSplitChapters"
          id="por-capitulo"
          v-model="c.splitChapters"
          label="Un archivo por capítulo"
          detail="Te damos un ZIP con cada capítulo por separado"
          :disabled="c.busy"
        />
      </div>
    </div>
  </div>
</template>
