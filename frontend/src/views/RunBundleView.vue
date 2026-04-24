<template>
  <section class="page-stack">
    <RunTabs :run-id="runId" />
    <header class="page-header">
      <p class="eyebrow">Bundle drilldown</p>
      <h1>Mission Control-friendly artifact package</h1>
      <p>This is a drilldown view only. It does not become Mission Control.</p>
    </header>

    <section class="panel">
      <pre>{{ JSON.stringify(bundle, null, 2) }}</pre>
    </section>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'

import RunTabs from '@/components/RunTabs.vue'
import { getArtifact } from '@/api'

const props = defineProps({
  runId: {
    type: String,
    required: true,
  },
})

const bundle = ref({})

onMounted(async () => {
  bundle.value = await getArtifact(props.runId, 'mission_control_bundle.json')
})
</script>
