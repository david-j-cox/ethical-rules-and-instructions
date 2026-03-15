import { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useStudyConfig } from '../../hooks/useStudyConfig';
import { useSession } from '../../hooks/useSession';
import { api } from '../../api/client';
import { ifcApi } from './api';
import type { IFCSchedule } from './types';
import { now, elapsed } from '../../utils/timing';
import LoadingSpinner from '../../components/LoadingSpinner';
import ErrorMessage from '../../components/ErrorMessage';
import QuitButton from '../../components/QuitButton';
import './ifc.css';

export default function IFCPracticePage() {
  const { studyKey } = useParams<{ studyKey: string }>();
  const navigate = useNavigate();
  const { config, loading: configLoading } = useStudyConfig(studyKey);
  const { session, updateStep } = useSession(studyKey);

  const [schedule, setSchedule] = useState<IFCSchedule | null>(null);
  const [trialIndex, setTrialIndex] = useState(0);
  const [cumulativePoints, setCumulativePoints] = useState(0);
  const [phase, setPhase] = useState<'iti' | 'stimulus' | 'feedback'>('iti');
  const [feedbackText, setFeedbackText] = useState('');
  const [feedbackEarned, setFeedbackEarned] = useState(false);
  const [loading, setLoading] = useState(true);

  const trialStart = useRef(now());
  const responding = useRef(false);

  useEffect(() => {
    if (!session) return;
    ifcApi.getSchedule(session.session_id)
      .then((s) => {
        setSchedule(s);
        setLoading(false);
      })
      .catch(() => setLoading(false));
  }, [session]);

  // ITI timer
  useEffect(() => {
    if (!config || loading) return;
    const itiMs = (config.practice_config as unknown as Record<string, unknown>)?.iti_duration_ms as number || 500;
    if (phase === 'iti') {
      const timer = setTimeout(() => {
        setPhase('stimulus');
        trialStart.current = now();
        responding.current = false;
      }, itiMs);
      return () => clearTimeout(timer);
    }
  }, [phase, config, loading]);

  if (configLoading || loading) return <LoadingSpinner />;
  if (!config || !session || !studyKey) return <ErrorMessage message="Session not found." />;
  if (!schedule) return <ErrorMessage message="Schedule not loaded." />;

  const practiceConfig = config.practice_config as unknown as Record<string, unknown> | null;
  if (!practiceConfig) {
    updateStep('task');
    navigate(`/study/${studyKey}/task`, { replace: true });
    return null;
  }

  const numTrials = (practiceConfig.num_trials as number) || 12;
  const feedbackDuration = (practiceConfig.feedback_duration_ms as number) || 1000;
  const pointValue = (practiceConfig.point_value as number) || 10;
  const practiceSchedule = practiceConfig.schedule as Record<string, number>;
  const optionAProb = practiceSchedule?.option_a_prob ?? 0.5;
  const optionBProb = practiceSchedule?.option_b_prob ?? 0.5;

  if (trialIndex >= numTrials) {
    const goToTask = async () => {
      await updateStep('task');
      navigate(`/study/${studyKey}/task`);
    };
    goToTask();
    return <LoadingSpinner message="Starting main task..." />;
  }

  // Generate left/right for practice deterministically
  const rng = ((trialIndex * 7 + 13) % 2 === 0);
  const leftOption = rng ? 'A' : 'B';
  const rightOption = rng ? 'B' : 'A';
  const leftLabel = schedule.option_labels[leftOption] || `Option ${leftOption}`;
  const rightLabel = schedule.option_labels[rightOption] || `Option ${rightOption}`;

  const handleChoice = async (side: 'left' | 'right') => {
    if (phase !== 'stimulus' || responding.current) return;
    responding.current = true;

    const rt = elapsed(trialStart.current);
    const chosenOption = side === 'left' ? leftOption : rightOption;
    const prob = chosenOption === 'A' ? optionAProb : optionBProb;
    const earned = Math.random() < prob;
    const points = earned ? pointValue : 0;

    setCumulativePoints((prev) => prev + points);
    setFeedbackEarned(earned);
    setFeedbackText(earned ? `+${points} points!` : 'No points this trial.');
    setPhase('feedback');

    // Log practice trial
    await api.submitTrial(session.session_id, {
      study_key: studyKey,
      block_number: -1,
      trial_number: trialIndex,
      event_type: 'practice_response',
      event_payload: {
        displayed_left_option: leftOption,
        displayed_right_option: rightOption,
        participant_choice_displayed_side: side,
        participant_choice_logical_option: chosenOption,
        reaction_time_ms: Math.round(rt),
        feedback_earned: earned,
        points_awarded: points,
        cumulative_points: cumulativePoints + points,
      },
    });

    setTimeout(() => {
      setPhase('iti');
      setTrialIndex((prev) => prev + 1);
    }, feedbackDuration);
  };

  return (
    <div className="ifc-container">
      <QuitButton />
      <div className="ifc-header">
        <div className="ifc-progress">
          <span className="practice-label">Practice</span>
          <div className="ifc-progress-text">Trial {trialIndex + 1} of {numTrials}</div>
        </div>
        <div className="ifc-points-display">
          Points: <strong>{cumulativePoints}</strong>
        </div>
      </div>

      <div className="ifc-trial-area">
        {phase === 'iti' && <div className="ifc-fixation">+</div>}

        {phase === 'stimulus' && (
          <div className="ifc-options">
            <button className="ifc-option-btn" onClick={() => handleChoice('left')}>
              {leftLabel}
            </button>
            <div className="ifc-vs">or</div>
            <button className="ifc-option-btn" onClick={() => handleChoice('right')}>
              {rightLabel}
            </button>
          </div>
        )}

        {phase === 'feedback' && (
          <div className="ifc-feedback">
            <div className={`ifc-feedback-result ${feedbackEarned ? 'earned' : 'not-earned'}`}>
              {feedbackText}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
