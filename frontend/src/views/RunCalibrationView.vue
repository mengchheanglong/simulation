<template>
  <section class="page-stack">
    <RunTabs :run-id="runId" />
    <header class="page-header">
      <div class="tag-row">
        <span class="orange-tag">CALIBRATION</span>
        <span class="version-text">OBSERVED OUTCOMES</span>
      </div>
      <h1>Compare projected signals against observed outcomes.</h1>
      <p>Calibration improves future decision support; it does not turn simulated output into authority.</p>
    </header>

    <div class="dashboard-section">
      <section class="left-panel">
        <div class="panel-header">
          <span class="status-dot">■</span> FOLLOW-UP
        </div>
        <h2 class="section-title">Recommended observation work</h2>
        <p class="section-desc">
          Use this after reality produces evidence. The calibration update writes local artifacts only.
        </p>
        <pre>{{ JSON.stringify(followUp, null, 2) }}</pre>
      </section>

      <aside class="right-panel">
        <form class="console-box" @submit.prevent="submitOutcomes">
          <div class="console-section">
            <div class="console-header">
              <span class="console-label">OBSERVED OUTCOMES</span>
              <span class="console-meta">JSON ARRAY</span>
            </div>
            <div class="input-wrapper">
              <textarea v-model="observedJson" class="code-input json-editor" spellcheck="false"></textarea>
              <div class="model-badge">calibration_records</div>
            </div>
          </div>

          <div class="console-section btn-section">
            <button class="start-engine-btn" type="submit" :disabled="submitting">
              <span>{{ submitting ? 'Submitting...' : 'Update calibration' }}</span>
              <span class="btn-arrow">→</span>
            </button>
            <p v-if="message" class="success-text">{{ message }}</p>
            <p v-if="error" class="error-text">{{ error }}</p>
          </div>
        </form>
      </aside>
    </div>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'

import RunTabs from '@/components/RunTabs.vue'
import { getArtifact, submitObservedOutcomes } from '@/api'

const props = defineProps({
  runId: {
    type: String,
    required: true,
  },
})

const followUp = ref({})
const observedJson = ref(JSON.stringify([{ scenario_id: '', metric: '', observed_value: '', evidence: '' }], null, 2))
const submitting = ref(false)
const message = ref('')
const error = ref('')

async function submitOutcomes() {
  submitting.value = true
  message.value = ''
  error.value = ''
  try {
    const observedOutcomes = JSON.parse(observedJson.value)
    if (!Array.isArray(observedOutcomes)) {
      throw new Error('Observed outcomes must be a JSON array.')
    }
    await submitObservedOutcomes(props.runId, observedOutcomes)
    message.value = 'Calibration artifacts updated for this run.'
    followUp.value = await getArtifact(props.runId, 'calibration_follow_up.json')
  } catch (exc) {
    error.value = exc.response?.data?.error || exc.message
  } finally {
    submitting.value = false
  }
}

onMounted(async () => {
  try {
    followUp.value = await getArtifact(props.runId, 'calibration_follow_up.json')
  } catch {
    followUp.value = { status: 'No calibration follow-up artifact is available yet.' }
  }
})
</script>
