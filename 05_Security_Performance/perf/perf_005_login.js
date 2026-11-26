// TC-PERF-005 - POST /api/login with valid seeded credentials every iteration (password-hash cost; STRIDE D3).
import { apiLogin, think, stepStages, summaryTo, STOP_THRESHOLDS } from './lib.js';

export const options = { stages: stepStages(), thresholds: STOP_THRESHOLDS };

export default function () {
  apiLogin(__VU);
  think();
}

export const handleSummary = summaryTo('TC-PERF-005');
