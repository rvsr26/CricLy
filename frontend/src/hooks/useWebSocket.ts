import { useEffect, useRef, useState } from 'react';
import { useDispatch } from 'react-redux';
import { updateLiveState } from '../store/store';

const WS_BASE_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000/api/v1/matches/ws';

export type ConnectionStatus = 'connected' | 'reconnecting' | 'disconnected';

export const useWebSocket = (matchId: string | undefined) => {
  const dispatch = useDispatch();
  const ws = useRef<WebSocket | null>(null);
  const [status, setStatus] = useState<ConnectionStatus>('disconnected');

  useEffect(() => {
    if (!matchId) return;

    let isUnmounted = false;

    const connect = () => {
      setStatus('reconnecting');
      const token = localStorage.getItem('token');
      const tokenQuery = token && token !== 'undefined' ? `?token=${encodeURIComponent(token)}` : '';
      ws.current = new WebSocket(`${WS_BASE_URL}/${matchId}${tokenQuery}`);

      ws.current.onopen = () => {
        if (!isUnmounted) setStatus('connected');
      };

      ws.current.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);
          if (message.type === 'BALL_UPDATE' || message.type === 'SCORE_UPDATE' || message.type === 'MATCH_START') {
            dispatch(updateLiveState(message.data));
          }
        } catch (e) {
          console.error("Error parsing WS message:", e);
        }
      };

      ws.current.onclose = () => {
        if (!isUnmounted) {
          setStatus('reconnecting');
          setTimeout(connect, 3000);
        }
      };

      ws.current.onerror = (err) => {
        console.error('WS Error:', err);
        ws.current?.close();
      };
    };

    connect();

    return () => {
      isUnmounted = true;
      if (ws.current) {
        if (ws.current.readyState === 1) {
          ws.current.close();
        } else {
          // If still connecting, close it once it opens
          ws.current.onopen = () => ws.current?.close();
        }
      }
      setStatus('disconnected');
    };
  }, [matchId, dispatch]);

  return { ws: ws.current, status };
};
