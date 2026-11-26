// TC-PERF-006 (optional) - stress beyond the highest step: 100 virtual users, no think time, then a
// recovery check after the load stops (STQA08 s.14 'System failure and recovery').
import http from 'k6/http';
import { check } from 'k6';
import { BASE, apiLogin, get, summaryTo, STOP_THRESHOLDS } from './lib.js';

export const options = {
  stages: [{ duration: '30s', target: 100 }, { duration: '1m', target: 100 }, { duration: '10s', target: 0 }],
  thresholds: { ...STOP_THRESHOLDS, 'checks{phase:recovery}': ['rate==1'] },
};

export default function () {
  if (__ITER === 0) apiLogin(__VU);
  get('/', 'GET /');
  get('/api/tasks', 'GET /api/tasks');
}

// Recovery: after all virtual users stopped, one fresh login and one list request must succeed.
export function teardown() {
  const login = apiLogin(1);
  const list = http.get(`${BASE}/api/tasks`, { tags: { name: 'recovery GET /api/tasks' } });
  check(login, { 'recovery: login 200': (r) => r.status === 200 }, { phase: 'recovery' });
  check(list, { 'recovery: list 200': (r) => r.status === 200 }, { phase: 'recovery' });
}

export const handleSummary = summaryTo('TC-PERF-006');
