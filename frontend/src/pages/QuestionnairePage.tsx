import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useStudyConfig } from '../hooks/useStudyConfig';
import { useSession } from '../hooks/useSession';
import { api } from '../api/client';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';
import ProgressBar from '../components/ProgressBar';
import QuitButton from '../components/QuitButton';

export default function QuestionnairePage() {
  const { studyKey } = useParams<{ studyKey: string }>();
  const navigate = useNavigate();
  const { config, loading } = useStudyConfig(studyKey);
  const { session, updateStep } = useSession(studyKey);
  const [responses, setResponses] = useState<Record<string, Record<string, string>>>({});
  const [currentQ, setCurrentQ] = useState(0);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (loading) return <LoadingSpinner />;
  if (!config || !session || !studyKey) return <ErrorMessage message="Session not found." />;

  const questionnaires = config.questionnaires;
  if (questionnaires.length === 0) {
    updateStep('complete');
    navigate(`/study/${studyKey}/complete`, { replace: true });
    return null;
  }

  const q = questionnaires[currentQ];
  if (!q) {
    return <LoadingSpinner />;
  }

  const qResponses = responses[q.instrument_key] || {};
  const allAnswered = q.items.every((item) => qResponses[item.key] !== undefined && qResponses[item.key] !== '');

  const setItemResponse = (key: string, value: string) => {
    setResponses({
      ...responses,
      [q.instrument_key]: { ...qResponses, [key]: value },
    });
  };

  const handleSubmit = async () => {
    setSubmitting(true);
    setError(null);
    try {
      await api.submitQuestionnaire(session.session_id, {
        study_key: studyKey,
        instrument_key: q.instrument_key,
        response_payload: qResponses,
      });

      if (currentQ + 1 < questionnaires.length) {
        setCurrentQ(currentQ + 1);
      } else {
        await updateStep('complete');
        navigate(`/study/${studyKey}/complete`);
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to submit');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div>
      <QuitButton />
      <ProgressBar current={9} total={10} />
      <h1>{q.title}</h1>
      {error && <ErrorMessage message={error} />}

      {q.items.map((item) => (
        <div key={item.key} className="card">
          <div className="form-group">
            <label>{item.text}</label>
            {item.type === 'text' ? (
              <textarea
                value={qResponses[item.key] || ''}
                onChange={(e) => setItemResponse(item.key, e.target.value)}
                rows={3}
              />
            ) : (
              <div className="likert-scale">
                <span className="text-muted" style={{ fontSize: '0.8rem', minWidth: 60 }}>
                  {item.scale_min_label}
                </span>
                {Array.from(
                  { length: (item.scale_max || 7) - (item.scale_min || 1) + 1 },
                  (_, i) => (item.scale_min || 1) + i
                ).map((val) => (
                  <label key={val}>
                    <input
                      type="radio"
                      name={item.key}
                      value={val}
                      checked={qResponses[item.key] === String(val)}
                      onChange={() => setItemResponse(item.key, String(val))}
                    />
                    {val}
                  </label>
                ))}
                <span className="text-muted" style={{ fontSize: '0.8rem', minWidth: 60 }}>
                  {item.scale_max_label}
                </span>
              </div>
            )}
          </div>
        </div>
      ))}

      <button
        className="btn btn-primary mt-4"
        onClick={handleSubmit}
        disabled={!allAnswered || submitting}
      >
        {submitting ? 'Submitting...' : currentQ + 1 < questionnaires.length ? 'Next' : 'Submit'}
      </button>
    </div>
  );
}
