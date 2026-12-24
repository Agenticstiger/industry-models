// Adapted from docs/.vuepress/client.ts in Agenticstiger/forge_docs (Apache-2.0).
// Overrides two theme layouts with the versions in layouts/:
//   Layout    wraps the theme layout with a skip-to-content link (WCAG 2.1 SC 2.4.1, Bypass Blocks).
//   NotFound  the branded 404.
import { defineClientConfig } from 'vuepress/client'
import Layout from './layouts/Layout.vue'
import NotFound from './layouts/NotFound.vue'

export default defineClientConfig({
  layouts: {
    Layout,
    NotFound,
  },
})
