<template>
  <section class="page-stack">
    <header class="page-header">
      <div class="tag-row">
        <span class="orange-tag">HISTORY</span>
        <span class="version-text">CROSS-RUN REVIEW</span>
      </div>
      <h1>Cross-run review</h1>
      <p>Use this only after multiple completed runs exist. The default path is still one run to one brief.</p>
    </header>

    <div class="dashboard-section">
      <section class="left-panel">
        <div class="panel-header">
          <span class="status-dot">■</span> COMPLETED RUNS
        </div>
        <h2 class="section-title">Select runs</h2>
        <p class="section-desc">
          Build history from one or more completed bundles. Compare only when at least two completed runs exist.
        </p>

        <div v-if="loading" class="empty-state">Loading runs...</div>
        <div v-else-if="error" class="error-text">{{ error }}</div>
        <div v-else-if="completedRuns.length === 0" class="empty-state">No completed runs are available yet.</div>

        <div v-else>
          <label v-for="run in completedRuns" :key="run.run_id" class="check-row">
            <input v-model="selectedRunIds" type="checkbox" :value="run.run_id" />
            <span>
              <strong>{{ run.decision_question || run.run_id }}</strong>
              <small>{{ run.recommended_path_label || run.run_id }}</small>
            </span>
          </label>
        </div>
        <div class="button-row">
          <button class="button" :disabled="selectedRunIds.length < 1" @click="buildSelectedHistory">Build history</button>
          <button class="button primary" :disabled="selectedRunIds.length < 2" @click="compareSelectedRuns">Compare runs</button>
        </div>
      </section>

      <aside class="right-panel">
        <div class="console-box">
          <div class="console-section">
            <div class="console-header">
              <span class="console-label">OUTPUT</span>
              <span class="console-meta">JSON ARTIFACT VIEW</span>
            </div>
            <pre>{{ JSON.stringify(output, null, 2) }}</pre>
          </div>
        </div>
      </aside>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'

import { buildHistory, compareRuns, getRuns } from '@/api'

const runs = ref([])
const selectedRunIds = ref([])
const output = ref({})
const loading = ref(true)
const error = ref('')

const completedRuns = computed(() => runs.value.filter((run) => run.status === 'completed' && run.has_operator_brief))

async function buildSelectedHistory() {
  try {
    output.value = await buildHistory(selectedRunIds.value)
    error.value = ''
  } catch (exc) {
    error.value = exc.response?.data?.error || exc.message
  }
}

async function compareSelectedRuns() {
  try {
    output.value = await compareRuns(selectedRunIds.value)
    error.value = ''
  } catch (exc) {
    error.value = exc.response?.data?.error || exc.message
  }
}

onMounted(async () => {
  try {
    runs.value = await getRuns()
  } catch (exc) {
    error.value = exc.response?.data?.error || exc.message
  } finally {
    loading.value = false
  }
})
</script>
