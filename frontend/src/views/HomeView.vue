<template>
  <div class="home-container">
    <section class="hero-section">
      <div class="hero-left">
        <div class="tag-row">
          <span class="orange-tag">DECISION SUPPORT</span>
          <span class="version-text">STANDALONE FRONTEND / V0</span>
        </div>

        <h1 class="main-title">
          Operator-first<br />
          <span class="gradient-text">simulation review</span>
        </h1>

        <div class="hero-desc">
          <p>
            Turn copied-state Simulation Layer artifacts into one readable operator path:
            packet in, local run, operator brief first, optional evidence drilldown after.
          </p>
          <p class="slogan-text">
            Artifacts over authority. Validation before commitment<span class="blinking-cursor">_</span>
          </p>
        </div>

        <div class="hero-actions">
          <RouterLink class="button primary" to="/new">Start a minimal run</RouterLink>
          <RouterLink class="button" to="/history">Open run history</RouterLink>
        </div>

        <div class="decoration-square"></div>
      </div>

      <div class="hero-right">
        <div class="logo-container">
          <div class="simulation-logo" aria-label="Simulation Layer visual mark">
            <span class="logo-core">SL</span>
            <span class="logo-line line-a"></span>
            <span class="logo-line line-b"></span>
            <span class="logo-node node-a"></span>
            <span class="logo-node node-b"></span>
            <span class="logo-node node-c"></span>
          </div>
        </div>

        <RouterLink class="scroll-down-btn" to="/new">→</RouterLink>
      </div>
    </section>

    <section class="dashboard-section">
      <div class="left-panel">
        <div class="panel-header">
          <span class="status-dot">■</span> SYSTEM STATUS
        </div>

        <h2 class="section-title">Ready for bounded review</h2>
        <p class="section-desc">
          The frontend wraps the existing local run path. It does not add live execution,
          hidden autonomy, or a second orchestration layer.
        </p>

        <div class="metrics-row">
          <div class="metric-card">
            <div class="metric-value">1</div>
            <div class="metric-label">primary brief</div>
          </div>
          <div class="metric-card">
            <div class="metric-value">2-5</div>
            <div class="metric-label">candidate paths</div>
          </div>
        </div>

        <div class="steps-container">
          <div class="steps-header">
            <span class="diamond-icon">◇</span> WORKFLOW SEQUENCE
          </div>
          <div class="workflow-list">
            <div v-for="step in workflowSteps" :key="step.key" class="workflow-item">
              <span class="step-num">{{ step.no }}</span>
              <div class="step-info">
                <div class="step-title">{{ step.label }}</div>
                <div class="step-desc">{{ step.detail }}</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="right-panel">
        <div class="console-box">
          <div class="console-section">
            <div class="console-header">
              <span class="console-label">RECENT RUNS</span>
              <span class="console-meta">LOCAL ARTIFACTS</span>
            </div>
            <div v-if="latestCompletedRun" class="result-callout">
              <span class="result-kicker">Latest completed result</span>
              <strong>{{ latestCompletedRun.decision_question || latestCompletedRun.run_id }}</strong>
              <small>{{ latestCompletedRun.recommended_path_label || 'Operator brief ready' }}</small>
              <RouterLink class="button primary" :to="`/runs/${latestCompletedRun.run_id}/brief`">
                Open operator brief
              </RouterLink>
            </div>
          </div>

          <div class="console-divider">
            <span>OPERATOR PATH</span>
          </div>

          <div class="console-section">
            <div class="run-list">
              <div v-if="loading" class="empty-state">Loading runs...</div>
              <div v-else-if="apiError" class="error-text">{{ apiError }}</div>
              <div v-else-if="runs.length === 0" class="empty-state">
                No runs yet. Start from the guided minimal packet.
              </div>
              <template v-else>
                <RouterLink v-for="run in runs" :key="run.run_id" class="run-row" :to="runLink(run)">
                  <span>
                    <strong>{{ run.decision_question || run.run_id }}</strong>
                    <small>{{ run.recommended_path_label || 'Brief pending' }}</small>
                  </span>
                  <em :class="`status ${run.status}`">{{ run.status }}</em>
                </RouterLink>
              </template>
            </div>
          </div>

          <div class="console-section btn-section">
            <RouterLink class="start-engine-btn" to="/new">
              <span>Create packet</span>
              <span class="btn-arrow">→</span>
            </RouterLink>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'

import { getRuns } from '@/api'

const loading = ref(true)
const runs = ref([])
const apiError = ref('')

const latestCompletedRun = computed(() =>
  runs.value.find((run) => run.status === 'completed' && run.has_operator_brief),
)

const workflowSteps = [
  { key: 'packet', no: '01', label: 'Packet', detail: 'Author bounded copied-state input' },
  { key: 'run', no: '02', label: 'Run', detail: 'Launch existing local engine' },
  { key: 'brief', no: '03', label: 'Brief', detail: 'Read recommendation first' },
  { key: 'drilldown', no: '04', label: 'Drilldown', detail: 'Inspect risk, calibration, bundle' },
]

function runLink(run) {
  return run.status === 'completed' && run.has_operator_brief
    ? `/runs/${run.run_id}/brief`
    : `/runs/${run.run_id}`
}

onMounted(async () => {
  try {
    runs.value = await getRuns()
    apiError.value = ''
  } catch (exc) {
    apiError.value = `Cannot load runs from the local adapter: ${exc.response?.data?.error || exc.message}`
  } finally {
    loading.value = false
  }
})
</script>
