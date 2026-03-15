import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useStudyConfig } from '../hooks/useStudyConfig';
import { useSession } from '../hooks/useSession';
import { api, ComprehensionResult } from '../api/client';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';
import ProgressBar from '../components/ProgressBar';
import QuitButton from '../components/QuitButton';

export default function ComprehensionCheckPage() {
  const { studyKey } = useParams<{ studyKey: string }>();
  const navigate = useNavigate();
  const { config, loading } = useStudyConfig(studyKey);
  const { session, updateStep } = useSession(studyKey);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [result, setResult] = useState<ComprehensionResult | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (loading) return <LoadingSpinner />;
  if (!config || !session || !studyKey) return <ErrorMessage message="Session not found." />;

  const questions = config.comprehension_questions;
  const allAnswered = questions.every((q) => answers[q.question]);

  const handleSubmit = async () => {
    setSubmitting(true);
    setError(null);
    try {
      const res = await api.submitComprehensionCheck(session.session_id, studyKey, answers);
      setResult(res);
      if (res.passed) {
        // Assign condition and proceed
        await api.assignCondition(session.session_id);
        const nextStep = config.practice_config ? 'practice' : 'task';
        await updateStep(nextStep);
        navigate(`/study/${studyKey}/${nextStep}`);
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to check answers');
    } finally {
      setSubmitting(false);
    }
  };

  const handleRetry = () => {
    setAnswers({});
    setResult(null);
    navigate(`/study/${studyKey}/instructions`);
  };

  return (
    <div>
      <QuitButton />
      <ProgressBar current={6} total={10} />
      <h1>Comprehension Check</h1>
      <p>Please answer the following questions to confirm you understand the task.</p>
      {error && <ErrorMessage message={error} />}

      {questions.map((q, idx) => (
        <div key={idx} className="card">
          <div className="form-group">
            <label>{q.question}</label>
            <div className="radio-group">
              {q.options.map((opt) => (
                <label key={opt}>
                  <input
                    type="radio"
                    name={`q-${idx}`}
                    value={opt}
                    checked={answers[q.question] === opt}
                    onChange={() => setAnswers({ ...answers, [q.question]: opt })}
                    disabled={result !== null}
                  />
                  {opt}
                </label>
              ))}
            </div>
            {result?.feedback && (
              <div className={`question-feedback ${result.feedback[q.question] ? 'correct' : 'incorrect'}`}>
                {result.feedback[q.question] ? 'Correct' : 'Incorrect'}
              </div>
            )}
          </div>
        </div>
      ))}

      {result && !result.passed && (
        <div className="error-message">
          <p>You answered {result.correct_count} of {result.total_count} correctly. Please review the instructions and try again.</p>
          <button className="btn btn-primary mt-4" onClick={handleRetry}>
            Review Instructions
          </button>
        </div>
      )}

      {!result && (
        <button
          className="btn btn-primary mt-4"
          onClick={handleSubmit}
          disabled={!allAnswered || submitting}
        >
          {submitting ? 'Checking...' : 'Submit Answers'}
        </button>
      )}
    </div>
  );
}
