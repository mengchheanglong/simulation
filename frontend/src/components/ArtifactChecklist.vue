<template>
  <section class="panel">
    <div class="panel-heading">
      <p class="eyebrow">Artifacts</p>
      <h3>Run outputs</h3>
    </div>
    <div class="artifact-grid">
      <template v-for="artifact in artifacts" :key="artifact.name">
        <RouterLink
          v-if="artifact.available"
          class="artifact-card available"
          :to="artifact.to"
        >
          <span>{{ artifact.label }}</span>
          <strong>Ready</strong>
        </RouterLink>
        <div v-else class="artifact-card">
          <span>{{ artifact.label }}</span>
          <strong>Pending</strong>
        </div>
      </template>
    </div>
  </section>
</template>

<script setup>
defineProps({
  artifacts: {
    type: Array,
    required: true,
  },
})
</script>
