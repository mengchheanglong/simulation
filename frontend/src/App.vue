<template>
  <div class="app-shell">
    <header class="navbar">
      <RouterLink class="nav-brand" to="/">SIMULATION LAYER</RouterLink>
      <div class="nav-center">
        <span class="step-badge">V0</span>
        <span class="step-name">Copied-state decision support</span>
      </div>
      <nav class="nav-links">
        <RouterLink to="/">Overview</RouterLink>
        <RouterLink to="/new">New Run</RouterLink>
        <RouterLink to="/history">History</RouterLink>
      </nav>
    </header>

    <main class="main-content">
      <RouterView />
    </main>
  </div>
</template>
