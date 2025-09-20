# Project Guardian - AI-Powered Digital Footprint Monitor

## Overview
Project Guardian is an AI-powered platform that analyzes children's online activity patterns to detect potential risks while maintaining privacy-first principles. The platform provides non-intrusive alerts to guardians about potential threats without exposing children's private conversations.

## Architecture

### Frontend (React Native)
- Cross-platform mobile app for guardians
- Dashboard for monitoring risk scores and alerts
- Educational resources and threat management

### Backend (Python Flask)
- RESTful API for data processing
- ML model serving and inference
- Privacy-preserving data handling

### Machine Learning Pipeline
- Toxic content detection using NLP models
- Behavioral anomaly detection
- Risk scoring algorithm

### Database (MongoDB)
- User profiles (anonymized)
- Alert history
- Threat categories and patterns

## Key Features
1. **Behavioral Anomaly Detection** - ML models identify unusual online behavior patterns
2. **Keyword & Phrase Monitoring** - NLP scanning for cyberbullying, grooming, and harmful content
3. **Platform Integration** - APIs for Discord, Instagram, Roblox
4. **Privacy-First Design** - On-device analysis and anonymized data
5. **Educational Resources** - Tailored advice for parents based on detected threats

## Project Structure
```
project-guardian/
├── backend/                 # Python Flask API
│   ├── app/
│   ├── ml_models/
│   ├── requirements.txt
│   └── config.py
├── frontend/                # React Native app
│   ├── src/
│   ├── package.json
│   └── android/
├── database/                # Database schemas and migrations
├── datasets/                # Training data and models
├── docs/                    # Documentation
└── docker/                  # Containerization
```

## Privacy Principles
- No logging of private conversations
- Anonymized data processing
- Risk alerts only (no content exposure)
- On-device analysis where possible

## Getting Started
See individual component READMEs for setup instructions.

## License
MIT License - See LICENSE file for details
