import { useState, useEffect, useCallback } from 'react';
import { api, SessionResponse } from '../api/client';

const SESSION_KEY = 'experiment_session';

interface StoredSession {
  sessionId: number;
  studyKey: string;
}

export function useSession(studyKey?: string) {
  const [session, setSession] = useState<SessionResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Try to recover session from sessionStorage on mount
  useEffect(() => {
    if (!studyKey) return;
    const stored = sessionStorage.getItem(SESSION_KEY);
    if (stored) {
      try {
        const parsed: StoredSession = JSON.parse(stored);
        if (parsed.studyKey === studyKey) {
          setLoading(true);
          api.getSession(parsed.sessionId)
            .then((s) => {
              setSession(s);
              setLoading(false);
            })
            .catch(() => {
              sessionStorage.removeItem(SESSION_KEY);
              setLoading(false);
            });
        }
      } catch {
        sessionStorage.removeItem(SESSION_KEY);
      }
    }
  }, [studyKey]);

  const createSession = useCallback(async (key: string, prolificId?: string) => {
    setLoading(true);
    setError(null);
    try {
      const s = await api.createSession(key, prolificId);
      setSession(s);
      sessionStorage.setItem(SESSION_KEY, JSON.stringify({
        sessionId: s.session_id,
        studyKey: s.study_key,
      }));
      return s;
    } catch (e) {
      const msg = e instanceof Error ? e.message : 'Failed to create session';
      setError(msg);
      throw e;
    } finally {
      setLoading(false);
    }
  }, []);

  const updateStep = useCallback(async (step: string) => {
    if (!session) return;
    try {
      const updated = await api.updateStep(session.session_id, step);
      setSession(updated);
    } catch (e) {
      const msg = e instanceof Error ? e.message : 'Failed to update step';
      setError(msg);
    }
  }, [session]);

  const clearSession = useCallback(() => {
    setSession(null);
    sessionStorage.removeItem(SESSION_KEY);
  }, []);

  return { session, loading, error, createSession, updateStep, clearSession };
}
