<template>
  <section class="monitor">
    <div class="panel-heading">
      <p class="eyebrow">{{ eyebrow }}</p>
      <h3>{{ title }}</h3>
    </div>
    <ol>
      <li v-for="line in lines" :key="line.label">
        <span>{{ line.label }}</span>
        <strong>{{ line.value }}</strong>
      </li>
    </ol>
  </section>
</template>

<script setup>
defineProps({
  eyebrow: {
    type: String,
    default: 'Monitor',
  },
  title: {
    type: String,
    required: true,
  },
  lines: {
    type: Array,
    default: () => [],
  },
})
</script>
