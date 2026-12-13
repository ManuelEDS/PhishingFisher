<script>
  import { api } from '../lib/api.js'

  let { onAuthenticated } = $props()

  let mode = $state('login')
  let loading = $state(false)
  let error = $state('')

  // Campos de login
  let loginEmail = $state('')
  let loginPassword = $state('')

  // Campos de registro
  let regFullName = $state('')
  let regEmail = $state('')
  let regPassword = $state('')
  let regConfirmPassword = $state('')

  function switchMode(nextMode) {
    mode = nextMode
    error = ''
  }

  async function handleLogin(event) {
    event.preventDefault()
    error = ''
    loading = true
    try {
      const response = await api.login({
        email: loginEmail,
        password: loginPassword,
      })
      onAuthenticated(response.user)
    } catch (err) {
      error = err.message || 'No se pudo iniciar sesión.'
    } finally {
      loading = false
    }
  }

  async function handleRegister(event) {
    event.preventDefault()
    error = ''

    if (regPassword !== regConfirmPassword) {
      error = 'Las contraseñas no coinciden.'
      return
    }

    loading = true
    try {
      const response = await api.register({
        full_name: regFullName,
        email: regEmail,
        password: regPassword,
      })
      onAuthenticated(response.user)
    } catch (err) {
      error = err.message || 'No se pudo completar el registro.'
    } finally {
      loading = false
    }
  }
</script>

<div class="min-h-screen flex items-center justify-center px-4 py-12 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-slate-900 via-slate-950 to-slate-950">
  <div class="w-full max-w-md">
    <!-- Cabecera de marca -->
    <div class="text-center mb-8">
      <div class="inline-flex items-center justify-center w-14 h-14 rounded-2xl bg-cyan-500/10 border border-cyan-500/30 text-cyan-400 mb-4 shadow-lg shadow-cyan-500/10">
        <svg class="w-7 h-7" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8">
          <path stroke-linecap="round" stroke-linejoin="round" d="M9 12.75L11.25 15 15 9.75m-3-7.036A11.959 11.959 0 013.598 6 11.99 11.99 0 003 9.749c0 5.592 3.824 10.29 9 11.623 5.176-1.332 9-6.03 9-11.622 0-1.31-.21-2.571-.598-3.751h-.152c-3.196 0-6.1-1.248-8.25-3.285z" />
        </svg>
      </div>
      <h1 class="text-3xl font-bold tracking-tight text-white">Phishing Fisher</h1>
      <p class="text-slate-400 mt-2 text-sm">
        Plataforma de análisis de correos sospechosos y detección de ingeniería social
      </p>
    </div>

    <!-- Tarjeta principal -->
    <div class="bg-slate-900/80 backdrop-blur-xl border border-slate-800 rounded-2xl shadow-2xl overflow-hidden">
      <!-- Tabs Login / Registro -->
      <div class="grid grid-cols-2 border-b border-slate-800 bg-slate-900/50">
        <button
          type="button"
          onclick={() => switchMode('login')}
          class={`py-3.5 text-sm font-semibold transition-colors cursor-pointer ${
            mode === 'login'
              ? 'text-cyan-400 border-b-2 border-cyan-400 bg-slate-800/40'
              : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          Iniciar sesión
        </button>
        <button
          type="button"
          onclick={() => switchMode('register')}
          class={`py-3.5 text-sm font-semibold transition-colors cursor-pointer ${
            mode === 'register'
              ? 'text-cyan-400 border-b-2 border-cyan-400 bg-slate-800/40'
              : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          Registrarse
        </button>
      </div>

      <div class="p-6 sm:p-7">
        {#if error}
          <div class="mb-5 rounded-xl bg-rose-500/10 border border-rose-500/30 px-4 py-3 text-sm text-rose-300">
            {error}
          </div>
        {/if}

        {#if mode === 'login'}
          <form onsubmit={handleLogin} class="space-y-4">
            <div>
              <label for="login-email" class="block text-xs font-medium uppercase tracking-wider text-slate-400 mb-1.5">
                Correo electrónico
              </label>
              <input
                id="login-email"
                type="email"
                required
                bind:value={loginEmail}
                placeholder="correo@ejemplo.com"
                class="w-full rounded-xl bg-slate-950/70 border border-slate-700/80 px-3.5 py-2.5 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500 transition"
              />
            </div>

            <div>
              <label for="login-password" class="block text-xs font-medium uppercase tracking-wider text-slate-400 mb-1.5">
                Contraseña
              </label>
              <input
                id="login-password"
                type="password"
                required
                bind:value={loginPassword}
                placeholder="••••••••"
                class="w-full rounded-xl bg-slate-950/70 border border-slate-700/80 px-3.5 py-2.5 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500 transition"
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              class="w-full mt-2 rounded-xl bg-cyan-500 hover:bg-cyan-400 disabled:opacity-60 text-slate-950 font-semibold py-2.5 px-4 text-sm transition shadow-lg shadow-cyan-500/20 cursor-pointer"
            >
              {loading ? 'Ingresando...' : 'Entrar a la plataforma'}
            </button>
          </form>
        {:else}
          <form onsubmit={handleRegister} class="space-y-4">
            <div>
              <label for="reg-fullname" class="block text-xs font-medium uppercase tracking-wider text-slate-400 mb-1.5">
                Nombre completo
              </label>
              <input
                id="reg-fullname"
                type="text"
                required
                bind:value={regFullName}
                placeholder="Ana López"
                class="w-full rounded-xl bg-slate-950/70 border border-slate-700/80 px-3.5 py-2.5 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500 transition"
              />
            </div>

            <div>
              <label for="reg-email" class="block text-xs font-medium uppercase tracking-wider text-slate-400 mb-1.5">
                Correo electrónico
              </label>
              <input
                id="reg-email"
                type="email"
                required
                bind:value={regEmail}
                placeholder="ana@empresa.com"
                class="w-full rounded-xl bg-slate-950/70 border border-slate-700/80 px-3.5 py-2.5 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500 transition"
              />
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
              <div>
                <label for="reg-password" class="block text-xs font-medium uppercase tracking-wider text-slate-400 mb-1.5">
                  Contraseña
                </label>
                <input
                  id="reg-password"
                  type="password"
                  required
                  minlength="6"
                  bind:value={regPassword}
                  placeholder="Mín. 6 caracteres"
                  class="w-full rounded-xl bg-slate-950/70 border border-slate-700/80 px-3.5 py-2.5 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500 transition"
                />
              </div>

              <div>
                <label for="reg-confirm" class="block text-xs font-medium uppercase tracking-wider text-slate-400 mb-1.5">
                  Confirmar
                </label>
                <input
                  id="reg-confirm"
                  type="password"
                  required
                  minlength="6"
                  bind:value={regConfirmPassword}
                  placeholder="Repite contraseña"
                  class="w-full rounded-xl bg-slate-950/70 border border-slate-700/80 px-3.5 py-2.5 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500 transition"
                />
              </div>
            </div>

            <p class="text-xs text-slate-400">
              Acceso inmediato sin verificación de correo. Tu API Key se generará automáticamente al registrarte.
            </p>

            <button
              type="submit"
              disabled={loading}
              class="w-full rounded-xl bg-cyan-500 hover:bg-cyan-400 disabled:opacity-60 text-slate-950 font-semibold py-2.5 px-4 text-sm transition shadow-lg shadow-cyan-500/20 cursor-pointer"
            >
              {loading ? 'Creando cuenta...' : 'Crear cuenta y generar API Key'}
            </button>
          </form>
        {/if}
      </div>
    </div>
  </div>
</div>
