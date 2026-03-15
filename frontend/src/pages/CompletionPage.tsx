import { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { useStudyConfig } from '../hooks/useStudyConfig';
import { useSession } from '../hooks/useSession';
import { api, CompletionResponse } from '../api/client';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';
import ProgressBar from '../components/ProgressBar';

export default function CompletionPage() {
  const { studyKey } = useParams<{ studyKey: string }>();
  const { config, loading: configLoading } = useStudyConfig(studyKey);
  const { session } = useSession(studyKey);
  const [completion, setCompletion] = useState<CompletionResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!session) return;
    api.completeSession(session.session_id)
      .then(setCompletion)
      .catch((e) => setError(e instanceof Error ? e.message : 'Failed to complete'))
      .finally(() => setLoading(false));
  }, [session]);

  if (configLoading || loading) return <LoadingSpinner message="Finalizing your session..." />;
  if (error) return <ErrorMessage message={error} />;
  if (!config || !completion) return <ErrorMessage message="Could not load completion information." />;

  return (
    <div>
      <ProgressBar current={10} total={10} />
      <h1>Study Complete</h1>
      <div className="card">
        <p>{config.completion_message}</p>
      </div>
      <div className="completion-code">{completion.completion_code}</div>
      <p className="text-center text-muted">
        Please copy the code above and paste it into Prolific to receive your compensation.
      </p>
    </div>
  );
}
