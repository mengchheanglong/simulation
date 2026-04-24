<template>
  <section class="page-stack">
    <RunTabs :run-id="runId" />
    <header class="page-header">
      <div class="tag-row">
        <span class="orange-tag">RUN MONITOR</span>
        <span class="version-text">LOCAL ADAPTER</span>
      </div>
      <h1>{{ runId }}</h1>
      <p>The local adapter is waiting on the existing Simulation Layer engine. No live execution is triggered.</p>
    </header>

    <div class="dashboard-section">
      <section class="left-panel">
        <div class="panel-header">
          <span class="status-dot">■</span> RUN STATE
        </div>
        <h2 class="section-title">{{ state?.status || 'Loading' }}</h2>
        <p class="section-desc">
          The run state is read from local artifacts under the run directory. Completion redirects to the operator brief.
        </p>

        <div class="metrics-row">
          <div class="metric-card">
            <div class="metric-value">{{ run?.has_operator_brief ? 'YES' : 'NO' }}</div>
            <div class="metric-label">brief ready</div>
          </div>
          <div class="metric-card">
            <div class="metric-value">{{ state?.with_calibration ? 'ON' : 'OFF' }}</div>
            <div class="metric-label">calibration</div>
          </div>
        </div>

        <div class="steps-container">
          <div class="steps-header">
            <span class="diamond-icon">◇</span> RUN SEQUENCE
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
      </section>

      <aside class="right-panel">
        <div class="console-box">
          <div class="console-section">
            <div class="console-header">
              <span class="console-label">RUN MONITOR</span>
              <span class="console-meta">{{ state?.updated_at || 'PENDING' }}</span>
            </div>
            <SystemMonitor title="Local state" :lines="monitorLines" />
          </div>

          <div class="console-divider">
            <span>ARTIFACTS</span>
          </div>

          <div class="console-section">
            <ArtifactChecklist :artifacts="artifacts" />
          </div>
        </div>
      </aside>
    </div>

    <section v-if="loadError" class="panel danger-panel">
      <p class="eyebrow">Adapter error</p>
      <h2>{{ loadError }}</h2>
    </section>

    <section v-if="state?.error" class="panel danger-panel">
      <p class="eyebrow">Failure</p>
      <h2>{{ state.error }}</h2>
      <pre>{{ state.traceback }}</pre>
    </section>
  </section>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import ArtifactChecklist from '@/components/ArtifactChecklist.vue'
import RunTabs from '@/components/RunTabs.vue'
import SystemMonitor from '@/components/SystemMonitor.vue'
import { getRun, getRunStatus } from '@/api'

const props = defineProps({
  runId: {
    type: String,
    required: true,
  },
})

const router = useRouter()
const run = ref(null)
const state = ref(null)
const loadError = ref('')
let timer = null

const workflowSteps = computed(() => [
  { key: 'packet', no: '01', label: 'Packet', detail: 'Saved as packet.json' },
  { key: 'run', no: '02', label: 'Run', detail: state.value?.status || 'Queued' },
  { key: 'brief', no: '03', label: 'Brief', detail: run.value?.has_operator_brief ? 'Ready to read' : 'Open first after completion' },
  { key: 'drilldown', no: '04', label: 'Drilldown', detail: 'Optional artifacts' },
])

const monitorLines = computed(() => [
  { label: 'Status', value: state.value?.status || 'unknown' },
  { label: 'Started', value: state.value?.started_at || 'pending' },
  { label: 'Updated', value: state.value?.updated_at || 'pending' },
  { label: 'Calibration', value: state.value?.with_calibration ? 'enabled' : 'disabled' },
])

const artifacts = computed(() => [
  { name: 'brief', label: 'Operator brief', available: Boolean(run.value?.has_operator_brief), to: `/runs/${props.runId}/brief` },
  { name: 'analysis', label: 'Decision analysis', available: Boolean(run.value?.has_operator_brief), to: `/runs/${props.runId}/analysis` },
  { name: 'calibration', label: 'Calibration', available: Boolean(run.value?.has_calibration_follow_up), to: `/runs/${props.runId}/calibration` },
  { name: 'bundle', label: 'Bundle', available: Boolean(run.value?.has_operator_brief), to: `/runs/${props.runId}/bundle` },
])

async function refresh() {
  try {
    run.value = await getRun(props.runId)
    state.value = await getRunStatus(props.runId)
    loadError.value = ''
    if (state.value.status === 'completed' && run.value?.has_operator_brief) {
      stopPolling()
      setTimeout(() => router.push(`/runs/${props.runId}/brief`), 700)
    }
  } catch (exc) {
    loadError.value = exc.response?.data?.error || exc.message
  }
}

function stopPolling() {
  if (timer) {
    clearInterval(timer)
    timer = null
  }
}

onMounted(() => {
  refresh()
  timer = setInterval(refresh, 1500)
})

onUnmounted(stopPolling)
</script>
