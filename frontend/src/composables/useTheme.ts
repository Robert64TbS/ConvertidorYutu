import { ref } from 'vue'

type Theme = 'light' | 'dark'

const STORAGE_KEY = 'tema'
const media = window.matchMedia('(prefers-color-scheme: dark)')
const theme = ref<Theme>(document.documentElement.classList.contains('dark') ? 'dark' : 'light')

function apply(value: Theme) {
  theme.value = value
  document.documentElement.classList.toggle('dark', value === 'dark')
}

// Si la persona no eligió un tema, seguimos al sistema en vivo
media.addEventListener('change', (e) => {
  if (!localStorage.getItem(STORAGE_KEY)) apply(e.matches ? 'dark' : 'light')
})

export function useTheme() {
  function toggle() {
    const next: Theme = theme.value === 'dark' ? 'light' : 'dark'
    localStorage.setItem(STORAGE_KEY, next)
    apply(next)
  }
  return { theme, toggle }
}
