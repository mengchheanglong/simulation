<template>
  <section class="page-stack">
    <RunTabs :run-id="runId" />
    <header class="page-header">
      <p class="eyebrow">Analysis drilldown</p>
      <h1>Scenario comparison and risk review</h1>
      <p>This page is intentionally secondary to the operator brief.</p>
    </header>

    <div class="dashboard-grid">
      <section class="panel">
        <div class="panel-heading">
          <p class="eyebrow">Decision summary</p>
          <h2>Ranked scenarios</h2>
        </div>
        <div v-if="loading" class="empty-state">Loading analysis...</div>
        <div v-else class="score-list">
          <article v-for="scenario in rankedScenarios" :key="scenario.scenario_id" class="score-row">
            <span>
              <strong>{{ scenario.label || scenario.scenario_id }}</strong>
              <small>{{ scenario.rationale || scenario.summary || 'No rationale provided' }}</small>
            </span>
            <em>{{ scenario.total_score ?? scenario.score ?? 'n/a' }}</em>
          </article>
        </div>
      </section>

      <section class="panel">
        <div class="panel-heading">
          <p class="eyebrow">Risk review</p>
          <h2>Watchpoints</h2>
        </div>
        <pre>{{ JSON.stringify(riskReview, null, 2) }}</pre>
      </section>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'

import RunTabs from '@/components/RunTabs.vue'
import { getArtifact } from '@/api'

const props = defineProps({
  runId: {
    type: String,
    required: true,
  },
})

const loading = ref(true)
const decisionSummary = ref({})
const riskReview = ref({})

const rankedScenarios = computed(() => {
  if (decisionSummary.value.ranked_scenarios || decisionSummary.value.scenario_rankings || decisionSummary.value.scenarios) {
    return decisionSummary.value.ranked_scenarios || decisionSummary.value.scenario_rankings || decisionSummary.value.scenarios
  }
  const riskByScenario = new Map(
    (riskReview.value.scenario_risk_reviews || []).map((review) => [review.scenario_id, review]),
  )
  return (decisionSummary.value.ranking || []).map((scenarioId) => {
    const review = riskByScenario.get(scenarioId) || {}
    return {
      scenario_id: scenarioId,
      label: scenarioId,
      total_score: review.weighted_score,
      rationale: decisionSummary.value.decision_summary?.main_reason,
    }
  })
})

onMounted(async () => {
  try {
    decisionSummary.value = await getArtifact(props.runId, 'decision_summary.json')
    riskReview.value = await getArtifact(props.runId, 'risk_review.json')
  } finally {
    loading.value = false
  }
})
</script>
