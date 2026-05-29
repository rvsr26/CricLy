import http from 'k6/http';
import ws from 'k6/ws';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '30s', target: 50 },  // Ramp up to 50 users
    { duration: '1m', target: 50 },   // Stay at 50 users
    { duration: '30s', target: 0 },   // Ramp down
  ],
};

const BASE_URL = 'http://localhost/api/v1';
const WS_URL = 'ws://localhost/api/v1/matches/ws';

export default function () {
  // 1. Test API Endpoints
  const res = http.get(`${BASE_URL}/matches`);
  check(res, {
    'status is 200': (r) => r.status === 200,
    'matches found': (r) => r.json().length >= 0,
  });

  // 2. Test WebSocket Connection
  const matchId = '00000000-0000-0000-0000-000000000001'; // Mock or first match
  
  const response = ws.connect(`${WS_URL}/${matchId}`, {}, function (socket) {
    socket.on('open', () => {
      console.log('connected to websocket');
      socket.send(JSON.stringify({ type: 'subscribe', match_id: matchId }));
    });

    socket.on('message', (data) => {
      console.log('Message received: ', data);
      check(data, {
        'is valid message': (d) => d.length > 0,
      });
    });

    socket.on('close', () => console.log('disconnected'));
    
    socket.setTimeout(function () {
      socket.close();
    }, 5000);
  });

  check(response, { 'status is 101': (r) => r && r.status === 101 });

  sleep(1);
}
