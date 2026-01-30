<img width="1302" height="890" alt="image" src="https://github.com/user-attachments/assets/8a56f621-ae44-47fb-a365-8062030f426b" />
<img width="1303" height="895" alt="Screenshot 2026-01-30 183245" src="https://github.com/user-attachments/assets/405ff1e3-b0d2-4786-b8ff-8512b895776e" />
<img width="1301" height="890" alt="Screenshot 2026-01-30 183354" src="https://github.com/user-attachments/assets/8f529e6d-b6fd-4ec6-adff-a10165e3ec25" />

# ATS Integration Microservice

A serverless Python microservice that integrates with **BreezyHR ATS** (Applicant Tracking System), providing a unified REST API for managing jobs, candidates, and applications.

## 🏗️ Architecture

- **Framework**: Serverless Framework (AWS Lambda)
- **Runtime**: Python 3.9
- **ATS**: BreezyHR (REST API v3)
- **Local Testing**: serverless-offline

## 📋 Features

- ✅ **GET /jobs** - Fetch all open jobs from ATS
- ✅ **POST /candidates** - Create candidate and attach to job
- ✅ **GET /applications** - List applications (optionally filter by job_id)
- ✅ Error handling with clean JSON responses
- ✅ Pagination support
- ✅ Environment variable configuration
- ✅ CORS enabled

## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- Node.js 14+ (for Serverless Framework)
- BreezyHR account with API access

### 1. Create BreezyHR Free Trial/Sandbox

1. Visit [BreezyHR](https://breezy.hr/)
2. Click **"Start Free Trial"** (14-day free trial available)
3. Fill out the form and create your account
4. Complete the onboarding process
5. You'll get access to your company dashboard

### 2. Get BreezyHR Credentials

BreezyHR API uses your login credentials (email and password) to authenticate and obtain an access token.

1. Note your BreezyHR login email address
2. Note your BreezyHR password
3. These will be used in the `.env` file for API authentication

### 3. Get Your Company ID

Your Company ID is in your BreezyHR URL:

- URL format: `https://app.breezy.hr/company/YOUR_COMPANY_ID`
- Example: If URL is `https://app.breezy.hr/company/abc123xyz`, your Company ID is `abc123xyz`

### 4. Installation

```bash
# Clone or navigate to the project directory
cd task2

# Install Node.js dependencies (Serverless Framework)
npm install

# Install Python dependencies
pip install -r requirements.txt
```

### 5. Configuration

Create a `.env` file from the example:

```bash
cp .env.example .env
```

Edit `.env` and add your BreezyHR credentials:

```env
BREEZY_EMAIL=your_breezy_login_email@example.com
BREEZY_PASSWORD=your_breezy_password
BREEZY_COMPANY_ID=your_company_id_here
BREEZY_BASE_URL=https://api.breezy.hr/v3
```

**Note:** The BreezyHR API uses your login credentials to authenticate and get an access token.

### 6. Run Locally

```bash
# Start serverless-offline
npx serverless offline

# The API will be available at:
# http://localhost:3000
```

## 📡 API Documentation

### Base URL (Local)

```
http://localhost:3000
```

### Endpoints

#### 1. GET /jobs

Fetch all open jobs from BreezyHR.

**Query Parameters:**

- `page` (optional, default: 1) - Page number
- `per_page` (optional, default: 100) - Results per page

**Example Request:**

```bash
curl http://localhost:3000/jobs
```

**Example Response:**

```json
{
  "success": true,
  "data": [
    {
      "id": "6789abc123",
      "title": "Senior Software Engineer",
      "location": "San Francisco, CA, USA",
      "status": "OPEN",
      "external_url": "https://mycompany.breezy.hr/p/6789abc123"
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 100,
    "count": 1
  }
}
```

#### 2. POST /candidates

Create a new candidate and attach them to a job.

**Request Body:**

```json
{
  "name": "John Doe",
  "email": "john.doe@example.com",
  "phone": "+1-555-123-4567",
  "resume_url": "https://example.com/resume.pdf",
  "job_id": "6789abc123"
}
```

**Required Fields:**

- `name` - Full name of the candidate
- `email` - Valid email address
- `job_id` - ID of the position to apply to (BreezyHR position ID)

**Optional Fields:**

- `phone` - Contact phone number
- `resume_url` - URL to candidate's resume (PDF/DOC)

**Example Request:**

```bash
curl -X POST http://localhost:3000/candidates \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john.doe@example.com",
    "phone": "+1-555-123-4567",
    "resume_url": "https://example.com/resume.pdf",
    "job_id": "6789abc123"
  }'
```

**Example Response:**

```json
{
  "success": true,
  "data": {
    "id": "candidate_xyz789",
    "name": "John Doe",
    "email": "john.doe@example.com",
    "application_id": "candidate_xyz789"
  },
  "message": "Candidate created successfully"
}
```

#### 3. GET /applications

Fetch applications, optionally filtered by job.

**Query Parameters:**

- `job_id` (optional) - Filter applications by job ID
- `page` (optional, default: 1) - Page number
- `per_page` (optional, default: 100) - Results per page

**Example Request:**

```bash
# Get all applications
curl http://localhost:3000/applications

# Get applications for a specific job
curl http://localhost:3000/applications?job_id=6789abc123
```

**Example Response:**

```json
{
  "success": true,
  "data": [
    {
      "id": "candidate_xyz789",
      "candidate_name": "John Doe",
      "email": "john.doe@example.com",
      "status": "APPLIED"
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 100,
    "count": 1
  },
  "filters": {
    "job_id": "6789abc123"
  }
}
```

### Status Mappings

**Job Status:**

- `OPEN` - Position is published and accepting applications (BreezyHR: published)
- `CLOSED` - Position is closed or archived (BreezyHR: closed, archived)
- `DRAFT` - Position is not yet published (BreezyHR: draft)

**Application Status:**

- `APPLIED` - Application submitted (BreezyHR: stages containing "applied", "new")
- `SCREENING` - Under review (BreezyHR: stages containing "screen", "phone", "interview")
- `REJECTED` - Application rejected (BreezyHR: stages containing "reject", "declined")
- `HIRED` - Candidate was hired (BreezyHR: stages containing "hired", "offer")

**Note:** BreezyHR uses customizable pipeline stages, so status mapping is based on common stage naming patterns.

### Error Responses

All errors return a standardized format:

```json
{
  "error": "Error message description",
  "success": false
}
```

**Common HTTP Status Codes:**

- `200` - Success
- `201` - Created (for POST requests)
- `400` - Bad Request (validation errors)
- `500` - Internal Server Error (ATS API errors)

## 🧪 Testing with Postman

Import these example requests:

### 1. Get Jobs

```
GET http://localhost:3000/jobs
```

### 2. Create Candidate

```
POST http://localhost:3000/candidates
Content-Type: application/json

{
  "name": "Jane Smith",
  "email": "jane.smith@example.com",
  "phone": "+1-555-987-6543",
  "job_id": "6789abc123"
}
```

### 3. Get Applications

```
GET http://localhost:3000/applications?job_id=6789abc123
```

## 🚢 Deployment to AWS

### Prerequisites

- AWS Account
- AWS CLI configured with credentials

### Deploy

```bash
# Deploy to dev stage
npx serverless deploy

# Deploy to production
npx serverless deploy --stage prod
```

After deployment, you'll get API endpoints:

```
endpoints:
  GET - https://xxxxxx.execute-api.us-east-1.amazonaws.com/jobs
  POST - https://xxxxxx.execute-api.us-east-1.amazonaws.com/candidates
  GET - https://xxxxxx.execute-api.us-east-1.amazonaws.com/applications
```

### Set Environment Variables in AWS

```bash
npx serverless deploy --param="BREEZY_EMAIL=your_email" --param="BREEZY_PASSWORD=your_password" --param="BREEZY_COMPANY_ID=your_company_id"
```

Or configure in `serverless.yml` under `provider.environment`.

## 📁 Project Structure

```
task2/
├── handler.py              # Lambda function handlers
├── ats_client.py          # BreezyHR API client
├── serverless.yml         # Serverless Framework configuration
├── requirements.txt       # Python dependencies
├── package.json          # Node.js dependencies
├── .env.example          # Environment variables template
├── .gitignore           # Git ignore rules
└── README.md            # This file
```

## 🔧 Troubleshooting

### Authentication Error

**Problem**: `401 Unauthorized` or `403 Forbidden`

**Solution**:

- Verify your BreezyHR email and password are correct
- Check that `BREEZY_EMAIL`, `BREEZY_PASSWORD`, and `BREEZY_COMPANY_ID` are set in `.env` file
- Ensure your BreezyHR account is active and has API access

### No Jobs Returned

**Problem**: `/jobs` endpoint returns empty array

**Solution**:

- Ensure you have positions created in BreezyHR
- Positions must have status "published" to appear
- Check that positions are not in draft or archived status
- Verify your Company ID is correct

### Candidate Creation Fails

**Problem**: `400 Bad Request` or `500 Error` when creating candidate

**Solution**:

- Verify `job_id` is a valid BreezyHR position ID (not a number, but a string like "6789abc123")
- Ensure email format is valid
- Check that the position exists and is published
- Verify the position is accepting applications

### Module Not Found Error

**Problem**: `ModuleNotFoundError: No module named 'requests'`

**Solution**:

```bash
pip install -r requirements.txt
```

### Company ID Not Found

**Problem**: `404 Not Found` or `Company not found` errors

**Solution**:

- Double-check your Company ID from the BreezyHR URL
- Ensure the Company ID matches exactly (case-sensitive)
- Verify your BreezyHR account has access to the company

## 🔒 Security Best Practices

- ✅ Never commit `.env` file to version control
- ✅ Use environment variables for all secrets
- ✅ Rotate API keys regularly
- ✅ Use least-privilege permissions for API keys
- ✅ Enable HTTPS in production (AWS API Gateway does this automatically)

## 📚 Additional Resources

- [BreezyHR API Documentation](https://developer.breezy.hr/docs/getting-started)
- [BreezyHR API Reference](https://developer.breezy.hr/reference)
- [Serverless Framework Documentation](https://www.serverless.com/framework/docs)
- [AWS Lambda Documentation](https://docs.aws.amazon.com/lambda/)

## 📝 License

MIT

## 👤 Author

Created for ATS Integration Task 2

---

**Need Help?** Check the [BreezyHR API docs](https://developer.breezy.hr/) or create an issue!
