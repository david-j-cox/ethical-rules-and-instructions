import { useState, useEffect, useRef, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useStudyConfig } from '../hooks/useStudyConfig';
import { useSession } from '../hooks/useSession';
import { api, TrialEventPayload } from '../api/client';
import { now, elapsed } from '../utils/timing';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';
import ProgressBar from '../components/ProgressBar';
import QuitButton from '../components/QuitButton';

export default function TaskPage() {
  const { studyKey } = useParams<{ studyKey: string }>();
  const navigate = useNavigate();
  const { config, loading } = useStudyConfig(studyKey);
  const { session, updateStep } = useSession(studyKey);
  const [blockIndex, setBlockIndex] = useState(0);
  const [trialIndex, setTrialIndex] = useState(0);
  const [buffer, setBuffer] = useState<TrialEventPayload[]>([]);
  const trialStart = useRef(now());
  const [transitioning, setTransitioning] = useState(false);

  useEffect(() => {
    trialStart.current = now();
  }, [blockIndex, trialIndex]);

  // Autosave buffer every 5 trials
  const flushBuffer = useCallback(async (events: TrialEventPayload[]) => {
    if (!session || events.length === 0) return;
    try {
      await api.submitTrialBatch(session.session_id, events);
    } catch {
      // Will retry on next flush
    }
  }, [session]);

  if (loading) return <LoadingSpinner />;
  if (!config || !session || !studyKey) return <ErrorMessage message="Session not found." />;

  const blocks = config.blocks_config;
  if (blocks.length === 0) {
    updateStep('questionnaire');
    navigate(`/study/${studyKey}/questionnaire`, { replace: true });
    return null;
  }

  const currentBlock = blocks[blockIndex];
  if (!currentBlock) {
    // All blocks done
    return <LoadingSpinner message="Finishing task..." />;
  }

  const trials = currentBlock.trials;
  const currentTrial = trials[trialIndex];
  const totalTrials = blocks.reduce((sum, b) => sum + b.trials.length, 0);
  const completedTrials = blocks
    .slice(0, blockIndex)
    .reduce((sum, b) => sum + b.trials.length, 0) + trialIndex;

  if (!currentTrial && !transitioning) {
    // Block complete - move to next block or finish
    setTransitioning(true);
    const finishBlock = async () => {
      // Flush remaining buffer
      if (buffer.length > 0) {
        await flushBuffer(buffer);
        setBuffer([]);
      }

      if (blockIndex + 1 < blocks.length) {
        setBlockIndex(blockIndex + 1);
        setTrialIndex(0);
        setTransitioning(false);
      } else {
        // All blocks done
        await updateStep('questionnaire');
        navigate(`/study/${studyKey}/questionnaire`);
      }
    };
    finishBlock();
    return <LoadingSpinner message="Loading next block..." />;
  }

  if (!currentTrial) return <LoadingSpinner />;

  const handleResponse = async (response: string) => {
    const rt = elapsed(trialStart.current);
    const event: TrialEventPayload = {
      study_key: studyKey,
      block_number: blockIndex,
      trial_number: trialIndex,
      event_type: 'response',
      event_payload: {
        stimulus: currentTrial.stimulus,
        response,
        correct_category: currentTrial.correct_category,
        correct: response === currentTrial.correct_category,
        rt_ms: Math.round(rt),
      },
    };

    const newBuffer = [...buffer, event];

    // Flush every 5 trials
    if (newBuffer.length >= 5) {
      await flushBuffer(newBuffer);
      setBuffer([]);
    } else {
      setBuffer(newBuffer);
    }

    setTrialIndex((prev) => prev + 1);
  };

  return (
    <div>
      <QuitButton />
      <ProgressBar current={8} total={10} label={`Trial ${completedTrials + 1} of ${totalTrials}`} />
      <div className="trial-container">
        <div className="block-label">{currentBlock.label}</div>
        <div className="stimulus-display">{currentTrial.stimulus}</div>
        <div className="response-buttons">
          <button className="btn btn-primary" onClick={() => handleResponse('living')}>
            Living
          </button>
          <button className="btn btn-primary" onClick={() => handleResponse('nonliving')}>
            Non-Living
          </button>
        </div>
      </div>
    </div>
  );
}
