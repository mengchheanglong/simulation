import { createRouter, createWebHistory } from 'vue-router'

import HomeView from '@/views/HomeView.vue'
import NewRunView from '@/views/NewRunView.vue'
import RunAnalysisView from '@/views/RunAnalysisView.vue'
import RunBriefView from '@/views/RunBriefView.vue'
import RunBundleView from '@/views/RunBundleView.vue'
import RunCalibrationView from '@/views/RunCalibrationView.vue'
import RunStatusView from '@/views/RunStatusView.vue'
import HistoryView from '@/views/HistoryView.vue'

const routes = [
  { path: '/', name: 'home', component: HomeView },
  { path: '/new', name: 'new-run', component: NewRunView },
  { path: '/history', name: 'history', component: HistoryView },
  { path: '/runs/:runId', name: 'run-status', component: RunStatusView, props: true },
  { path: '/runs/:runId/brief', name: 'run-brief', component: RunBriefView, props: true },
  { path: '/runs/:runId/analysis', name: 'run-analysis', component: RunAnalysisView, props: true },
  { path: '/runs/:runId/calibration', name: 'run-calibration', component: RunCalibrationView, props: true },
  { path: '/runs/:runId/bundle', name: 'run-bundle', component: RunBundleView, props: true },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
