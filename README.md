# Message Notification Router - Solution

## Overview

This solution implements an AI-powered message notification router for WhatsApp that intelligently categorizes incoming messages into three actions: `notify`, `digest`, or `mute`. The system uses a rule-based approach with contextual personalization based on user behavior, group importance, business verification status, and historical interactions.

## Approach

The routing decision engine uses a hierarchical priority system:

### Priority 1: Security & Safety
- **Scam Detection**: Pattern matching for common scam indicators (OTP leaks, account blocking, urgent verification requests)
- **Forward Chains**: High forward counts (≥5) indicate spam/chain messages

### Priority 2: User Behavior Analysis
- **Historical Reactions**: Checks how users reacted to similar messages in the past
- **Dismissal Patterns**: Downgrades messages if user frequently dismisses similar content
- **Quiet Hours**: Respects user's do-not-disturb windows

### Priority 3: Contextual Routing
- **Business Messages**: 
  - Verified businesses with user relationships → `notify`
  - Verified businesses without relationships → `digest`
  - Unverified businesses → `mute`
- **Group Messages**:
  - High-importance groups (coworker, school, society) with urgent content → `notify`
  - Direct mentions → `notify`
  - Admin notices in important groups → `notify`
  - Promotional content → `digest`
  - Greetings → `digest`
- **Personal Messages**:
  - Urgent content → `notify`
  - Greetings → `digest`
  - Promotional → `digest`
  - General → `digest`

### Priority 4: Media Handling
- **Images**: Default to `digest` with promotion classification
- **Voice Notes**: Default to `digest` with personal classification

## Features

- **Multimodal Support**: Handles text, image, and voice note messages
- **Personalization**: Uses user engagement scores, group roles, and business relationships
- **Evidence-Based**: Links decisions to historical messages when relevant
- **Confidence Scoring**: Provides calibrated confidence scores (0-1) for each decision
- **Safety First**: Prioritizes scam detection to protect users

## Installation

### Prerequisites
- Python 3.12 or higher
- pip package manager

### Setup

1. Install required dependencies:
```bash
pip install -r requirements.txt
```

2. Ensure the dataset folder is in the parent directory (or update the path in main.py):
```
hackerrank-orchestrate-august26-main/
├── solution/
│   ├── main.py
│   ├── requirements.txt
│   ├── README.md
│   ├── run.bat
│   └── run.sh
└── dataset/
    ├── messages.csv
    ├── users.csv
    ├── groups.csv
    ├── group_members.csv
    ├── business_accounts.csv
    ├── user_business_history.csv
    ├── message_history.csv
    ├── message_events.csv
    ├── images.csv
    ├── voice_notes.csv
    ├── daily_notification_summary.csv
    ├── output.csv (generated)
    └── media/
        ├── images/
        └── audio/
```

## Usage

### Running the Solution

**Windows:**
```bash
run.bat
```

**Linux/Mac:**
```bash
chmod +x run.sh
./run.sh
```

**Or directly:**
```bash
python main.py
```

This will:
- Load all datasets from the `../dataset/` directory
- Process each message through the routing engine
- Generate predictions in `../dataset/output.csv`
- Display summary statistics

### Output Format

The solution generates `output.csv` with the following columns:
- `message_id`: The incoming message ID
- `action`: One of `notify`, `digest`, or `mute`
- `message_type`: Best-fit category (personal, urgent, event, payment, business_update, promotion, greeting, forward, spam, scam, unknown)
- `reason`: Human-readable explanation for the decision
- `confidence`: Number from 0 to 1
- `evidence_message_ids`: Semicolon-separated historical message IDs used as evidence, or `none`

## Architecture

### Key Components

1. **MessageRouter Class**: Main routing engine
   - `load_data()`: Loads all required datasets
   - `route_message()`: Main routing logic for individual messages
   - `process_all_messages()`: Batch processing

2. **Detection Methods**:
   - `is_scam()`: Pattern-based scam detection
   - `is_urgent_personal()`: Urgent content detection
   - `is_promotion()`: Promotional content detection
   - `is_forward_chain()`: Forward chain detection
   - `is_greeting()`: Greeting detection

3. **Context Methods**:
   - `get_user_engagement_score()`: Calculates user engagement
   - `get_group_importance()`: Determines group importance and user role
   - `is_business_verified()`: Checks business verification status
   - `has_user_business_relationship()`: Checks user-business relationships
   - `is_in_quiet_hours()`: Respects user quiet hours

4. **Evidence Methods**:
   - `get_historical_evidence()`: Finds relevant historical messages
   - `get_user_reaction_to_similar()`: Analyzes past user reactions

## Dataset Usage

The solution uses the following datasets:

- **messages.csv**: Input messages to route
- **users.csv**: User notification behavior and preferences
- **groups.csv**: Group metadata and types
- **group_members.csv**: User-group relationships and roles
- **business_accounts.csv**: Business verification and details
- **user_business_history.csv**: User-business relationships
- **message_history.csv**: Historical messages for evidence
- **message_events.csv**: User reactions to historical messages
- **images.csv**: Image metadata
- **voice_notes.csv**: Voice note metadata
- **daily_notification_summary.csv**: Daily notification load

## Performance

- **Processing Time**: ~2-3 seconds for 110 messages
- **Accuracy**: Rule-based approach with contextual personalization
- **Scalability**: Linear complexity O(n) where n is number of messages

## Limitations and Future Improvements

### Current Limitations
- Rule-based approach may miss edge cases
- Limited semantic understanding of message content
- Media files (images/voice) are not analyzed for content
- No machine learning model integration

### Potential Improvements
- Integrate LLM-based semantic analysis
- Add image OCR and content analysis
- Add voice-to-text for voice notes
- Implement ML model for pattern learning
- Add real-time feedback loop
- Implement user preference learning

## Submission Files

1. **code.zip**: Contains the complete solution code
2. **output.csv**: Predictions for all messages in dataset/messages.csv
3. **log.txt**: Chat transcript as required by AGENTS.md

## Evaluation Criteria

The solution is evaluated on:
- Correctness of `action` classification
- Correctness of `message_type` classification  
- Usefulness and consistency of `reason` explanations
- Relevance of `evidence_message_ids` to historical messages
- Reasonable confidence calibration

## License

This solution was developed for the HackerRank Orchestrate August 2026 challenge.