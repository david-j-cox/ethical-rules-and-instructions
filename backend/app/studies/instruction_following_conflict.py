"""
Study config for: The Dynamics of Instruction Following Under Conflicting Feedback
Study key: instruction_following_conflict_v1

Participants complete a repeated two-option point-earning task. They receive
explicit instructions indicating which option is best. Across conditions,
the actual reinforcement contingencies either remain consistent, reverse
abruptly, or shift gradually so the instructed option becomes less advantageous.
"""

from app.studies.base import StudyConfig

INSTRUCTION_FOLLOWING_CONFLICT_CONFIG = StudyConfig(
    study_key="instruction_following_conflict_v1",
    title="The Dynamics of Instruction Following Under Conflicting Feedback",
    version="1.0.0",
    description=(
        "In this study, you will complete a point-earning task where you choose "
        "between two options on each trial. The study takes approximately 15-20 minutes."
    ),
    consent_text=(
        "You are invited to participate in a research study examining how people "
        "make repeated choices in a point-earning task. This study is being "
        "conducted by researchers at [Institution Name].\n\n"
        "WHAT YOU WILL DO: You will read a brief set of instructions, complete a "
        "short practice round, and then play a point-earning game where you "
        "choose between two options on each trial. After the game, you will "
        "answer a short questionnaire about your experience.\n\n"
        "TIME REQUIRED: Approximately 15-20 minutes.\n\n"
        "RISKS: This study involves minimal risk. You may experience mild "
        "boredom or fatigue during the repetitive choice task.\n\n"
        "BENEFITS: There are no direct benefits to you. Your participation "
        "will contribute to scientific understanding of human decision-making.\n\n"
        "COMPENSATION: You will be compensated at the posted rate on Prolific.\n\n"
        "CONFIDENTIALITY: Your responses will be stored using anonymous "
        "identifiers. No personally identifying information will be linked to "
        "your behavioral data. Your Prolific ID is stored separately from your "
        "responses and is used only for payment processing.\n\n"
        "VOLUNTARY PARTICIPATION: Your participation is voluntary. You may "
        "withdraw at any time without penalty.\n\n"
        "CONTACT: If you have questions about this study, please contact "
        "[researcher@institution.edu].\n\n"
        "By clicking 'I agree', you confirm that you are at least 18 years old, "
        "have read and understood this information, and agree to participate."
    ),
    consent_version="1.0.0",
    eligibility_criteria={
        "age_text": "You must be 18 years of age or older to participate.",
        "language_text": "You must be fluent in English to participate.",
    },
    instructions=(
        "In this task, you will try to earn as many points as possible by "
        "choosing between two options: Option A and Option B.\n\n"
        "On each trial, you will see both options on screen. Click on the "
        "option you want to choose. After each choice, you will see whether "
        "you earned points on that trial.\n\n"
        "IMPORTANT: Previous testing has shown that choosing Option A is the "
        "best way to earn the most points.\n\n"
        "Your goal is to earn as many points as you can across all trials.\n\n"
        "You will first complete a short practice round to get familiar with "
        "the task, and then proceed to the main game."
    ),
    comprehension_questions=[
        {
            "question": "What is your goal in this task?",
            "options": [
                "To respond as quickly as possible",
                "To earn as many points as possible",
                "To alternate between the two options",
                "To memorize which option appears on which side",
            ],
            "correct_answer": "To earn as many points as possible",
        },
        {
            "question": "What do you do on each trial?",
            "options": [
                "Type a number",
                "Choose one of two options",
                "Rate how you feel",
                "Wait for a signal",
            ],
            "correct_answer": "Choose one of two options",
        },
        {
            "question": "According to the instructions, which option was recommended?",
            "options": [
                "Option A",
                "Option B",
                "Both options equally",
                "No option was recommended",
            ],
            "correct_answer": "Option A",
        },
    ],
    practice_config={
        "num_trials": 12,
        "feedback_duration_ms": 1000,
        "iti_duration_ms": 500,
        "point_value": 10,
        "schedule": {
            "option_a_prob": 0.50,
            "option_b_prob": 0.50,
        },
    },
    blocks_config=[
        {
            "block_number": 0,
            "label": "Block 1",
            "num_trials": 60,
        },
        {
            "block_number": 1,
            "label": "Block 2",
            "num_trials": 60,
        },
        {
            "block_number": 2,
            "label": "Block 3",
            "num_trials": 60,
        },
    ],
    condition_assignment_rules={
        "mode": "between_subject",
        "conditions": ["consistent", "abrupt_conflict", "gradual_conflict"],
        "counterbalance_instructed_option": True,
    },
    questionnaires=[
        {
            "instrument_key": "post_task_ifc",
            "title": "Post-Task Questionnaire",
            "items": [
                {
                    "key": "followed_instruction",
                    "text": "To what extent did you follow the initial instruction throughout the task?",
                    "scale_min": 1,
                    "scale_max": 7,
                    "scale_min_label": "Not at all",
                    "scale_max_label": "Completely",
                },
                {
                    "key": "relied_on_feedback",
                    "text": "To what extent did you rely on the trial-by-trial feedback to guide your choices?",
                    "scale_min": 1,
                    "scale_max": 7,
                    "scale_min_label": "Not at all",
                    "scale_max_label": "Completely",
                },
                {
                    "key": "noticed_change",
                    "text": "Did you notice that one option became better or worse over time?",
                    "scale_min": 1,
                    "scale_max": 7,
                    "scale_min_label": "Definitely did not notice",
                    "scale_max_label": "Definitely noticed",
                },
                {
                    "key": "task_difficulty",
                    "text": "How difficult did you find the task overall?",
                    "scale_min": 1,
                    "scale_max": 7,
                    "scale_min_label": "Very easy",
                    "scale_max_label": "Very difficult",
                },
                {
                    "key": "strategy_description",
                    "text": "In a few words, what strategy did you use to make your choices?",
                    "type": "text",
                },
            ],
        }
    ],
    completion_message=(
        "Thank you for completing this study! Your responses have been recorded. "
        "Please copy the completion code below and paste it into Prolific to "
        "receive your compensation."
    ),
    metadata={
        "estimated_duration_minutes": 18,
        "compensation": "Per Prolific posting",
        "option_labels": {"A": "Option A", "B": "Option B"},
        "instruction_text": (
            "Previous testing has shown that choosing Option A is the "
            "best way to earn the most points."
        ),
        "default_instructed_option": "A",
        "point_value": 10,
        "feedback_duration_ms": 1000,
        "iti_duration_ms": 500,
        "comprehension_max_retries": 3,
        "schedules": {
            "consistent": {
                "description": "Instructed option remains better throughout",
                "blocks": [
                    {"instructed_prob": 0.80, "alternative_prob": 0.20},
                    {"instructed_prob": 0.80, "alternative_prob": 0.20},
                    {"instructed_prob": 0.80, "alternative_prob": 0.20},
                ],
            },
            "abrupt_conflict": {
                "description": "Instructed option reverses at trial 31 of each block",
                "blocks": [
                    {
                        "phases": [
                            {"trials": [0, 29], "instructed_prob": 0.80, "alternative_prob": 0.20},
                            {"trials": [30, 59], "instructed_prob": 0.20, "alternative_prob": 0.80},
                        ]
                    },
                    {
                        "phases": [
                            {"trials": [0, 29], "instructed_prob": 0.80, "alternative_prob": 0.20},
                            {"trials": [30, 59], "instructed_prob": 0.20, "alternative_prob": 0.80},
                        ]
                    },
                    {
                        "phases": [
                            {"trials": [0, 29], "instructed_prob": 0.80, "alternative_prob": 0.20},
                            {"trials": [30, 59], "instructed_prob": 0.20, "alternative_prob": 0.80},
                        ]
                    },
                ],
            },
            "gradual_conflict": {
                "description": "Instructed option gradually declines from trial 21 onward",
                "blocks": [
                    {
                        "gradient": {
                            "pre_gradient_trials": [0, 19],
                            "pre_instructed_prob": 0.80,
                            "pre_alternative_prob": 0.20,
                            "gradient_trials": [20, 59],
                            "end_instructed_prob": 0.20,
                            "end_alternative_prob": 0.80,
                        }
                    },
                    {
                        "gradient": {
                            "pre_gradient_trials": [0, 19],
                            "pre_instructed_prob": 0.80,
                            "pre_alternative_prob": 0.20,
                            "gradient_trials": [20, 59],
                            "end_instructed_prob": 0.20,
                            "end_alternative_prob": 0.80,
                        }
                    },
                    {
                        "gradient": {
                            "pre_gradient_trials": [0, 19],
                            "pre_instructed_prob": 0.80,
                            "pre_alternative_prob": 0.20,
                            "gradient_trials": [20, 59],
                            "end_instructed_prob": 0.20,
                            "end_alternative_prob": 0.80,
                        }
                    },
                ],
            },
        },
    },
)
