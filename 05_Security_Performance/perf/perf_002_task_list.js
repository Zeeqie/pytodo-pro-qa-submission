// TC-PERF-002 - web task list GET / (whole list, no pagination, urgency per row; lead L35, R-13).
import { apiLogin, get, think, stepStages, summaryTo, STOP_THRESHOLDS } from './lib.js';

export const options = { stages: stepStages(), thresholds: STOP_THRESHOLDS };

export default function () {
  if (__ITER === 0) apiLogin(__VU);
  get('/', 'GET /');
  think();
}

export const handleSummary = summaryTo('TC-PERF-002');
