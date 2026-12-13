<script>
  import { api } from '../lib/api.js'

  let subject = $state('')
  let body = $state('')
  let hasLinks = $state(false)
  let hasAttachments = $state(false)

  let loading = $state(false)
  let error = $state('')
  let result = $state(null)

  const EXAMPLES = [
    {
      label: 'Urgencia',
      subject: 'URGENT: account locked',
      body: 'Act now! Your account will be locked within 24 hours. Click here to secure it immediately before it is too late. Do not ignore this warning.',
      has_links: true,
      has_attachments: false,
    },
    {
      label: 'Autoridad',
      subject: 'Notice from your bank',
      body: 'Dear customer. This is an official notice from the Security Department. Your account violates our policy and must be verified. Confirm your details at http://bank-secure.example/login',
      has_links: true,
      has_attachments: false,
    },
    {
      label: 'Persuasión',
      subject: 'You have been selected',
      body: 'Congratulations! You have won a free vacation package. Claim your reward now with this exclusive limited-time offer. Click here to activate it.',
      has_links: true,
      has_attachments: false,
    },
    {
      label: 'Legítimo',
      subject: 'meeting notes',
      body: "Hi all, attached are the notes from yesterday's meeting about the python release. Please review the action items before Friday. Thanks, Vince",
      has_links: false,
      has_attachments: true,
    },
  ]

  function loadExample(example) {
    subject = example.subject
    body = example.body
    hasLinks = example.has_links
    hasAttachments = example.has_attachments
    error = ''
  }

  function clearForm() {
    subject = ''
    body = ''
    hasLinks = false
    hasAttachments = false
    error = ''
    result = null
  }

  async function handleAnalyze(event) {
    event.preventDefault()
    error = ''
    loading = true
    try {
      result = await api.analyzeEmail({
        subject,
        body,
        has_links: hasLinks,
        has_attachments: hasAttachments,
      })
    } catch (err) {
      error = err.message || 'Ocurrió un error al evaluar el correo.'
    } finally {
      loading = false
    }
  }

  function getRiskStyles(riskLevel) {
    if (riskLevel === 'high') {
      return {
        badge: 'bg-rose-500/15 text-rose-300 border-rose-500/35',
        bar: 'bg-gradient-to-r from-amber-500 to-rose-500',
        text: 'text-rose-400',
        label: 'Riesgo Alto (Probable Phishing)',
      }
    }
    if (riskLevel === 'medium') {
      return {
        badge: 'bg-amber-500/15 text-amber-300 border-amber-500/35',
        bar: 'bg-gradient-to-r from-cyan-500 to-amber-500',
        text: 'text-amber-400',
        label: 'Riesgo Medio (Sospechoso)',
      }
    }
    return {
      badge: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/35',
      bar: 'bg-emerald-500',
      text: 'text-emerald-400',
      label: 'Riesgo Bajo (Parece Legítimo)',
    }
  }

  const STRATEGY_DESCRIPTIONS = {
    Autoridad:
      'Suplanta figuras de poder, directivos, bancos o entidades oficiales para exigir obediencia o cumplimiento.',
    Persuasión:
      'Apela a recompensas, beneficios, empatía o confianza para convencer a la víctima de actuar voluntariamente.',
    Urgencia:
      'Crea presión temporal o miedo a una pérdida inminente (bloqueo, multa o vencimiento) para evitar que la víctima verifique.',
  }
</script>

<div class="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
  <!-- Formulario de evaluación manual -->
  <section class="lg:col-span-7 bg-slate-900/75 border border-slate-800 rounded-2xl p-6 shadow-xl">
    <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 mb-5">
      <div>
        <h2 class="text-lg font-semibold text-white">Evaluador manual de correos</h2>
        <p class="text-xs text-slate-400">
          Copia y pega el contenido del correo (en inglés, idioma de entrenamiento de los modelos) para estimar la probabilidad de phishing y su estrategia principal.
        </p>
      </div>
      <button
        type="button"
        onclick={clearForm}
        class="self-start text-xs text-slate-400 hover:text-slate-200 underline underline-offset-4 cursor-pointer"
      >
        Limpiar
      </button>
    </div>

    <!-- Ejemplos rápidos -->
    <div class="mb-5">
      <span class="block text-[11px] uppercase tracking-wider font-semibold text-slate-500 mb-2">
        Cargar ejemplo de prueba:
      </span>
      <div class="flex flex-wrap gap-2">
        {#each EXAMPLES as ex}
          <button
            type="button"
            onclick={() => loadExample(ex)}
            class="px-2.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 border border-slate-700/80 text-xs text-slate-300 transition cursor-pointer"
          >
            {ex.label}
          </button>
        {/each}
      </div>
    </div>

    {#if error}
      <div class="mb-4 rounded-xl bg-rose-500/10 border border-rose-500/30 px-4 py-3 text-sm text-rose-300">
        {error}
      </div>
    {/if}

    <form onsubmit={handleAnalyze} class="space-y-4">
      <div>
        <label for="email-subject" class="block text-xs font-medium uppercase tracking-wider text-slate-400 mb-1.5">
          Asunto del correo
        </label>
        <input
          id="email-subject"
          type="text"
          bind:value={subject}
          placeholder="Ej: URGENT: Action required on your corporate account"
          class="w-full rounded-xl bg-slate-950/80 border border-slate-700/80 px-3.5 py-2.5 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500 transition"
        />
      </div>

      <div>
        <label for="email-body" class="block text-xs font-medium uppercase tracking-wider text-slate-400 mb-1.5">
          Cuerpo del correo
        </label>
        <textarea
          id="email-body"
          rows="7"
          bind:value={body}
          placeholder="Pega aquí el texto completo del correo electrónico..."
          class="w-full rounded-xl bg-slate-950/80 border border-slate-700/80 px-3.5 py-2.5 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500 transition resize-y"
        ></textarea>
      </div>

      <!-- Casillas de links y adjuntos -->
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-1">
        <label class="flex items-center gap-3 rounded-xl bg-slate-950/60 border border-slate-800 px-4 py-3 cursor-pointer hover:border-slate-700 transition">
          <input
            type="checkbox"
            bind:checked={hasLinks}
            class="w-4 h-4 rounded border-slate-600 bg-slate-900 text-cyan-500 focus:ring-cyan-500/50 cursor-pointer"
          />
          <div>
            <span class="block text-sm font-medium text-slate-200">Contiene links</span>
            <span class="block text-[11px] text-slate-400">Enlaces externos o botones URL</span>
          </div>
        </label>

        <label class="flex items-center gap-3 rounded-xl bg-slate-950/60 border border-slate-800 px-4 py-3 cursor-pointer hover:border-slate-700 transition">
          <input
            type="checkbox"
            bind:checked={hasAttachments}
            class="w-4 h-4 rounded border-slate-600 bg-slate-900 text-cyan-500 focus:ring-cyan-500/50 cursor-pointer"
          />
          <div>
            <span class="block text-sm font-medium text-slate-200">Tiene archivos adjuntos</span>
            <span class="block text-[11px] text-slate-400">PDF, ZIP, documentos u otros</span>
          </div>
        </label>
      </div>

      <button
        type="submit"
        disabled={loading}
        class="w-full rounded-xl bg-cyan-500 hover:bg-cyan-400 disabled:opacity-60 text-slate-950 font-semibold py-3 px-4 text-sm transition shadow-lg shadow-cyan-500/20 cursor-pointer"
      >
        {loading ? 'Analizando con los modelos...' : 'Calcular probabilidad de phishing'}
      </button>
    </form>
  </section>

  <!-- Panel de resultados -->
  <section class="lg:col-span-5 bg-slate-900/75 border border-slate-800 rounded-2xl p-6 shadow-xl">
    <h2 class="text-lg font-semibold text-white mb-1">Resultado del análisis</h2>
    <p class="text-xs text-slate-400 mb-5">Salida combinada de ambos modelos entrenados</p>

    {#if !result}
      <div class="rounded-xl border border-dashed border-slate-800 bg-slate-950/40 p-8 text-center">
        <div class="w-12 h-12 rounded-full bg-slate-800/70 text-slate-400 flex items-center justify-center mx-auto mb-3">
          <svg class="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.6">
            <path stroke-linecap="round" stroke-linejoin="round" d="M21.75 6.75v10.5a2.25 2.25 0 01-2.25 2.25h-15a2.25 2.25 0 01-2.25-2.25V6.75m19.5 0A2.25 2.25 0 0019.5 4.5h-15a2.25 2.25 0 00-2.25 2.25m19.5 0v.243a2.25 2.25 0 01-1.07 1.916l-7.5 4.615a2.25 2.25 0 01-2.36 0L3.32 8.91a2.25 2.25 0 01-1.07-1.916V6.75" />
          </svg>
        </div>
        <p class="text-sm text-slate-300 font-medium">Aún no se ha evaluado ningún correo</p>
        <p class="text-xs text-slate-500 mt-1">
          Completa los campos del formulario o carga un ejemplo y presiona analizar.
        </p>
      </div>
    {:else}
      {@const risk = getRiskStyles(result.risk_level)}
      <div class="space-y-5">
        <!-- Probabilidad de phishing -->
        <div class="rounded-xl bg-slate-950/80 border border-slate-800 p-4">
          <div class="flex items-center justify-between gap-2 mb-2">
            <span class="text-xs font-medium uppercase tracking-wider text-slate-400">
              Probabilidad de Phishing
            </span>
            <span class={`px-2.5 py-0.5 rounded-full border text-[11px] font-semibold ${risk.badge}`}>
              {risk.label}
            </span>
          </div>

          <div class="flex items-baseline gap-2 mb-3">
            <span class={`text-4xl font-bold tracking-tight ${risk.text}`}>
              {result.phishing_percentage}%
            </span>
            <span class="text-xs text-slate-500 font-mono">
              (score: {result.phishing_probability})
            </span>
          </div>

          <div class="w-full h-2.5 rounded-full bg-slate-800 overflow-hidden">
            <div
              class={`h-full rounded-full transition-all duration-500 ${risk.bar}`}
              style={`width: ${Math.min(100, Math.max(2, result.phishing_percentage))}%`}
            ></div>
          </div>
        </div>

        <!-- Estrategia más probable -->
        <div class="rounded-xl bg-slate-950/80 border border-slate-800 p-4 space-y-4">
          <div>
            <span class="text-xs font-medium uppercase tracking-wider text-slate-400">
              Estrategia de Phishing más probable
            </span>
            <div class="mt-2 flex items-center gap-2.5">
              <span class="inline-flex items-center px-3 py-1 rounded-lg bg-cyan-500/15 border border-cyan-500/35 text-cyan-300 text-base font-bold">
                {result.most_probable_strategy}
              </span>
            </div>
            <p class="text-xs text-slate-400 mt-2 leading-relaxed">
              {STRATEGY_DESCRIPTIONS[result.most_probable_strategy] || ''}
            </p>
          </div>

          <!-- Distribución de estrategias -->
          <div class="pt-3 border-t border-slate-800/80 space-y-2.5">
            <span class="block text-[11px] uppercase tracking-wider text-slate-500 font-semibold">
              Distribución por estrategia
            </span>
            {#each Object.entries(result.strategy_probabilities) as [strategy, score]}
              <div>
                <div class="flex justify-between text-xs mb-1">
                  <span class={strategy === result.most_probable_strategy ? 'text-cyan-300 font-semibold' : 'text-slate-300'}>
                    {strategy}
                  </span>
                  <span class="font-mono text-slate-400">{(score * 100).toFixed(1)}%</span>
                </div>
                <div class="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden">
                  <div
                    class={`h-full rounded-full ${
                      strategy === result.most_probable_strategy ? 'bg-cyan-400' : 'bg-slate-600'
                    }`}
                    style={`width: ${(score * 100).toFixed(1)}%`}
                  ></div>
                </div>
              </div>
            {/each}
          </div>
        </div>

        {#if result.unsupervised_profile?.nombre_grupo}
          <div class="rounded-xl bg-slate-950/60 border border-slate-800/90 p-3.5 text-xs space-y-1">
            <div class="flex items-center justify-between gap-2">
              <span class="text-[11px] uppercase tracking-wider font-semibold text-slate-400">
                Cluster de contenido (Etapa 2 no supervisada)
              </span>
              {#if result.unsupervised_profile.mixto}
                <span class="px-2 py-0.5 rounded-full bg-amber-500/15 border border-amber-500/30 text-[10px] text-amber-300">
                  Correo mixto
                </span>
              {/if}
            </div>
            <p class="text-slate-200 font-medium">{result.unsupervised_profile.nombre_grupo}</p>
            <p class="text-[11px] text-slate-500">
              Oraciones analizadas: {result.unsupervised_profile.n_oraciones} · Fuera de dominio: {result.unsupervised_profile.n_fuera_de_dominio}
            </p>
          </div>
        {/if}

        <div class="rounded-xl bg-slate-800/40 border border-slate-800 px-3.5 py-2.5 text-[11px] text-slate-400 leading-relaxed">
          <div><strong class="text-slate-300">Etapa 1:</strong> {result.models_info?.probability_model}</div>
          <div><strong class="text-slate-300">Etapa 2:</strong> {result.models_info?.strategy_model}</div>
        </div>
      </div>
    {/if}
  </section>
</div>
