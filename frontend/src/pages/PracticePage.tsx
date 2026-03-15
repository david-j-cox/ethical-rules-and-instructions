import { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useStudyConfig } from '../hooks/useStudyConfig';
import { useSession } from '../hooks/useSession';
import { api } from '../api/client';
import { now, elapsed } from '../utils/timing';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';
import ProgressBar from '../components/ProgressBar';
import QuitButton from '../components/QuitButton';

export default function PracticePage() {
  const { studyKey } = useParams<{ studyKey: string }>();
  const navigate = useNavigate();
  const { config, loading } = useStudyConfig(studyKey);
  const { session, updateStep } = useSession(studyKey);
  const [trialIndex, setTrialIndex] = useState(0);
  const [feedback, setFeedback] = useState<string | null>(null);
  const trialStart = useRef(now());

  useEffect(() => {
    trialStart.current = now();
  }, [trialIndex]);

  if (loading) return <LoadingSpinner />;
  if (!config || !session || !studyKey) return <ErrorMessage message="Session not found." />;

  if (!config.practice_config) {
    // No practice, skip to task
    updateStep('task');
    navigate(`/study/${studyKey}/task`, { replace: true });
    return null;
  }

  const trials = config.practice_config.trials;
  const currentTrial = trials[trialIndex];

  if (!currentTrial) {
    // Practice complete
    const goToTask = async () => {
      await updateStep('task');
      navigate(`/study/${studyKey}/task`);
    };
    goToTask();
    return <LoadingSpinner message="Starting main task..." />;
  }

  const handleResponse = async (response: string) => {
    const rt = elapsed(trialStart.current);
    const correct = response === currentTrial.correct_category;

    // Log practice trial
    await api.submitTrial(session.session_id, {
      study_key: studyKey,
      block_number: -1,
      trial_number: trialIndex,
      event_type: 'practice_response',
      event_payload: {
        stimulus: currentTrial.stimulus,
        response,
        correct_category: currentTrial.correct_category,
        correct,
        rt_ms: Math.round(rt),
      },
    });

    setFeedback(correct ? 'Correct!' : `Incorrect. "${currentTrial.stimulus}" is ${currentTrial.correct_category}.`);
    setTimeout(() => {
      setFeedback(null);
      setTrialIndex((prev) => prev + 1);
    }, 1500);
  };

  return (
    <div>
      <QuitButton />
      <ProgressBar current={7} total={10} />
      <span className="practice-label">Practice</span>
      <div className="trial-container">
        <div className="block-label">
          Trial {trialIndex + 1} of {trials.length}
        </div>
        <div className="stimulus-display">{currentTrial.stimulus}</div>
        {feedback ? (
          <p style={{ fontSize: '1.2rem', fontWeight: 500 }}>{feedback}</p>
        ) : (
          <div className="response-buttons">
            <button className="btn btn-primary" onClick={() => handleResponse('living')}>
              Living
            </button>
            <button className="btn btn-primary" onClick={() => handleResponse('nonliving')}>
              Non-Living
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
