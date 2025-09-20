# Project Guardian API Documentation

## Overview
The Project Guardian API provides endpoints for managing guardians, children, monitoring, and alerts. All endpoints require authentication except for registration and login.

## Base URL
```
http://localhost:5000/api
```

## Authentication
The API uses JWT (JSON Web Tokens) for authentication. Include the token in the Authorization header:
```
Authorization: Bearer <your-jwt-token>
```

## Endpoints

### Authentication

#### POST /auth/register
Register a new guardian account.

**Request Body:**
```json
{
  "email": "guardian@example.com",
  "password": "password123",
  "first_name": "John",
  "last_name": "Doe",
  "phone": "+1234567890"
}
```

**Response:**
```json
{
  "message": "User registered successfully",
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "user": {
    "user_id": "uuid",
    "email": "guardian@example.com",
    "first_name": "John",
    "last_name": "Doe"
  }
}
```

#### POST /auth/login
Login with email and password.

**Request Body:**
```json
{
  "email": "guardian@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "message": "Login successful",
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "user": {
    "user_id": "uuid",
    "email": "guardian@example.com",
    "first_name": "John",
    "last_name": "Doe"
  }
}
```

#### GET /auth/profile
Get guardian profile information.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
{
  "user_id": "uuid",
  "email": "guardian@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "phone": "+1234567890",
  "created_at": "2023-01-01T00:00:00Z"
}
```

#### PUT /auth/profile
Update guardian profile.

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "phone": "+1234567890"
}
```

### Guardian Management

#### GET /guardian/children
Get all children for the authenticated guardian.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
{
  "children": [
    {
      "child_id": "uuid",
      "name": "Alice",
      "age": 12,
      "platform_accounts": [
        {
          "platform": "discord",
          "username": "alice_gamer",
          "connected_at": "2023-01-01T00:00:00Z",
          "is_active": true
        }
      ],
      "monitoring_enabled": true,
      "risk_threshold": "medium",
      "created_at": "2023-01-01T00:00:00Z"
    }
  ],
  "count": 1
}
```

#### POST /guardian/children
Add a new child profile.

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "name": "Alice",
  "age": 12,
  "platform_accounts": [
    {
      "platform": "discord",
      "username": "alice_gamer",
      "account_id": "discord_user_id"
    }
  ],
  "monitoring_enabled": true,
  "risk_threshold": "medium"
}
```

#### GET /guardian/children/{child_id}
Get specific child profile.

#### PUT /guardian/children/{child_id}
Update child profile.

#### DELETE /guardian/children/{child_id}
Delete child profile (soft delete).

#### GET /guardian/dashboard
Get dashboard data for the guardian.

**Response:**
```json
{
  "children": [...],
  "recent_alerts": [...],
  "summary": {
    "total_children": 2,
    "total_alerts": 5,
    "high_risk_alerts": 1,
    "active_monitoring": 2
  }
}
```

### Monitoring

#### POST /monitoring/analyze
Analyze content for potential risks.

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "child_id": "uuid",
  "content": "Sample text to analyze",
  "platform": "discord",
  "activity_data": {
    "messages": ["message1", "message2"],
    "friends": ["friend1", "friend2"],
    "platforms": ["discord", "instagram"]
  }
}
```

**Response:**
```json
{
  "risk_assessment": {
    "overall_score": 0.3,
    "risk_level": "low",
    "toxic_score": 0.2,
    "anomaly_score": 0.1,
    "toxic_categories": [],
    "anomaly_features": {...},
    "timestamp": "2023-01-01T00:00:00Z"
  },
  "alert_created": false,
  "monitoring_active": true
}
```

#### GET /monitoring/activity/{child_id}
Get activity logs for a child.

**Query Parameters:**
- `limit`: Number of logs to return (default: 50)
- `days`: Number of days to look back (default: 7)

#### GET /monitoring/risk-trends/{child_id}
Get risk trends over time for a child.

**Query Parameters:**
- `days`: Number of days to analyze (default: 30)

### Alerts

#### GET /alerts/
Get all alerts for the guardian.

**Query Parameters:**
- `limit`: Number of alerts to return (default: 50)
- `risk_level`: Filter by risk level (high, medium, low, minimal)
- `child_id`: Filter by child ID
- `unread_only`: Show only unread alerts (true/false)

#### GET /alerts/{alert_id}
Get specific alert details.

#### PUT /alerts/{alert_id}/read
Mark alert as read.

#### PUT /alerts/mark-all-read
Mark all alerts as read.

#### GET /alerts/stats
Get alert statistics.

**Response:**
```json
{
  "total_alerts": 10,
  "unread_alerts": 3,
  "recent_alerts_7_days": 5,
  "risk_breakdown": {
    "high": 2,
    "medium": 3,
    "low": 4,
    "minimal": 1
  },
  "platform_breakdown": [
    {"_id": "discord", "count": 6},
    {"_id": "instagram", "count": 4}
  ],
  "threat_breakdown": [
    {"_id": "cyberbullying", "count": 3},
    {"_id": "predatory", "count": 2}
  ]
}
```

#### GET /alerts/educational-resources
Get educational resources based on detected threats.

**Response:**
```json
{
  "detected_threats": ["cyberbullying", "predatory"],
  "resources": {
    "cyberbullying": {
      "title": "Understanding Cyberbullying",
      "description": "Learn how to recognize and address cyberbullying incidents",
      "resources": ["https://example.com/cyberbullying-guide"],
      "tips": ["Encourage open communication", "Document incidents"]
    }
  }
}
```

## Error Responses

All endpoints may return error responses in the following format:

```json
{
  "error": "Error message description"
}
```

### Common HTTP Status Codes

- `200 OK`: Request successful
- `201 Created`: Resource created successfully
- `400 Bad Request`: Invalid request data
- `401 Unauthorized`: Authentication required or invalid token
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `409 Conflict`: Resource already exists
- `500 Internal Server Error`: Server error

## Rate Limiting

API endpoints are rate-limited to prevent abuse:
- Authentication endpoints: 5 requests per minute
- Other endpoints: 100 requests per minute

Rate limit headers are included in responses:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1640995200
```

## Data Privacy

### Anonymization
- Content is never stored in plain text
- Only content hashes and metadata are stored
- Personal identifiers are replaced with UUIDs

### Data Retention
- Activity logs: 30 days
- Alerts: 1 year
- User accounts: Until deleted

### Encryption
- Passwords are hashed using bcrypt
- OAuth tokens are encrypted
- Sensitive data is encrypted at rest

## Webhooks

Project Guardian supports webhooks for real-time notifications:

### Alert Webhook
```json
{
  "event": "alert.created",
  "data": {
    "alert_id": "uuid",
    "child_id": "uuid",
    "risk_level": "high",
    "platform": "discord",
    "created_at": "2023-01-01T00:00:00Z"
  }
}
```

### Configuration
Set webhook URL in environment variables:
```env
WEBHOOK_URL=https://your-app.com/webhook
WEBHOOK_SECRET=your-webhook-secret
```

## SDKs and Libraries

### Python
```python
import requests

# Set up client
base_url = "http://localhost:5000/api"
headers = {"Authorization": "Bearer your-token"}

# Make request
response = requests.get(f"{base_url}/guardian/children", headers=headers)
data = response.json()
```

### JavaScript
```javascript
const api = axios.create({
  baseURL: 'http://localhost:5000/api',
  headers: {
    'Authorization': 'Bearer your-token'
  }
});

// Make request
const response = await api.get('/guardian/children');
const data = response.data;
```

## Testing

### Postman Collection
Import the provided Postman collection for easy API testing:
- Authentication flows
- CRUD operations
- Error scenarios

### cURL Examples
```bash
# Register
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123","first_name":"Test","last_name":"User"}'

# Login
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'

# Get children (with token)
curl -X GET http://localhost:5000/api/guardian/children \
  -H "Authorization: Bearer your-token"
```

## Support

For API support:
1. Check this documentation
2. Review error messages
3. Test with Postman collection
4. Contact development team
