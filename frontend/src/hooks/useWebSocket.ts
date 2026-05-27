import { useEffect, useRef } from 'react';
import { useDispatch } from 'react-redux';
import { updateLiveState } from '../store/store';

const WS_BASE_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000/api/v1/matches/ws';

export const useWebSocket = (matchId: string | undefined) => {
  const dispatch = useDispatch();
  const ws = useRef<WebSocket | null>(null);

  useEffect(() => {
    if (!matchId) return;

    const connect = () => {
      ws.current = new WebSocket(`${WS_BASE_URL}/${matchId}`);

      ws.current.onopen = () => {
        console.log('WS Connected');
      };

      ws.current.onmessage = (event) => {
        const message = JSON.parse(event.data);
        if (message.type === 'BALL_UPDATE' || message.type === 'SCORE_UPDATE') {
          dispatch(updateLiveState(message.data));
        }
      };

      ws.current.onclose = () => {
        console.log('WS Disconnected. Retrying...');
        setTimeout(connect, 3000);
      };

      ws.current.onerror = (err) => {
        console.error('WS Error:', err);
        ws.current?.close();
      };
    };

    connect();

    return () => {
      ws.current?.close();
    };
  }, [matchId, dispatch]);

  return ws.current;
};
