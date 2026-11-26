// TC-PERF-001 - single-user baseline: 1 virtual user, 20 iterations over the five busy pages/endpoints.
import { apiLogin, get, think, summaryTo, STOP_THRESHOLDS } from './lib.js';

export const options = { vus: 1, iterations: 20, thresholds: STOP_THRESHOLDS };

export default function () {
  if (__ITER === 0) apiLogin(__VU);
  get('/', 'GET /');
  get('/dashboard', 'GET /dashboard');
  get('/api/tasks', 'GET /api/tasks');
  get('/api/dashboard', 'GET /api/dashboard');
  think();
}

export const handleSummary = summaryTo('TC-PERF-001');
