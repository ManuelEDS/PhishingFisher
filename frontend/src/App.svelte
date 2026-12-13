<script>
  import { onMount } from 'svelte'
  import { api, ensureCsrfCookie } from './lib/api.js'
  import AuthPage from './components/AuthPage.svelte'
  import AnalyzerView from './components/AnalyzerView.svelte'
  import ProfileView from './components/ProfileView.svelte'

  let initializing = $state(true)
  let user = $state(null)
  let activeView = $state('analyzer') // 'analyzer' | 'profile'
  let loggingOut = $state(false)
  let mobileMenuOpen = $state(false)

  onMount(async () => {
    try {
      await ensureCsrfCookie()
      const data = await api.getProfile()
      user = data.user
    } catch {
      user = null
    } finally {
      initializing = false
    }
  })

  function handleAuthenticated(authenticatedUser) {
    user = authenticatedUser
    activeView = 'analyzer'
  }

  function handleUserUpdated(updatedUser) {
    user = updatedUser
  }

  function selectView(view) {
    activeView = view
    mobileMenuOpen = false
  }

  async function handleLogout() {
    loggingOut = true
    try {
      await api.logout()
    } catch {
      // incluso si la sesión expiró, limpiamos el estado local
    } finally {
      user = null
      loggingOut = false
      mobileMenuOpen = false
    }
  }
</script>

{#if initializing}
  <div class="min-h-screen flex items-center justify-center bg-slate-950 text-slate-400 text-sm">
    Cargando Phishing Fisher...
  </div>
{:else if !user}
  <AuthPage onAuthenticated={handleAuthenticated} />
{:else}
  <div class="min-h-screen bg-slate-950 text-slate-100 flex flex-col md:flex-row">
    <!-- Barra superior solo para móviles -->
    <header class="md:hidden sticky top-0 z-20 flex items-center justify-between px-4 h-14 border-b border-slate-800 bg-slate-950/90 backdrop-blur-xl">
      <div class="flex items-center gap-2.5">
        <div class="w-8 h-8 rounded-lg bg-cyan-500/15 border border-cyan-500/30 text-cyan-400 flex items-center justify-center">
          <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8">
            <path stroke-linecap="round" stroke-linejoin="round" d="M9 12.75L11.25 15 15 9.75m-3-7.036A11.959 11.959 0 013.598 6 11.99 11.99 0 003 9.749c0 5.592 3.824 10.29 9 11.623 5.176-1.332 9-6.03 9-11.622 0-1.31-.21-2.571-.598-3.751h-.152c-3.196 0-6.1-1.248-8.25-3.285z" />
          </svg>
        </div>
        <span class="font-bold text-white tracking-tight text-sm">Phishing Fisher</span>
      </div>
      <button
        type="button"
        onclick={() => (mobileMenuOpen = !mobileMenuOpen)}
        aria-label="Abrir menú"
        class="p-2 rounded-lg bg-slate-900 border border-slate-800 text-slate-300 hover:text-white cursor-pointer"
      >
        <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8">
          {#if mobileMenuOpen}
            <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12" />
          {:else}
            <path stroke-linecap="round" stroke-linejoin="round" d="M3.75 6.75h16.5M3.75 12h16.5m-16.5 5.25h16.5" />
          {/if}
        </svg>
      </button>
    </header>

    <!-- Backdrop móvil -->
    {#if mobileMenuOpen}
      <button
        type="button"
        aria-label="Cerrar menú"
        onclick={() => (mobileMenuOpen = false)}
        class="md:hidden fixed inset-0 z-30 bg-slate-950/70 backdrop-blur-xs"
      ></button>
    {/if}

    <!-- Sidebar izquierdo -->
    <aside
      class={`fixed md:sticky top-0 left-0 z-40 h-screen w-68 shrink-0 border-r border-slate-800/80 bg-slate-900/95 md:bg-slate-900/60 backdrop-blur-xl flex flex-col justify-between transition-transform duration-200 ${
        mobileMenuOpen ? 'translate-x-0' : '-translate-x-full md:translate-x-0'
      }`}
    >
      <div class="p-5">
        <!-- Marca -->
        <div class="flex items-center gap-3 pb-6 border-b border-slate-800/80">
          <div class="w-10 h-10 rounded-xl bg-cyan-500/15 border border-cyan-500/30 text-cyan-400 flex items-center justify-center shrink-0">
            <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8">
              <path stroke-linecap="round" stroke-linejoin="round" d="M9 12.75L11.25 15 15 9.75m-3-7.036A11.959 11.959 0 013.598 6 11.99 11.99 0 003 9.749c0 5.592 3.824 10.29 9 11.623 5.176-1.332 9-6.03 9-11.622 0-1.31-.21-2.571-.598-3.751h-.152c-3.196 0-6.1-1.248-8.25-3.285z" />
            </svg>
          </div>
          <div>
            <span class="block font-bold text-white tracking-tight leading-tight">Phishing Fisher</span>
            <span class="inline-block mt-1 text-[11px] px-2 py-0.5 rounded-full bg-slate-800 text-slate-400 border border-slate-700">
              2 Modelos ML
            </span>
          </div>
        </div>

        <!-- Opciones de navegación -->
        <div class="mt-6">
          <p class="px-3 mb-2 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
            Navegación
          </p>
          <nav class="space-y-1.5">
            <button
              type="button"
              onclick={() => selectView('analyzer')}
              class={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition cursor-pointer ${
                activeView === 'analyzer'
                  ? 'bg-cyan-500/15 text-cyan-300 border border-cyan-500/30 shadow-sm'
                  : 'text-slate-300 hover:bg-slate-800/70 hover:text-white border border-transparent'
              }`}
            >
              <svg class="w-5 h-5 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8">
                <path stroke-linecap="round" stroke-linejoin="round" d="M21.75 6.75v10.5a2.25 2.25 0 01-2.25 2.25h-15a2.25 2.25 0 01-2.25-2.25V6.75m19.5 0A2.25 2.25 0 0019.5 4.5h-15a2.25 2.25 0 00-2.25 2.25m19.5 0v.243a2.25 2.25 0 01-1.07 1.916l-7.5 4.615a2.25 2.25 0 01-2.36 0L3.32 8.91a2.25 2.25 0 01-1.07-1.916V6.75" />
              </svg>
              <span>Evaluar Correo</span>
            </button>

            <button
              type="button"
              onclick={() => selectView('profile')}
              class={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition cursor-pointer ${
                activeView === 'profile'
                  ? 'bg-cyan-500/15 text-cyan-300 border border-cyan-500/30 shadow-sm'
                  : 'text-slate-300 hover:bg-slate-800/70 hover:text-white border border-transparent'
              }`}
            >
              <svg class="w-5 h-5 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8">
                <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 5.25a3 3 0 013 3m3 0a6 6 0 01-7.029 5.912c-.563-.097-1.159.026-1.563.43L10.5 17.25H8.25v2.25H6v2.25H2.25v-2.818c0-.597.237-1.17.659-1.591l6.499-6.499c.404-.404.527-1 .43-1.563A6 6 0 1121.75 8.25z" />
              </svg>
              <span>Cuenta y API Key</span>
            </button>
          </nav>
        </div>
      </div>

      <!-- Pie del sidebar: usuario + cerrar sesión -->
      <div class="p-4 border-t border-slate-800/80 bg-slate-950/40 space-y-3">
        <div class="px-2">
          <p class="text-sm font-medium text-slate-100 truncate">{user.full_name || 'Usuario'}</p>
          <p class="text-xs text-slate-400 truncate">{user.email}</p>
        </div>
        <button
          type="button"
          onclick={handleLogout}
          disabled={loggingOut}
          class="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 border border-slate-700/80 text-xs font-medium text-slate-300 transition cursor-pointer"
        >
          <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8">
            <path stroke-linecap="round" stroke-linejoin="round" d="M15.75 9V5.25A2.25 2.25 0 0013.5 3h-6a2.25 2.25 0 00-2.25 2.25v13.5A2.25 2.25 0 007.5 21h6a2.25 2.25 0 002.25-2.25V15m3 0l3-3m0 0l-3-3m3 3H9" />
          </svg>
          <span>{loggingOut ? 'Saliendo...' : 'Cerrar sesión'}</span>
        </button>
      </div>
    </aside>

    <!-- Contenido principal -->
    <main class="flex-1 min-w-0 px-4 sm:px-8 py-8">
      <div class="max-w-5xl mx-auto">
        {#if activeView === 'analyzer'}
          <AnalyzerView />
        {:else}
          <ProfileView {user} onUserUpdated={handleUserUpdated} />
        {/if}
      </div>
    </main>
  </div>
{/if}
