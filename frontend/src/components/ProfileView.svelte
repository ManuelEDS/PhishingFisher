<script>
  import { api } from '../lib/api.js'

  let { user, onUserUpdated } = $props()

  let showApiKey = $state(false)
  let copied = $state(false)
  let confirmingRegenerate = $state(false)
  let regenerating = $state(false)
  let statusMessage = $state('')
  let errorMessage = $state('')

  function formatDate(isoString) {
    if (!isoString) return '—'
    try {
      return new Intl.DateTimeFormat('es-ES', {
        dateStyle: 'medium',
        timeStyle: 'short',
      }).format(new Date(isoString))
    } catch {
      return isoString
    }
  }

  function maskedKey(key) {
    if (!key) return ''
    if (key.length <= 12) return '••••••••••••'
    return `${key.slice(0, 7)}${'•'.repeat(24)}${key.slice(-5)}`
  }

  async function copyApiKey() {
    if (!user?.api_key) return
    try {
      await navigator.clipboard.writeText(user.api_key)
      copied = true
      setTimeout(() => {
        copied = false
      }, 2200)
    } catch {
      errorMessage = 'No se pudo copiar al portapapeles automáticamente.'
    }
  }

  async function handleRegenerate() {
    errorMessage = ''
    statusMessage = ''
    regenerating = true
    try {
      const response = await api.regenerateApiKey()
      onUserUpdated(response.user)
      confirmingRegenerate = false
      showApiKey = true
      statusMessage = 'Se generó una nueva API Key. La clave anterior dejó de ser válida.'
    } catch (err) {
      errorMessage = err.message || 'No se pudo regenerar la API Key.'
    } finally {
      regenerating = false
    }
  }

  let apiOrigin = $derived(typeof window !== 'undefined' ? window.location.origin : 'http://localhost:8000')
  let curlSnippet = $derived(`curl -X POST "${apiOrigin}/api/v1/analyze/" \\
  -H "Content-Type: application/json" \\
  -H "X-API-Key: ${showApiKey ? user.api_key : '<TU_API_KEY>'}" \\
  -d '{
    "subject": "URGENT: account locked",
    "body": "Act now! Your account will be locked within 24 hours. Click here to secure it immediately.",
    "has_links": true,
    "has_attachments": false
  }'`)
</script>

<div class="space-y-6">
  <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
    <!-- Datos registrados -->
    <section class="bg-slate-900/75 border border-slate-800 rounded-2xl p-6 shadow-xl">
      <div class="flex items-center gap-3 mb-5">
        <div class="w-10 h-10 rounded-xl bg-cyan-500/10 border border-cyan-500/25 flex items-center justify-center text-cyan-400">
          <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8">
            <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 6a3.75 3.75 0 11-7.5 0 3.75 3.75 0 017.5 0zM4.501 20.118a7.5 7.5 0 0114.998 0A17.933 17.933 0 0112 21.75c-2.676 0-5.216-.584-7.499-1.632z" />
          </svg>
        </div>
        <div>
          <h2 class="text-lg font-semibold text-white">Información de la cuenta</h2>
          <p class="text-xs text-slate-400">Datos registrados en la plataforma</p>
        </div>
      </div>

      <dl class="divide-y divide-slate-800/80 text-sm">
        <div class="py-3.5 flex justify-between gap-4">
          <dt class="text-slate-400">Nombre completo</dt>
          <dd class="font-medium text-slate-100 text-right">{user.full_name || 'No especificado'}</dd>
        </div>
        <div class="py-3.5 flex justify-between gap-4">
          <dt class="text-slate-400">Correo electrónico</dt>
          <dd class="font-medium text-cyan-300 text-right break-all">{user.email}</dd>
        </div>
        <div class="py-3.5 flex justify-between gap-4">
          <dt class="text-slate-400">Fecha de registro</dt>
          <dd class="text-slate-300 text-right">{formatDate(user.date_joined)}</dd>
        </div>
      </dl>
    </section>

    <!-- API Key -->
    <section class="bg-slate-900/75 border border-slate-800 rounded-2xl p-6 shadow-xl flex flex-col justify-between">
      <div>
        <div class="flex items-center gap-3 mb-5">
          <div class="w-10 h-10 rounded-xl bg-emerald-500/10 border border-emerald-500/25 flex items-center justify-center text-emerald-400">
            <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8">
              <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 5.25a3 3 0 013 3m3 0a6 6 0 01-7.029 5.912c-.563-.097-1.159.026-1.563.43L10.5 17.25H8.25v2.25H6v2.25H2.25v-2.818c0-.597.237-1.17.659-1.591l6.499-6.499c.404-.404.527-1 .43-1.563A6 6 0 1121.75 8.25z" />
            </svg>
          </div>
          <div>
            <h2 class="text-lg font-semibold text-white">Tu API Key</h2>
            <p class="text-xs text-slate-400">Generada al registrarte para consultar la API automática</p>
          </div>
        </div>

        {#if statusMessage}
          <div class="mb-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30 px-4 py-3 text-xs text-emerald-300">
            {statusMessage}
          </div>
        {/if}

        {#if errorMessage}
          <div class="mb-4 rounded-xl bg-rose-500/10 border border-rose-500/30 px-4 py-3 text-xs text-rose-300">
            {errorMessage}
          </div>
        {/if}

        <div class="rounded-xl bg-slate-950 border border-slate-800 p-4">
          <div class="flex items-center justify-between gap-2 mb-2">
            <span class="text-[11px] uppercase tracking-wider font-semibold text-slate-400">Clave secreta</span>
            <span class="text-[11px] text-slate-500">Actualizada: {formatDate(user.api_key_updated_at)}</span>
          </div>

          <div class="font-mono text-xs sm:text-sm text-emerald-300 break-all bg-slate-900/80 border border-slate-800/80 rounded-lg px-3 py-2.5 select-all">
            {showApiKey ? user.api_key : maskedKey(user.api_key)}
          </div>

          <div class="flex flex-wrap gap-2 mt-3">
            <button
              type="button"
              onclick={() => (showApiKey = !showApiKey)}
              class="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-medium text-slate-200 transition cursor-pointer"
            >
              {showApiKey ? 'Ocultar' : 'Mostrar clave'}
            </button>
            <button
              type="button"
              onclick={copyApiKey}
              class="px-3 py-1.5 rounded-lg bg-cyan-500/15 hover:bg-cyan-500/25 border border-cyan-500/30 text-xs font-medium text-cyan-300 transition cursor-pointer"
            >
              {copied ? '¡Copiada!' : 'Copiar API Key'}
            </button>
          </div>
        </div>
      </div>

      <div class="mt-5 pt-4 border-t border-slate-800/80">
        {#if !confirmingRegenerate}
          <div class="flex items-center justify-between gap-4">
            <p class="text-xs text-slate-400">
              ¿Se expuso tu clave? Puedes generar una nueva en cualquier momento.
            </p>
            <button
              type="button"
              onclick={() => (confirmingRegenerate = true)}
              class="shrink-0 px-3.5 py-2 rounded-xl bg-amber-500/15 hover:bg-amber-500/25 border border-amber-500/30 text-amber-300 text-xs font-semibold transition cursor-pointer"
            >
              Regenerar API Key
            </button>
          </div>
        {:else}
          <div class="rounded-xl bg-amber-500/10 border border-amber-500/30 p-3.5 space-y-3">
            <p class="text-xs text-amber-200">
              Al regenerar la API Key, la clave actual dejará de funcionar de inmediato en cualquier integración externa.
            </p>
            <div class="flex gap-2 justify-end">
              <button
                type="button"
                onclick={() => (confirmingRegenerate = false)}
                disabled={regenerating}
                class="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-slate-200 cursor-pointer"
              >
                Cancelar
              </button>
              <button
                type="button"
                onclick={handleRegenerate}
                disabled={regenerating}
                class="px-3 py-1.5 rounded-lg bg-amber-500 hover:bg-amber-400 text-slate-950 text-xs font-semibold cursor-pointer"
              >
                {regenerating ? 'Generando...' : 'Confirmar regeneración'}
              </button>
            </div>
          </div>
        {/if}
      </div>
    </section>
  </div>

  <!-- Documentación rápida de la API automática -->
  <section class="bg-slate-900/75 border border-slate-800 rounded-2xl p-6 shadow-xl">
    <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 mb-4">
      <div>
        <h3 class="text-base font-semibold text-white">Endpoint de API automática</h3>
        <p class="text-xs text-slate-400">
          Envía correos de forma programática autenticándote con la cabecera
          <code class="text-cyan-300 font-mono">X-API-Key</code> o <code class="text-cyan-300 font-mono">Authorization: Bearer</code>.
        </p>
      </div>
      <span class="inline-flex items-center self-start px-2.5 py-1 rounded-md bg-emerald-500/10 border border-emerald-500/30 font-mono text-xs text-emerald-300">
        POST /api/v1/analyze/
      </span>
    </div>

    <pre class="overflow-x-auto rounded-xl bg-slate-950 border border-slate-800 p-4 text-xs font-mono text-slate-200 leading-relaxed">{curlSnippet}</pre>
  </section>
</div>
