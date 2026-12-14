import { createHash } from 'node:crypto'
import { realpathSync } from 'node:fs'
import { defineConfig } from 'vite'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  base: './',
  plugins: [
    tailwindcss(),
    {
      name: 'ns-sim-dev-checkout',
      configureServer(server) {
        const root = realpathSync(server.config.root).replaceAll('\\', '/').toLowerCase()
        const checkout = createHash('sha256').update(root).digest('hex')

        server.middlewares.use('/__ns_sim_checkout', (_request, response) => {
          response.setHeader('Content-Type', 'text/plain; charset=utf-8')
          response.end(checkout)
        })
      },
    },
  ],
})
