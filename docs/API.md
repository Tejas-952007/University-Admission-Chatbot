# 📡 API Reference

Complete API documentation for the University Admission Chatbot backend.

---

## Base URL

```
http://localhost:5001
```

For production deployments, replace with your domain.

---

## Endpoints

### 1. GET `/`

**Description**: Serves the main chatbot interface (HTML).

**Request**:
```http
GET / HTTP/1.1
Host: localhost:5001
```

**Response**:
- **Content-Type**: `text/html`
- **Status**: `200 OK`
- **Body**: HTML page (index.html)

**Example**:
```bash
curl http://localhost:5001/
```

---

### 2. POST `/chat`

**Description**: Main chat endpoint for sending messages and receiving AI responses.

**Rate Limit**: 20 requests per minute per IP

**Request**:
```http
POST /chat HTTP/1.1
Host: localhost:5001
Content-Type: application/json

{
  "message": "What are the admission requirements?",
  "session_id": "session-abc123"
}
```

**Request Body Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `message` | string | Yes | User's query (max 500 characters) |
| `session_id` | string | Yes | Unique session identifier for conversation context |

**Success Response**:

```json
{
  "response": "The admission requirements include:\n\n1. **Academic Qualifications**: 12th grade with 60% marks\n2. **Entrance Exam**: Valid JEE Main score\n3. **Documents**:\n   - 10th & 12th marksheets\n   - Transfer certificate\n   - Character certificate",
  "analytics": {
    "latency": "1245ms",
    "tokens_saved": "150 (30% Compressed)"
  }
}
```

**Response Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `response` | string | AI-generated response (Markdown formatted) |
| `analytics` | object | Performance metrics |
| `analytics.latency` | string | Response generation time |
| `analytics.tokens_saved` | string | Token compression stats |

**Error Responses**:

#### 400 Bad Request
```json
{
  "error": "Empty message"
}
```

#### 429 Too Many Requests
```json
{
  "error": "20 per 1 minute"
}
```

#### 500 Internal Server Error
```json
{
  "error": "I am having trouble connecting to Google AI. Please try again."
}
```

**Example Usage**:

```javascript
// JavaScript Fetch API
const response = await fetch('http://localhost:5001/chat', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    message: 'What are the courses offered?',
    session_id: `session-${Date.now()}`
  })
});

const data = await response.json();
console.log(data.response);
```

```python
# Python Requests
import requests

response = requests.post('http://localhost:5001/chat', json={
    'message': 'What are the courses offered?',
    'session_id': 'session-12345'
})

data = response.json()
print(data['response'])
```

```bash
# cURL
curl -X POST http://localhost:5001/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What are the courses offered?",
    "session_id": "session-12345"
  }'
```

---

### 3. GET `/api/knowledge`

**Description**: Returns the complete knowledge base in JSON format (for dashboard/analytics).

**Request**:
```http
GET /api/knowledge HTTP/1.1
Host: localhost:5001
```

**Success Response**:

```json
{
  "intents": [
    {
      "tag": "greeting",
      "patterns": ["Hi", "Hello", "Hey"],
      "responses": ["Hello! How can I help you today?"],
      "context_set": ""
    },
    {
      "tag": "admission_requirements",
      "patterns": ["admission requirements", "what do I need to apply"],
      "responses": ["You need 12th grade certificate, entrance exam scores..."],
      "context_set": "admission"
    }
  ]
}
```

**Error Response**:

#### 404 Not Found
```json
{
  "error": "Knowledge base not found"
}
```

**Example**:
```bash
curl http://localhost:5001/api/knowledge
```

---

## Data Models

### Chat Request Model
```typescript
interface ChatRequest {
  message: string;        // User's message (required, max 500 chars)
  session_id: string;     // Unique session identifier (required)
}
```

### Chat Response Model
```typescript
interface ChatResponse {
  response: string;       // AI-generated response (Markdown)
  analytics?: {
    latency: string;      // e.g., "1245ms"
    tokens_saved: string; // e.g., "150 (30% Compressed)"
  };
}
```

### Error Response Model
```typescript
interface ErrorResponse {
  error: string;          // Human-readable error message
}
```

### Knowledge Base Model
```typescript
interface KnowledgeBase {
  intents: Intent[];
}

interface Intent {
  tag: string;            // Intent identifier
  patterns: string[];     // Example user queries
  responses: string[];    // Possible bot responses
  context_set?: string;   // Context category
}
```

---

## Session Management

### How Sessions Work

1. **Client generates** a unique `session_id` (e.g., `session-${timestamp}`)
2. **Backend maintains** conversation history for each session
3. **Context window**: Last 6 messages retained
4. **Session expiry**: In-memory sessions cleared on server restart

### Session Best Practices

```javascript
// Generate session ID on page load
const sessionId = `session-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;

// Reuse the same session ID for all messages in a conversation
function sendMessage(message) {
  fetch('/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      message: message,
      session_id: sessionId  // Same ID throughout the conversation
    })
  });
}
```

---

## Rate Limiting

### Configuration
- **Default**: 20 requests per minute per IP address
- **Storage**: In-memory (resets on server restart)
- **Header**: `X-RateLimit-Limit`, `X-RateLimit-Remaining`

### Example Response Headers
```
X-RateLimit-Limit: 20
X-RateLimit-Remaining: 15
X-RateLimit-Reset: 1676890800
```

### Handling Rate Limits

```javascript
async function sendMessage(message) {
  const response = await fetch('/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, session_id })
  });

  if (response.status === 429) {
    alert('Too many requests. Please wait a moment.');
    return;
  }

  const data = await response.json();
  // Process response...
}
```

---

## CORS Configuration

### Allowed Origins
The backend uses Flask-CORS with permissive settings for development:

```python
CORS(app)  # Allows all origins
```

### Production Recommendation
```python
CORS(app, origins=["https://yourdomain.com"])
```

---

## Error Handling

### Standard Error Codes

| Code | Meaning | Common Cause |
|------|---------|--------------|
| 400 | Bad Request | Empty message or invalid JSON |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Internal Server Error | AI API failure, server crash |
| 503 | Service Unavailable | Server overloaded |

### Error Response Format
All errors follow this structure:
```json
{
  "error": "Human-readable error message"
}
```

---

## Performance Optimization

### Caching

The backend implements in-memory response caching:

```python
# Automatic caching for identical queries
query_hash = hashlib.md5(message.lower().encode()).hexdigest()
cached = ResponseCache.get(query_hash)
if cached:
    return cached  # Instant response
```

**Cache Configuration**:
- **Size**: 1000 responses
- **Strategy**: LRU (Least Recently Used)
- **Hit Rate**: ~30% (typical usage)

### Analytics Data

Each response includes performance metrics:

```json
{
  "analytics": {
    "latency": "1245ms",           // Total response time
    "tokens_saved": "150 (30%)"    // Context compression stats
  }
}
```

---

## Vector Search API (Internal)

These functions are used internally by the backend:

### `query_vector_store(query, top_k=3)`

Performs semantic search on the knowledge base.

**Parameters**:
- `query` (str): User's search query
- `top_k` (int): Number of results to return

**Returns**:
```python
[
  {
    "tag": "admission_requirements",
    "patterns": [...],
    "responses": [...],
    "distance": 0.25,
    "similarity_score": 0.75
  }
]
```

---

## Webhook Integration (Future)

### Planned Endpoint: POST `/webhook`

Receive notifications from university systems:

```json
{
  "event": "new_application",
  "data": {
    "student_id": "12345",
    "status": "pending"
  }
}
```

---

## Testing the API

### Health Check
```bash
curl http://localhost:5001/
# Should return HTML page (status 200)
```

### Basic Chat Test
```bash
curl -X POST http://localhost:5001/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "hello", "session_id": "test-123"}'
```

### Knowledge Base Test
```bash
curl http://localhost:5001/api/knowledge | jq '.intents | length'
# Should return: 100 (or your intent count)
```

---

## API Versioning

**Current Version**: `v1` (implicit)

Future versions will use URL prefixes:
- `/api/v1/chat`
- `/api/v2/chat`

---

## Support

For API issues or questions:
- GitHub Issues: [Report a bug](https://github.com/Tejas-952007/University-Admission-Chatbot/issues)
- Documentation: [Main README](../README.md)
