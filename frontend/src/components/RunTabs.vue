<template>
  <nav class="run-tabs">
    <RouterLink :to="`/runs/${runId}`">Status</RouterLink>
    <RouterLink :to="`/runs/${runId}/brief`">Brief</RouterLink>
    <RouterLink :to="`/runs/${runId}/analysis`">Analysis</RouterLink>
    <RouterLink :to="`/runs/${runId}/calibration`">Calibration</RouterLink>
    <RouterLink :to="`/runs/${runId}/bundle`">Bundle</RouterLink>
  </nav>
</template>

<script setup>
defineProps({
  runId: {
    type: String,
    required: true,
  },
})
</script>
