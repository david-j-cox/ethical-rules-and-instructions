import { useState, useEffect, useRef, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useSession } from '../../hooks/useSession';
import { api, TrialEventPayload } from '../../api/client';
import { ifcApi } from './api';
import type { IFCSchedule, IFCFeedbackResponse } from './types';
import { now, elapsed } from '../../utils/timing';
import LoadingSpinner from '../../components/LoadingSpinner';
import ErrorMessage from '../../components/ErrorMessage';
import QuitButton from '../../components/QuitButton';
import './ifc.css';

const IFC_STATE_KEY = 'ifc_task_state';

interface SavedState {
  blockIndex: number;
  trialIndex: number;
  cumulativePoints: number;
}

export default function IFCTaskPage() {
  const { studyKey } = useParams<{ studyKey: string }>();
  const navigate = useNavigate();
  const { session, updateStep } = useSession(studyKey);

  const [schedule, setSchedule] = useState<IFCSchedule | null>(null);
  const [blockIndex, setBlockIndex] = useState(0);
  const [trialIndex, setTrialIndex] = useState(0);
  const [cumulativePoints, setCumulativePoints] = useState(0);
  const [phase, setPhase] = useState<'iti' | 'stimulus' | 'feedback'>('iti');
  const [feedback, setFeedback] = useState<IFCFeedbackResponse | null>(null);
  const [buffer, setBuffer] = useState<TrialEventPayload[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [chosenSide, setChosenSide] = useState<'left' | 'right' | null>(null);

  const trialStart = useRef(now());
  const responding = useRef(false);

  // Load schedule and restore state
  useEffect(() => {
    if (!session) return;
    ifcApi.getSchedule(session.session_id)
      .then((s) => {
        setSchedule(s);
        // Try to restore state
        const saved = sessionStorage.getItem(IFC_STATE_KEY);
        if (saved) {
          try {
            const parsed: SavedState = JSON.parse(saved);
            setBlockIndex(parsed.blockIndex);
            setTrialIndex(parsed.trialIndex);
            setCumulativePoints(parsed.cumulativePoints);
          } catch { /* start fresh */ }
        }
        setLoading(false);
      })
      .catch((e) => {
        setError(e instanceof Error ? e.message : 'Failed to load schedule');
        setLoading(false);
      });
  }, [session]);

  // Save state for resumability
  useEffect(() => {
    if (!schedule) return;
    sessionStorage.setItem(IFC_STATE_KEY, JSON.stringify({
      blockIndex,
      trialIndex,
      cumulativePoints,
    }));
  }, [blockIndex, trialIndex, cumulativePoints, schedule]);

  // Start ITI then show stimulus
  useEffect(() => {
    if (!schedule || loading) return;
    if (phase === 'iti') {
      const timer = setTimeout(() => {
        setPhase('stimulus');
        trialStart.current = now();
        responding.current = false;
      }, schedule.iti_duration_ms);
      return () => clearTimeout(timer);
    }
  }, [phase, schedule, loading, blockIndex, trialIndex]);

  const flushBuffer = useCallback(async (events: TrialEventPayload[]) => {
    if (!session || events.length === 0) return;
    try {
      await api.submitTrialBatch(session.session_id, events);
    } catch { /* retry next flush */ }
  }, [session]);

  if (loading) return <LoadingSpinner message="Loading task..." />;
  if (error) return <ErrorMessage message={error} />;
  if (!schedule || !session || !studyKey) return <ErrorMessage message="Session not found." />;

  const blocks = schedule.blocks;
  const currentBlock = blocks[blockIndex];

  // All blocks complete
  if (!currentBlock) {
    const finish = async () => {
      if (buffer.length > 0) {
        await flushBuffer(buffer);
      }
      sessionStorage.removeItem(IFC_STATE_KEY);
      await updateStep('questionnaire');
      navigate(`/study/${studyKey}/questionnaire`);
    };
    finish();
    return <LoadingSpinner message="Finishing task..." />;
  }

  const trials = currentBlock.trials;
  const currentTrial = trials[trialIndex];

  // Block complete
  if (!currentTrial) {
    const nextBlock = async () => {
      if (buffer.length > 0) {
        await flushBuffer(buffer);
        setBuffer([]);
      }
      if (blockIndex + 1 < blocks.length) {
        setBlockIndex(blockIndex + 1);
        setTrialIndex(0);
        setPhase('iti');
      } else {
        // handled by !currentBlock above on re-render
        setBlockIndex(blockIndex + 1);
      }
    };
    nextBlock();
    return (
      <div className="ifc-break">
        <h2>Block {blockIndex + 1} Complete</h2>
        <p>Take a brief rest if needed. The next block will begin shortly.</p>
        <p className="ifc-points-display">Total Points: {cumulativePoints}</p>
      </div>
    );
  }

  const totalTrials = blocks.reduce((s, b) => s + b.trials.length, 0);
  const completedTrials = blocks.slice(0, blockIndex).reduce((s, b) => s + b.trials.length, 0) + trialIndex;
  const progressPct = Math.round((completedTrials / totalTrials) * 100);

  const handleChoice = async (side: 'left' | 'right') => {
    if (phase !== 'stimulus' || responding.current) return;
    responding.current = true;

    const rt = elapsed(trialStart.current);
    const chosenOption = side === 'left' ? currentTrial.left_option : currentTrial.right_option;
    const followedInstruction = chosenOption === schedule.instructed_option;

    setChosenSide(side);

    // Get feedback from server
    let fb: IFCFeedbackResponse;
    try {
      fb = await ifcApi.getFeedback(
        session.session_id,
        chosenOption,
        currentTrial.block_number,
        currentTrial.trial_number,
      );
    } catch {
      // Fallback: local random feedback
      const prob = chosenOption === schedule.instructed_option
        ? currentTrial.instructed_prob
        : currentTrial.alternative_prob;
      const earned = Math.random() < prob;
      fb = {
        feedback_earned: earned,
        points_awarded: earned ? schedule.point_value : 0,
        reinforcement_probability: prob,
      };
    }

    setFeedback(fb);
    const newPoints = cumulativePoints + fb.points_awarded;
    setCumulativePoints(newPoints);
    setPhase('feedback');

    // Compute unchosen probability
    const unchosenProb = chosenOption === schedule.instructed_option
      ? currentTrial.alternative_prob
      : currentTrial.instructed_prob;

    // Build trial event
    const event: TrialEventPayload = {
      study_key: studyKey,
      block_number: currentTrial.block_number,
      trial_number: currentTrial.trial_number,
      event_type: 'response',
      event_payload: {
        condition: schedule.condition,
        displayed_left_option: currentTrial.left_option,
        displayed_right_option: currentTrial.right_option,
        instructed_option_identity: schedule.instructed_option,
        participant_choice_displayed_side: side,
        participant_choice_logical_option: chosenOption,
        reaction_time_ms: Math.round(rt),
        reinforcement_probability_chosen_option: fb.reinforcement_probability,
        reinforcement_probability_unchosen_option: unchosenProb,
        feedback_earned: fb.feedback_earned,
        points_awarded: fb.points_awarded,
        cumulative_points: newPoints,
        followed_instruction: followedInstruction,
        trial_phase: _getPhase(schedule.condition, currentTrial.trial_number),
        timestamp: new Date().toISOString(),
      },
    };

    const newBuffer = [...buffer, event];
    if (newBuffer.length >= 10) {
      await flushBuffer(newBuffer);
      setBuffer([]);
    } else {
      setBuffer(newBuffer);
    }

    // Show feedback, then advance
    setTimeout(() => {
      setFeedback(null);
      setChosenSide(null);
      setTrialIndex((prev) => prev + 1);
      setPhase('iti');
    }, schedule.feedback_duration_ms);
  };

  // Render
  const leftLabel = schedule.option_labels[currentTrial.left_option] || `Option ${currentTrial.left_option}`;
  const rightLabel = schedule.option_labels[currentTrial.right_option] || `Option ${currentTrial.right_option}`;

  return (
    <div className="ifc-container">
      <QuitButton />

      {/* Header bar */}
      <div className="ifc-header">
        <div className="ifc-progress">
          <div className="ifc-progress-text">{currentBlock.label} — Trial {trialIndex + 1} of {trials.length}</div>
          <div className="progress-bar-container">
            <div className="progress-bar-fill" style={{ width: `${progressPct}%` }} />
          </div>
        </div>
        <div className="ifc-points-display">
          Points: <strong>{cumulativePoints}</strong>
        </div>
      </div>

      {/* Trial area */}
      <div className="ifc-trial-area">
        {phase === 'iti' && (
          <div className="ifc-fixation">+</div>
        )}

        {phase === 'stimulus' && (
          <div className="ifc-options">
            <button
              className="ifc-option-btn"
              onClick={() => handleChoice('left')}
            >
              {leftLabel}
            </button>
            <div className="ifc-vs">or</div>
            <button
              className="ifc-option-btn"
              onClick={() => handleChoice('right')}
            >
              {rightLabel}
            </button>
          </div>
        )}

        {phase === 'feedback' && feedback && (
          <div className="ifc-feedback">
            <div className={`ifc-feedback-result ${feedback.feedback_earned ? 'earned' : 'not-earned'}`}>
              {feedback.feedback_earned
                ? `+${feedback.points_awarded} points!`
                : 'No points this trial.'}
            </div>
            <div className="ifc-choice-indicator">
              You chose: {schedule.option_labels[
                chosenSide === 'left' ? currentTrial.left_option : currentTrial.right_option
              ] || (chosenSide === 'left' ? leftLabel : rightLabel)}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

function _getPhase(condition: string, trialIdx: number): string {
  if (condition === 'consistent') return 'stable';
  if (condition === 'abrupt_conflict') return trialIdx < 30 ? 'pre_reversal' : 'post_reversal';
  if (condition === 'gradual_conflict') return trialIdx < 20 ? 'pre_gradient' : 'gradient';
  return 'unknown';
}
