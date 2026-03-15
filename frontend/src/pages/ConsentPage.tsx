import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useStudyConfig } from '../hooks/useStudyConfig';
import { useSession } from '../hooks/useSession';
import { api } from '../api/client';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';
import ProgressBar from '../components/ProgressBar';
import QuitButton from '../components/QuitButton';

export default function ConsentPage() {
  const { studyKey } = useParams<{ studyKey: string }>();
  const navigate = useNavigate();
  const { config, loading: configLoading } = useStudyConfig(studyKey);
  const { session, updateStep } = useSession(studyKey);
  const [agreed, setAgreed] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (configLoading) return <LoadingSpinner />;
  if (!config || !session) return <ErrorMessage message="Session not found. Please start from the beginning." />;

  const handleContinue = async () => {
    if (!agreed) return;
    setSubmitting(true);
    setError(null);
    try {
      await api.submitConsent(session.session_id, config.consent_version);
      await updateStep('eligibility');
      navigate(`/study/${studyKey}/eligibility`);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to submit consent');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div>
      <QuitButton />
      <ProgressBar current={2} total={10} />
      <h1>Informed Consent</h1>
      {error && <ErrorMessage message={error} />}
      <div className="consent-text">{config.consent_text}</div>
      <div className="checkbox-group">
        <input
          type="checkbox"
          id="consent-agree"
          checked={agreed}
          onChange={(e) => setAgreed(e.target.checked)}
        />
        <label htmlFor="consent-agree">
          I have read and understand the above information, and I agree to participate.
        </label>
      </div>
      <button
        className="btn btn-primary mt-4"
        onClick={handleContinue}
        disabled={!agreed || submitting}
      >
        {submitting ? 'Submitting...' : 'Continue'}
      </button>
    </div>
  );
}
