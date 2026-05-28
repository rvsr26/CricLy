import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import api from '../services/api';
import { Save, Undo, ArrowLeftRight, Edit3, Circle, AlertCircle } from 'lucide-react';
import { motion } from 'framer-motion';

const ScoringPanel = () => {
  const { id } = useParams();
  const [match, setMatch] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [isWicket, setIsWicket] = useState(false);
  const [eventType, setEventType] = useState('normal');
  const [runs, setRuns] = useState(0);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      // Don't trigger if typing in an input
      if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) return;

      const key = e.key.toLowerCase();
      if (['0', '1', '2', '3', '4', '6'].includes(key)) {
        handleScore(parseInt(key));
      } else if (key === 'w') {
        setIsWicket(true);
        handleScore(0);
      } else if (key === 'u') {
        handleUndo();
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [id, match, eventType, isWicket]);

  useEffect(() => {
    const fetchMatch = async () => {
      try {
        const res = await api.get(`/matches/${id}`);
        setMatch(res.data);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchMatch();
  }, [id]);

  const handleScore = async (runsValue: number) => {
    try {
      await api.post(`/matches/${id}/ball`, {
        match_id: id,
        innings: match.current_innings,
        runs_off_bat: runsValue,
        extras: eventType === 'wide' || eventType === 'no_ball' ? 1 : 0,
        event_type: eventType,
        is_wicket: isWicket,
        wicket_type: isWicket ? 'bowled' : null, // Simplification
      });
      // Reset local states
      setIsWicket(false);
      setEventType('normal');
      // Refresh match state (or use WS update)
    } catch (err) {
      alert("Error submitting score");
    }
  };

  const handleUndo = async () => {
    try {
      await api.post(`/matches/${id}/undo`);
    } catch (err) {
      alert("Undo failed");
    }
  };
