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

