import http from 'k6/http';
import { check, sleep } from 'k6';
import { SharedArray } from 'k6/data';
import { Rate, Trend } from 'k6/metrics';
import { htmlReport } from "https://raw.githubusercontent.com/benc-uk/k6-reporter/main/dist/bundle.js";
import { textSummary } from 'https://jslib.k6.io/k6-summary/0.0.1/index.js';

const errorRate    = new Rate('error_rate');
const responseTime = new Trend('response_time', true);

const users = new SharedArray('users', function () {
    const data = open('./users.csv').split('\n');
    data.shift();
    return data
        .filter(line => line.trim() !== '')
        .map(line => {
            const parts = line.split(',');
            return { username: parts[0].trim(), password: parts[1].trim() };
        });
});

export const options = {
    scenarios: {
        load_test: {
            executor: 'constant-arrival-rate',
            rate: 22,
            timeUnit: '1s',
            duration: '30s',
            preAllocatedVUs: 50,
            maxVUs: 100,
        },
    },
    thresholds: {
        http_req_duration: ['p(95)<1500'],
        error_rate:        ['rate<0.03'],
        http_reqs:         ['rate>=20'],
    },
};

export default function () {
    const user = users[__VU % users.length];

    const payload = JSON.stringify({
        username: user.username,
        password: user.password,
    });

    const params = {
        headers: { 'Content-Type': 'application/json' },
        timeout: '60s',
    };

    const res = http.post('https://fakestoreapi.com/auth/login', payload, params);

    responseTime.add(res.timings.duration);

    const httpFailed = res.status === 0 || res.status >= 500;
    errorRate.add(httpFailed);

    check(res, {
        'status es 201':                    (r) => r.status === 201,
        'respuesta contiene token':         (r) => r.json('token') !== undefined,
        'tiempo de respuesta menor 1500ms': (r) => r.timings.duration < 1500,
    });

    sleep(0.1);
}

export function handleSummary(data) {
    const totalRequests = data.metrics.http_reqs.values.count;
    const tps           = data.metrics.http_reqs.values.rate.toFixed(2);
    const failedReqs    = data.metrics.http_req_failed.values.passes;
    const errorPct      = ((failedReqs / totalRequests) * 100).toFixed(2);
    const avgDuration   = data.metrics.http_req_duration.values.avg.toFixed(2);
    const p95Duration   = data.metrics.http_req_duration.values['p(95)'].toFixed(2);
    const maxDuration   = data.metrics.http_req_duration.values.max.toFixed(2);

    console.log('\n========================================');
    console.log('       RESUMEN DE PRUEBA DE CARGA       ');
    console.log('========================================');
    console.log('Total de peticiones : ' + totalRequests);
    console.log('TPS alcanzados      : ' + tps);
    console.log('Peticiones fallidas : ' + failedReqs);
    console.log('Tasa de error       : ' + errorPct + '%');
    console.log('Tiempo promedio     : ' + avgDuration + ' ms');
    console.log('Percentil 95        : ' + p95Duration + ' ms');
    console.log('Tiempo maximo       : ' + maxDuration + ' ms');
    console.log('========================================');
    console.log('UMBRAL - TPS >= 20                 : ' + (tps >= 20 ? 'PASS' : 'FAIL'));
    console.log('UMBRAL - Tiempo max (p95 < 1500ms) : ' + (p95Duration < 1500 ? 'PASS' : 'FAIL'));
    console.log('UMBRAL - Tasa error (< 3%)         : ' + (errorPct < 3 ? 'PASS' : 'FAIL'));
    console.log('========================================\n');

    return {
        'reports/report.html':  htmlReport(data),
        'reports/summary.json': JSON.stringify(data, null, 2),
        'stdout':               textSummary(data, { indent: ' ', enableColors: true }),
    };
}
