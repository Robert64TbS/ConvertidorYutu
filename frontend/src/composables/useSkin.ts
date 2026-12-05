import { useLocalStorage } from '@vueuse/core'

export type Skin = 'clasico' | 'retro'

// La skin clásica es la predeterminada (pensada para cualquier persona); la retro es opcional
const skin = useLocalStorage<Skin>('skin', 'clasico')

export function useSkin() {
  function setSkin(value: Skin) {
    skin.value = value
  }
  return { skin, setSkin }
}
