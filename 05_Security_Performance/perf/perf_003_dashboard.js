// TC-PERF-003 - dashboard counters over all tasks: web /dashboard and GET /api/dashboard (R-13).
import { apiLogin, get, think, stepStages, summaryTo, STOP_THRESHOLDS } from './lib.js';

export const options = { stages: stepStages(), thresholds: STOP_THRESHOLDS };

export default function () {
  if (__ITER === 0) apiLogin(__VU);
  get('/dashboard', 'GET /dashboard');
  get('/api/dashboard', 'GET /api/dashboard');
  think();
}

export const handleSummary = summaryTo('TC-PERF-003');
