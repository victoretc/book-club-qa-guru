import { watchEffect } from 'vue'

import { SITE_NAME } from '@/constants'

export function useDocumentTitle(title: () => string): void {
  watchEffect(() => {
    document.title = title() ? `${title()} · ${SITE_NAME}` : `${SITE_NAME} — книжные клубы`
  })
}
