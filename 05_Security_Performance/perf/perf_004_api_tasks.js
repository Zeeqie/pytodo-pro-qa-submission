// TC-PERF-004 - main API read: GET /api/tasks default page, a title search, and per_page=100.
import { apiLogin, get, think, stepStages, summaryTo, STOP_THRESHOLDS } from './lib.js';

export const options = { stages: stepStages(), thresholds: STOP_THRESHOLDS };

export default function () {
  if (__ITER === 0) apiLogin(__VU);
  get('/api/tasks', 'GET /api/tasks');
  get('/api/tasks?q=task%2005', 'GET /api/tasks?q=');
  get('/api/tasks?per_page=100', 'GET /api/tasks?per_page=100');
  think();
}

export const handleSummary = summaryTo('TC-PERF-004');
