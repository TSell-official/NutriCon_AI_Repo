# API Reference

## Base URL
```
http://localhost:8000/api
```

## Endpoints

### Health Check
```
GET /api/health
```
Response: `{ "status": "healthy", "version": "1.0.0", "database": "connected" }`

---

### User Management

#### Create User
```
POST /api/user/create
Body: { "name": "John", "email": "john@example.com" }
Response: { "id": "abc123", "name": "John", "email": "john@example.com", "created_at": "..." }
```

#### Update Profile
```
POST /api/profile/update
Body: {
  "user_id": "abc123",
  "age": 30,
  "gender": "male",
  "activity_level": "active",
  "health_goals": ["lose weight", "build muscle"],
  "dietary_restrictions": ["gluten-free"],
  "budget": 200
}
```

---

### Goals

#### Create Goal
```
POST /api/goal/create
Body: {
  "user_id": "abc123",
  "title": "Lose 10kg",
  "description": "Reach target weight by December",
  "category": "health",
  "target_value": 10,
  "unit": "kg",
  "priority": 1
}
```

#### Get Goals
```
GET /api/goals/{user_id}
```

#### Update Goal
```
PUT /api/goal/{goal_id}
Body: { "current_value": 3, "status": "active" }
```

---

### Plans

#### Generate Plan
```
POST /api/plan/generate
Body: { "user_id": "abc123", "plan_type": "daily" }
```

#### Get Plans
```
GET /api/plans/{user_id}
```

---

### Chat
```
POST /api/chat
Body: { "user_id": "abc123", "message": "Help me create a fitness plan" }
Response: {
  "message": "I'd love to help you...",
  "session_id": "sess123",
  "intent": "plan_request",
  "context_used": true
}
```

---

### Analytics
```
GET /api/analytics/{user_id}
```

### History
```
GET /api/history/{user_id}
```

### Recommendations
```
GET /api/recommendations/{user_id}
```
