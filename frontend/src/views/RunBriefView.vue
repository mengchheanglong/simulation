<template>
  <section class="page-stack">
    <RunTabs :run-id="runId" />

    <div v-if="loading" class="empty-state">Loading operator brief...</div>
    <div v-else-if="error" class="empty-state">{{ error }}</div>
    <div v-else class="brief-layout">
      <article class="brief-primary">
        <p class="eyebrow">Open first</p>
        <h1>{{ brief.decision_question }}</h1>
        <div class="recommendation-card">
          <span>Recommended path</span>
          <strong>{{ brief.recommended_path_label }}</strong>
          <small>{{ brief.confidence_label }} confidence / {{ brief.overall_confidence }}</small>
        </div>

        <BriefSection label="Why it wins" :items="whyItWins" />
        <BriefSection label="Top assumptions" :items="topAssumptions" />
        <BriefSection label="Top risks and watchpoints" :items="topWatchpoints" />
        <BriefSection label="Missing information that could change the answer" :items="missingInformation" />

        <section class="brief-block validation-step">
          <p class="eyebrow">Next real-world validation</p>
          <h2>{{ validationStep.name }}</h2>
          <p>{{ validationStep.description }}</p>
          <small>{{ validationStep.why_this_next }}</small>
        </section>
      </article>

      <aside class="brief-side">
        <SystemMonitor title="Decision contract" :lines="contractLines" />
        <section class="panel">
          <div class="panel-heading">
            <p class="eyebrow">Agent contract</p>
            <h3>Machine-facing summary</h3>
          </div>
          <pre>{{ JSON.stringify(agentContract, null, 2) }}</pre>
        </section>
      </aside>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'

import BriefSection from '@/components/BriefSection.vue'
import RunTabs from '@/components/RunTabs.vue'
import SystemMonitor from '@/components/SystemMonitor.vue'
import { getArtifact } from '@/api'

const props = defineProps({
  runId: {
    type: String,
    required: true,
  },
})

const loading = ref(true)
const error = ref('')
const operatorBrief = ref(null)
const agentContract = ref(null)

const brief = computed(() => operatorBrief.value?.brief || {})

const whyItWins = computed(() => {
  if (Array.isArray(brief.value.why_it_wins)) {
    return brief.value.why_it_wins
  }
  return brief.value.why_it_wins ? [brief.value.why_it_wins] : []
})

const topAssumptions = computed(() => {
  const assumptions = brief.value.top_assumptions || brief.value.top_decision_assumptions || []
  return assumptions.map((assumption) =>
    typeof assumption === 'string'
      ? assumption
      : `${assumption.statement} (${assumption.sensitivity || 'unknown'} sensitivity, confidence ${assumption.confidence ?? 'n/a'})`,
  )
})

const topWatchpoints = computed(() => {
  const watchpoints = brief.value.top_risks || brief.value.top_watchpoints || []
  return watchpoints.map((watchpoint) =>
    typeof watchpoint === 'string'
      ? watchpoint
      : `${watchpoint.step_label}: ${watchpoint.trigger} Adjustment: ${watchpoint.recommended_adjustment}`,
  )
})

const missingInformation = computed(() => brief.value.missing_information || [])

const validationStep = computed(() => {
  const step = brief.value.recommended_validation_step || brief.value.next_real_world_validation_step || {}
  return typeof step === 'string'
    ? { name: step, description: '', why_this_next: '' }
    : {
        name: step.name || 'Validate the favored path before commitment',
        description: step.description || '',
        why_this_next: step.why_this_next || '',
      }
})

const contractLines = computed(() => [
  { label: 'Simulation ID', value: operatorBrief.value?.simulation_id || props.runId },
  { label: 'Confidence', value: brief.value.confidence_label || 'unknown' },
  { label: 'Default action', value: 'Validate before commitment' },
  { label: 'Authority', value: 'Advisory only' },
])

onMounted(async () => {
  try {
    operatorBrief.value = await getArtifact(props.runId, 'operator_brief.json')
    agentContract.value = await getArtifact(props.runId, 'agent_decision_contract.json')
  } catch (exc) {
    error.value = exc.response?.data?.error || exc.message
  } finally {
    loading.value = false
  }
})
</script>
