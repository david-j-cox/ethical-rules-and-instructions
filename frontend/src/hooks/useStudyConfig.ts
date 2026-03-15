import { useState, useEffect } from 'react';
import { api, StudyConfig } from '../api/client';

const configCache: Record<string, StudyConfig> = {};

export function useStudyConfig(studyKey: string | undefined) {
  const [config, setConfig] = useState<StudyConfig | null>(
    studyKey && configCache[studyKey] ? configCache[studyKey] : null
  );
  const [loading, setLoading] = useState(!config);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!studyKey) return;
    if (configCache[studyKey]) {
      setConfig(configCache[studyKey]);
      setLoading(false);
      return;
    }
    setLoading(true);
    api.getStudyConfig(studyKey)
      .then((c) => {
        configCache[studyKey] = c;
        setConfig(c);
        setLoading(false);
      })
      .catch((e) => {
        setError(e instanceof Error ? e.message : 'Failed to load study config');
        setLoading(false);
      });
  }, [studyKey]);

  return { config, loading, error };
}
