<template>
  <section class="page-stack run-builder-page">
    <header class="page-header">
      <div class="tag-row">
        <span class="orange-tag">PACKET AUTHORING</span>
        <span class="version-text">MINIMAL MODE</span>
      </div>
      <h1>Guided minimal packet</h1>
      <p>Keep the input small: one decision question, two to five candidate paths, explicit assumptions, and calibration enabled.</p>
    </header>

    <form class="dashboard-section packet-dashboard" @submit.prevent="launchRun">
      <section class="left-panel">
        <div class="panel-header">
          <span class="status-dot">■</span> INPUT PARAMETERS
        </div>

        <h2 class="section-title">Decision packet</h2>
        <p class="section-desc">
          This is the human-editable surface for the same JSON packet contract.
          The frontend does not invent alternate simulation logic.
        </p>

        <div class="steps-container">
          <div class="steps-header">
            <span class="diamond-icon">◇</span> AUTHORING SEQUENCE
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

        <div class="scenario-toolbar">
          <div>
            <div class="panel-header compact">
              <span class="status-dot">■</span> CANDIDATE PATHS
            </div>
            <h2 class="section-title small">Compare bounded options</h2>
          </div>
          <button type="button" class="button" :disabled="packet.scenarios.length >= 5" @click="addScenario">
            Add scenario
          </button>
        </div>

        <article v-for="(scenario, index) in packet.scenarios" :key="scenario.scenario_id" class="project-card scenario-card">
          <div class="card-header">
            <span class="card-id">SCENARIO {{ String(index + 1).padStart(2, '0') }}</span>
            <button type="button" class="remove-btn" :disabled="packet.scenarios.length <= 2" @click="removeScenario(index)">×</button>
          </div>
          <label>
            Label
            <input v-model="scenario.label" @input="syncJson" />
          </label>
          <label>
            Description
            <textarea v-model="scenario.description" rows="3" @input="syncJson"></textarea>
          </label>
          <label>
            Core assumption
            <input v-model="scenario.assumptions[0]" @input="syncJson" />
          </label>
        </article>
      </section>

      <aside class="right-panel">
        <div class="console-box">
          <div class="console-section">
            <div class="console-header">
              <span class="console-label">RUN SETTINGS</span>
              <span class="console-meta">LOCAL ONLY</span>
            </div>
            <label>
              Run ID
              <input v-model="runId" placeholder="run_20260423_product_focus" />
            </label>
          </div>

          <div class="console-divider">
            <span>DECISION QUESTION</span>
          </div>

          <div class="console-section">
            <label>
              Question
              <textarea v-model="packet.goal.decision_question" rows="4" @input="syncJson"></textarea>
            </label>
            <div class="split-fields">
              <label>
                Time horizon
                <input v-model="packet.goal.time_horizon" @input="syncJson" />
              </label>
              <label>
                Confidence target
                <input v-model="confidenceTarget" @input="syncJson" />
              </label>
            </div>
          </div>

          <div class="console-divider">
            <span>PACKET JSON</span>
          </div>

          <div class="console-section">
            <div class="input-wrapper">
              <textarea v-model="packetJson" class="code-input json-editor" spellcheck="false"></textarea>
              <div class="model-badge">simulation_layer.contracts</div>
            </div>
          </div>

          <div class="console-section btn-section">
            <div class="button-row">
              <button type="button" class="button" @click="applyJson">Apply JSON</button>
              <button type="button" class="button" @click="resetTemplate">Reset template</button>
            </div>
            <button type="submit" class="start-engine-btn" :disabled="launching">
              <span>{{ launching ? 'Launching...' : 'Launch run' }}</span>
              <span class="btn-arrow">→</span>
            </button>
            <p v-if="error" class="error-text">{{ error }}</p>
          </div>
        </div>
      </aside>
    </form>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import { createRun, getMinimalPacketTemplate } from '@/api'

const router = useRouter()
const runId = ref('')
const packet = ref({ goal: {}, scenarios: [] })
const packetJson = ref('')
const launching = ref(false)
const error = ref('')

const workflowSteps = [
  { key: 'packet', no: '01', label: 'Packet', detail: 'Minimal copied-state input' },
  { key: 'run', no: '02', label: 'Run', detail: 'Existing CLI-backed engine' },
  { key: 'brief', no: '03', label: 'Brief', detail: 'Primary operator output' },
  { key: 'drilldown', no: '04', label: 'Drilldown', detail: 'Optional evidence surfaces' },
]

const confidenceTarget = computed({
  get() {
    return packet.value.scoring_framework?.confidence_target || ''
  },
  set(value) {
    packet.value.scoring_framework = packet.value.scoring_framework || {}
    packet.value.scoring_framework.confidence_target = value
  },
})

function clone(value) {
  return JSON.parse(JSON.stringify(value))
}

function syncJson() {
  packetJson.value = JSON.stringify(packet.value, null, 2)
}

function applyJson() {
  try {
    packet.value = JSON.parse(packetJson.value)
    normalizePacket()
    syncJson()
    error.value = ''
  } catch (exc) {
    error.value = `Invalid JSON: ${exc.message}`
  }
}

function normalizePacket() {
  packet.value.goal = packet.value.goal || {}
  packet.value.scenarios = Array.isArray(packet.value.scenarios) ? packet.value.scenarios : []
  packet.value.scenarios.forEach((scenario, index) => {
    scenario.scenario_id = scenario.scenario_id || `scenario_${index + 1}`
    scenario.assumptions = Array.isArray(scenario.assumptions) ? scenario.assumptions : ['']
  })
}

function addScenario() {
  packet.value.scenarios.push({
    scenario_id: `scenario_${packet.value.scenarios.length + 1}`,
    label: 'New candidate path',
    description: 'Describe the bounded plan to compare.',
    assumptions: ['State the main assumption this path depends on.'],
  })
  syncJson()
}

function removeScenario(index) {
  packet.value.scenarios.splice(index, 1)
  syncJson()
}

async function resetTemplate() {
  const template = await getMinimalPacketTemplate()
  packet.value = clone(template)
  normalizePacket()
  syncJson()
}

async function launchRun() {
  error.value = ''
  launching.value = true
  try {
    applyJson()
    if (error.value) {
      return
    }
    const run = await createRun({
      run_id: runId.value || undefined,
      packet: packet.value,
      with_calibration: true,
      enable_external_actors: false,
    })
    await router.push(`/runs/${run.run_id}`)
  } catch (exc) {
    error.value = exc.response?.data?.error || exc.message
  } finally {
    launching.value = false
  }
}

onMounted(resetTemplate)
</script>
