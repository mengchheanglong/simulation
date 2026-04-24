import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 300000,
  headers: {
    'Content-Type': 'application/json',
  },
})

export async function getHealth() {
  const { data } = await api.get('/health')
  return data
}

export async function getRuns() {
  const { data } = await api.get('/runs')
  return data.runs || []
}

export async function getRun(runId) {
  const { data } = await api.get(`/runs/${encodeURIComponent(runId)}`)
  return data
}

export async function getRunStatus(runId) {
  const { data } = await api.get(`/runs/${encodeURIComponent(runId)}/status`)
  return data
}

export async function getArtifact(runId, artifactName) {
  const { data } = await api.get(
    `/runs/${encodeURIComponent(runId)}/artifacts/${encodeURIComponent(artifactName)}`,
  )
  return data
}

export async function getMinimalPacketTemplate() {
  const { data } = await api.post('/packet-templates/minimal', {})
  return data
}

export async function createRun(payload) {
  const { data } = await api.post('/runs', payload)
  return data
}

export async function submitObservedOutcomes(runId, observedOutcomes) {
  const { data } = await api.post(`/runs/${encodeURIComponent(runId)}/observed-outcomes`, {
    observed_outcomes: observedOutcomes,
  })
  return data
}

export async function compareRuns(runIds) {
  const { data } = await api.post('/compare', { run_ids: runIds })
  return data
}

export async function buildHistory(runIds) {
  const { data } = await api.post('/history/build', { run_ids: runIds })
  return data
}
