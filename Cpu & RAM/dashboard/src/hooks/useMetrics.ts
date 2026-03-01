import { useState, useEffect, useCallback } from 'react';
import type { Metrics, SystemProbe } from '../types';

const API_BASE = '/api';

export function useMetrics(pollIntervalMs = 1000) {
  const [current, setCurrent] = useState<Metrics | null>(null);
  const [history, setHistory] = useState<Metrics[]>([]);
  const [probe, setProbe] = useState<SystemProbe | null>(null);
  const [error, setError] = useState<string | null>(null);

  const fetchCurrent = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/metrics/current`);
      if (!res.ok) throw new Error('Failed to fetch');
      const data = await res.json();
      setCurrent(data);
      setError(null);
    } catch (e) {
      setError('API unreachable');
    }
  }, []);

  const fetchHistory = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/metrics/history?limit=300`);
      if (!res.ok) throw new Error('Failed to fetch');
      const data = await res.json();
      setHistory(Array.isArray(data) ? data : []);
    } catch {
      // ignore
    }
  }, []);

  const fetchProbe = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/probe`);
      if (!res.ok) throw new Error('Failed to fetch');
      const data = await res.json();
      setProbe(data);
    } catch {
      // ignore
    }
  }, []);

  useEffect(() => {
    fetchProbe();
    fetchCurrent();
    fetchHistory();
  }, [fetchProbe, fetchCurrent, fetchHistory]);

  useEffect(() => {
    const id = setInterval(() => {
      fetchCurrent();
      fetchHistory();
    }, pollIntervalMs);
    return () => clearInterval(id);
  }, [pollIntervalMs, fetchCurrent, fetchHistory]);

  return { current, history, probe, error };
}
