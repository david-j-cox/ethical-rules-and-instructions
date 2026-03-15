import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useSession } from '../hooks/useSession';
import { api } from '../api/client';
import ProgressBar from '../components/ProgressBar';
import ErrorMessage from '../components/ErrorMessage';
import QuitButton from '../components/QuitButton';

export default function ProlificIdPage() {
  const { studyKey } = useParams<{ studyKey: string }>();
  const navigate = useNavigate();
  const { session, updateStep } = useSession(studyKey);
  const [prolificId, setProlificId] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (!session) return <ErrorMessage message="Session not found." />;

  const proceed = async () => {
    setSubmitting(true);
    setError(null);
    try {
      if (prolificId.trim()) {
        await api.submitProlificId(session.session_id, prolificId.trim());
      }
      await updateStep('instructions');
      navigate(`/study/${studyKey}/instructions`);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to submit');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div>
      <QuitButton />
      <ProgressBar current={4} total={10} />
      <h1>Prolific ID</h1>
      {error && <ErrorMessage message={error} />}
      <div className="card">
        <p>If you were directed here from Prolific, please enter your Prolific ID below. This is used only for payment processing and is stored separately from your study responses.</p>
        <div className="form-group">
          <label htmlFor="prolific-id">Prolific ID (optional)</label>
          <input
            type="text"
            id="prolific-id"
            value={prolificId}
            onChange={(e) => setProlificId(e.target.value)}
            placeholder="Enter your Prolific ID"
          />
        </div>
      </div>
      <div style={{ display: 'flex', gap: '12px' }}>
        <button className="btn btn-primary" onClick={proceed} disabled={submitting}>
          {submitting ? 'Saving...' : 'Continue'}
        </button>
        <button className="btn btn-secondary" onClick={proceed} disabled={submitting}>
          Skip
        </button>
      </div>
    </div>
  );
}
