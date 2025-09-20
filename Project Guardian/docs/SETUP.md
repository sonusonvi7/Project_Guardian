# Project Guardian Setup Guide

## Overview
This guide will help you set up Project Guardian - an AI-powered digital footprint monitor for children's online safety.

## Prerequisites

### System Requirements
- Python 3.8 or higher
- Node.js 16 or higher
- MongoDB 4.4 or higher
- Redis (optional, for caching)
- Android Studio (for mobile development)
- Xcode (for iOS development, macOS only)

### Development Tools
- Git
- VS Code or your preferred IDE
- Postman or similar API testing tool

## Backend Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd project-guardian
```

### 2. Set Up Python Environment
```bash
cd backend
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables
Create a `.env` file in the backend directory:
```env
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-key-here
MONGODB_URI=mongodb://localhost:27017/project_guardian
REDIS_URL=redis://localhost:6379/0

# API Keys (get these from respective platforms)
DISCORD_CLIENT_ID=your-discord-client-id
DISCORD_CLIENT_SECRET=your-discord-client-secret
INSTAGRAM_CLIENT_ID=your-instagram-client-id
INSTAGRAM_CLIENT_SECRET=your-instagram-client-secret
```

### 5. Set Up MongoDB
```bash
# Install MongoDB (Ubuntu/Debian)
sudo apt-get install mongodb

# Start MongoDB service
sudo systemctl start mongodb

# Create database (optional, will be created automatically)
mongo
use project_guardian
```

### 6. Train ML Models
```bash
# Train toxic content classifier
python ml_models/train_toxic_classifier.py

# Train anomaly detection model
python ml_models/train_anomaly_detector.py
```

### 7. Run the Backend
```bash
python app.py
```

The API will be available at `http://localhost:5000`

## Frontend Setup

### 1. Install Node.js Dependencies
```bash
cd frontend
npm install
```

### 2. Configure API Endpoint
Update `src/services/api.js`:
```javascript
const BASE_URL = 'http://localhost:5000/api'; // Change to your backend URL
```

### 3. Run the Mobile App

#### Android
```bash
# Start Metro bundler
npm start

# In another terminal, run Android app
npm run android
```

#### iOS (macOS only)
```bash
# Install iOS dependencies
cd ios && pod install && cd ..

# Run iOS app
npm run ios
```

## Platform Integrations

### Discord Integration

1. **Create Discord Application**
   - Go to https://discord.com/developers/applications
   - Create a new application
   - Note down the Client ID and Client Secret
   - Add redirect URI: `http://localhost:3000/callback`

2. **Configure OAuth Scopes**
   - Required scopes: `identify`, `guilds`, `messages.read`
   - Note: Some scopes require bot permissions

### Instagram Integration

1. **Create Instagram App**
   - Go to https://developers.facebook.com/
   - Create a new app
   - Add Instagram Basic Display product
   - Note down the App ID and App Secret
   - Add redirect URI: `http://localhost:3000/callback`

2. **Configure Permissions**
   - Required permissions: `user_profile`, `user_media`

## Testing

### Backend API Testing
```bash
# Run tests
cd backend
python -m pytest tests/

# Test specific endpoints
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123","first_name":"Test","last_name":"User"}'
```

### Frontend Testing
```bash
cd frontend
npm test
```

## Deployment

### Backend Deployment

#### Using Docker
```bash
# Build Docker image
docker build -t project-guardian-backend .

# Run container
docker run -p 5000:5000 \
  -e MONGODB_URI=mongodb://your-mongo-host:27017/project_guardian \
  project-guardian-backend
```

#### Using Cloud Services
- **Heroku**: Use the included `Procfile`
- **AWS**: Use Elastic Beanstalk or ECS
- **Google Cloud**: Use App Engine or Cloud Run

### Frontend Deployment

#### Android
```bash
cd android
./gradlew assembleRelease
# APK will be in android/app/build/outputs/apk/release/
```

#### iOS
```bash
cd ios
xcodebuild -workspace ProjectGuardian.xcworkspace \
  -scheme ProjectGuardian \
  -configuration Release
```

## Configuration

### Risk Thresholds
Adjust risk thresholds in `backend/config.py`:
```python
HIGH_RISK_THRESHOLD = 0.8
MEDIUM_RISK_THRESHOLD = 0.5
LOW_RISK_THRESHOLD = 0.3
```

### Privacy Settings
Configure data retention in `backend/config.py`:
```python
DATA_RETENTION_DAYS = 30
ANONYMIZE_DATA = True
```

## Troubleshooting

### Common Issues

1. **MongoDB Connection Error**
   - Ensure MongoDB is running
   - Check connection string in `.env`
   - Verify database permissions

2. **ML Model Loading Error**
   - Ensure models are trained first
   - Check model file paths in config
   - Verify TensorFlow installation

3. **API Authentication Error**
   - Check JWT secret key
   - Verify token expiration settings
   - Ensure proper headers in requests

4. **Mobile App Build Error**
   - Clean build cache: `npm run clean`
   - Reinstall dependencies: `rm -rf node_modules && npm install`
   - Check React Native version compatibility

### Logs
- Backend logs: Check console output
- Mobile logs: Use React Native debugger or device logs
- Database logs: Check MongoDB logs

## Security Considerations

1. **Environment Variables**
   - Never commit `.env` files
   - Use strong, unique secret keys
   - Rotate keys regularly

2. **API Security**
   - Use HTTPS in production
   - Implement rate limiting
   - Validate all inputs

3. **Data Privacy**
   - Encrypt sensitive data
   - Implement data retention policies
   - Regular security audits

## Support

For issues and questions:
1. Check this documentation
2. Review the code comments
3. Check GitHub issues
4. Contact the development team

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

See `CONTRIBUTING.md` for detailed guidelines.
