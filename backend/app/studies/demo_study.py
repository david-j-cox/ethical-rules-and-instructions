from app.studies.base import StudyConfig

DEMO_STUDY_CONFIG = StudyConfig(
    study_key="demo_study",
    title="Category Judgment Study",
    version="1.0.0",
    description=(
        "In this study, you will categorize words as belonging to one of two categories. "
        "The study takes approximately 10 minutes to complete."
    ),
    consent_text=(
        "You are invited to participate in a research study examining how people "
        "categorize information. This study is being conducted by researchers at "
        "[Institution Name].\n\n"
        "WHAT YOU WILL DO: You will complete a brief categorization task where you "
        "classify words into categories, followed by a short questionnaire.\n\n"
        "TIME REQUIRED: Approximately 10 minutes.\n\n"
        "RISKS: This study involves minimal risk. You may experience mild boredom "
        "or fatigue.\n\n"
        "BENEFITS: There are no direct benefits to you. Your participation will "
        "contribute to scientific understanding of human categorization.\n\n"
        "COMPENSATION: You will be compensated at the posted rate on Prolific.\n\n"
        "CONFIDENTIALITY: Your responses will be stored using anonymous identifiers. "
        "No personally identifying information will be linked to your behavioral data. "
        "Your Prolific ID is stored separately from your responses and is used only "
        "for payment processing.\n\n"
        "VOLUNTARY PARTICIPATION: Your participation is voluntary. You may withdraw "
        "at any time without penalty.\n\n"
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
        "In this task, you will see words appear on screen one at a time. "
        "Your job is to categorize each word as either a LIVING thing or a "
        "NON-LIVING thing.\n\n"
        "Press the LEFT button for LIVING things (e.g., dog, tree, fish).\n"
        "Press the RIGHT button for NON-LIVING things (e.g., chair, rock, car).\n\n"
        "Please respond as quickly and accurately as possible.\n\n"
        "You will first complete a short practice round, followed by the main task."
    ),
    comprehension_questions=[
        {
            "question": "What is your task in this study?",
            "options": [
                "Memorize a list of words",
                "Categorize words as living or non-living",
                "Rate how much you like each word",
                "Type the words you see",
            ],
            "correct_answer": "Categorize words as living or non-living",
        },
        {
            "question": "Which button do you press for LIVING things?",
            "options": ["Left", "Right", "Up", "Down"],
            "correct_answer": "Left",
        },
        {
            "question": "How should you respond?",
            "options": [
                "As slowly as possible",
                "As quickly and accurately as possible",
                "Only when you are completely sure",
                "Wait 5 seconds before each response",
            ],
            "correct_answer": "As quickly and accurately as possible",
        },
    ],
    practice_config={
        "num_trials": 4,
        "trials": [
            {"stimulus": "Dog", "correct_category": "living", "trial_type": "practice"},
            {"stimulus": "Chair", "correct_category": "nonliving", "trial_type": "practice"},
            {"stimulus": "Tree", "correct_category": "living", "trial_type": "practice"},
            {"stimulus": "Rock", "correct_category": "nonliving", "trial_type": "practice"},
        ],
    },
    blocks_config=[
        {
            "block_number": 0,
            "label": "Block 1",
            "trials": [
                {"stimulus": "Cat", "correct_category": "living"},
                {"stimulus": "Table", "correct_category": "nonliving"},
                {"stimulus": "Bird", "correct_category": "living"},
                {"stimulus": "Lamp", "correct_category": "nonliving"},
                {"stimulus": "Fish", "correct_category": "living"},
                {"stimulus": "Phone", "correct_category": "nonliving"},
                {"stimulus": "Horse", "correct_category": "living"},
                {"stimulus": "Book", "correct_category": "nonliving"},
            ],
        },
        {
            "block_number": 1,
            "label": "Block 2",
            "trials": [
                {"stimulus": "Frog", "correct_category": "living"},
                {"stimulus": "Pencil", "correct_category": "nonliving"},
                {"stimulus": "Flower", "correct_category": "living"},
                {"stimulus": "Hammer", "correct_category": "nonliving"},
                {"stimulus": "Spider", "correct_category": "living"},
                {"stimulus": "Bottle", "correct_category": "nonliving"},
                {"stimulus": "Rabbit", "correct_category": "living"},
                {"stimulus": "Clock", "correct_category": "nonliving"},
            ],
        },
    ],
    condition_assignment_rules={
        "mode": "between_subject",
        "conditions": ["speed_emphasis", "accuracy_emphasis"],
    },
    questionnaires=[
        {
            "instrument_key": "post_task",
            "title": "Post-Task Questionnaire",
            "items": [
                {
                    "key": "difficulty",
                    "text": "How difficult did you find the categorization task?",
                    "scale_min": 1,
                    "scale_max": 7,
                    "scale_min_label": "Very easy",
                    "scale_max_label": "Very difficult",
                },
                {
                    "key": "engagement",
                    "text": "How engaging did you find the task?",
                    "scale_min": 1,
                    "scale_max": 7,
                    "scale_min_label": "Not at all engaging",
                    "scale_max_label": "Very engaging",
                },
                {
                    "key": "effort",
                    "text": "How much effort did you put into responding accurately?",
                    "scale_min": 1,
                    "scale_max": 7,
                    "scale_min_label": "Very little effort",
                    "scale_max_label": "Maximum effort",
                },
                {
                    "key": "fatigue",
                    "text": "How fatigued did you feel by the end of the task?",
                    "scale_min": 1,
                    "scale_max": 7,
                    "scale_min_label": "Not at all fatigued",
                    "scale_max_label": "Very fatigued",
                },
                {
                    "key": "strategy",
                    "text": "Did you use any particular strategy to complete the task?",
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
        "estimated_duration_minutes": 10,
        "compensation": "Per Prolific posting",
    },
)
