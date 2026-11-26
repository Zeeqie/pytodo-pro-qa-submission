// Shared k6 helpers for the Stage 7 performance scenarios (TC-PERF-###).
// Plan: 05_Security_Performance/05_Performance_Plan.md. Run ONLY through run_perf.py (guard first).
// Thresholds are STOP criteria (abort the run), not pass criteria (decision D10).
import http from 'k6/http';
import { check, sleep } from 'k6';
import { Rate } from 'k6/metrics';

export const BASE = __ENV.BASE_URL || 'http://127.0.0.1:5000';
const PW = __ENV.PERF_PASSWORD || 'Passw0rd123';
const USERS = 5; // seed: perf_1..perf_5, 200 tasks each (D8); virtual users share these accounts
const JSON_HDR = { headers: { 'Content-Type': 'application/json' } };

export const server5xx = new Rate('server_5xx');

// k6 resets the cookie jar between iterations, so a login on iteration 0 would not carry over.
// Keep the session cookie per VU (module scope is per-VU) and send it on every request.
let SESSION = null;

// D9: steps 1/5/10/25/50 virtual users, 30 s ramp + 1 min hold each (7.5 min, under the 15 min cap).
export function stepStages(steps = [1, 5, 10, 25, 50], ramp = '30s', hold = '1m') {
  const stages = [];
  for (const target of steps) {
    stages.push({ duration: ramp, target });
    stages.push({ duration: hold, target });
  }
  stages.push({ duration: '10s', target: 0 });
  return stages;
}

// Stop criteria: error rate > 5 % for 30 s; p95 > 5 s; load-caused 5xx burst (> 1 % for 10 s).
export const STOP_THRESHOLDS = {
  http_req_failed: [{ threshold: 'rate<0.05', abortOnFail: true, delayAbortEval: '30s' }],
  http_req_duration: [{ threshold: 'p(95)<5000', abortOnFail: true, delayAbortEval: '30s' }],
  server_5xx: [{ threshold: 'rate<0.01', abortOnFail: true, delayAbortEval: '10s' }],
};

export function userName(vu) {
  return `perf_${((vu - 1) % USERS) + 1}`;
}

export function record(res, name) {
  server5xx.add(res.status >= 500);
  check(res, { [`${name}: status < 400`]: (r) => r.status > 0 && r.status < 400 });
  return res;
}

export function apiLogin(vu) {
  const body = JSON.stringify({ username: userName(vu), password: PW });
  const res = http.post(`${BASE}/api/login`, body, { ...JSON_HDR, tags: { name: 'POST /api/login' } });
  const sc = res.cookies && res.cookies.session;
  if (sc && sc.length) SESSION = sc[0].value;
  return record(res, 'POST /api/login');
}

export function get(path, name) {
  const params = { redirects: 0, tags: { name } };
  if (SESSION) params.headers = { Cookie: `session=${SESSION}` };
  return record(http.get(`${BASE}${path}`, params), name);
}

export function think() {
  sleep(Number(__ENV.THINK_TIME || 1));
}

// JSON summary per scenario into perf/results/ (CSV of every request is written by --out csv).
export function summaryTo(id) {
  return (data) => {
    const file = `${__ENV.RESULTS_DIR || 'results'}/${id}_${__ENV.RUN_DATE || 'undated'}_summary.json`;
    return { [file]: JSON.stringify(data, null, 2), stdout: `${id}: summary written to ${file}\n` };
  };
}
