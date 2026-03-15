import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useStudyConfig } from '../hooks/useStudyConfig';
import { useSession } from '../hooks/useSession';
import { api } from '../api/client';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';
import ProgressBar from '../components/ProgressBar';
import QuitButton from '../components/QuitButton';

export default function EligibilityPage() {
  const { studyKey } = useParams<{ studyKey: string }>();
  const navigate = useNavigate();
  const { config, loading: configLoading } = useStudyConfig(studyKey);
  const { session, updateStep } = useSession(studyKey);
  const [age, setAge] = useState<boolean | null>(null);
  const [english, setEnglish] = useState<boolean | null>(null);
  const [ineligible, setIneligible] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (configLoading) return <LoadingSpinner />;
  if (!config || !session) return <ErrorMessage message="Session not found." />;

  if (ineligible) {
    return (
      <div className="ineligible-message">
        <h2>Thank You</h2>
        <p>Unfortunately, you do not meet the eligibility requirements for this study.</p>
        <p className="text-muted">You may close this window.</p>
      </div>
    );
  }

  const handleSubmit = async () => {
    if (age === null || english === null) return;
    setSubmitting(true);
    setError(null);
    try {
      const result = await api.submitEligibility(session.session_id, age, english);
      if (!result.eligible) {
        setIneligible(true);
        return;
      }
      await updateStep('prolific-id');
      navigate(`/study/${studyKey}/prolific-id`);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to submit eligibility');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div>
      <QuitButton />
      <ProgressBar current={3} total={10} />
      <h1>Eligibility Screening</h1>
      {error && <ErrorMessage message={error} />}

      <div className="card">
        <div className="form-group">
          <label>{config.eligibility_criteria.age_text || 'Are you 18 years of age or older?'}</label>
          <div className="radio-group">
            <label>
              <input type="radio" name="age" checked={age === true} onChange={() => setAge(true)} />
              Yes
            </label>
            <label>
              <input type="radio" name="age" checked={age === false} onChange={() => setAge(false)} />
              No
            </label>
          </div>
        </div>

        <div className="form-group">
          <label>{config.eligibility_criteria.language_text || 'Are you fluent in English?'}</label>
          <div className="radio-group">
            <label>
              <input type="radio" name="english" checked={english === true} onChange={() => setEnglish(true)} />
              Yes
            </label>
            <label>
              <input type="radio" name="english" checked={english === false} onChange={() => setEnglish(false)} />
              No
            </label>
          </div>
        </div>
      </div>

      <button
        className="btn btn-primary mt-4"
        onClick={handleSubmit}
        disabled={age === null || english === null || submitting}
      >
        {submitting ? 'Checking...' : 'Continue'}
      </button>
    </div>
  );
}
