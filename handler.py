"""
Lambda Handler Functions for ATS Integration Service
Exposes REST API endpoints for jobs, candidates, and applications
"""
import json
import logging
from typing import Dict, Any

# Load environment variables from .env file for local development
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not required in Lambda environment

from ats_client import BreezyClient

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def create_response(status_code: int, body: Any) -> Dict:
    """
    Create standardized API response
    
    Args:
        status_code: HTTP status code
        body: Response body (will be JSON-encoded)
        
    Returns:
        API Gateway response dictionary
    """
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Credentials': True
        },
        'body': json.dumps(body)
    }


def create_error_response(status_code: int, message: str) -> Dict:
    """Create standardized error response"""
    return create_response(status_code, {
        'error': message,
        'success': False
    })


def get_jobs(event: Dict, context: Any) -> Dict:
    """
    GET /jobs endpoint
    Fetches all open jobs from the ATS
    
    Query Parameters:
        - page: Page number (default: 1)
        - per_page: Results per page (default: 100)
        
    Returns:
        List of jobs in standardized format
    """
    try:
        # Parse query parameters
        query_params = event.get('queryStringParameters') or {}
        page = int(query_params.get('page', 1))
        per_page = int(query_params.get('per_page', 100))
        
        # Validate pagination parameters
        if page < 1:
            return create_error_response(400, "Page number must be greater than 0")
        if per_page < 1 or per_page > 500:
            return create_error_response(400, "Per page must be between 1 and 500")
        
        # Initialize ATS client and fetch jobs
        logger.info(f"Fetching jobs - page: {page}, per_page: {per_page}")
        client = BreezyClient()
        jobs = client.get_jobs(page=page, per_page=per_page)
        
        return create_response(200, {
            'success': True,
            'data': jobs,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'count': len(jobs)
            }
        })
        
    except ValueError as e:
        logger.error(f"Validation error: {str(e)}")
        return create_error_response(400, f"Invalid parameters: {str(e)}")
    
    except Exception as e:
        logger.error(f"Error in get_jobs: {str(e)}")
        return create_error_response(500, f"Failed to fetch jobs: {str(e)}")


def create_candidate(event: Dict, context: Any) -> Dict:
    """
    POST /candidates endpoint
    Creates a new candidate and attaches them to a job
    
    Request Body:
        {
            "name": "string",
            "email": "string",
            "phone": "string",
            "resume_url": "string",
            "job_id": "string"
        }
        
    Returns:
        Created candidate data
    """
    try:
        # Parse request body
        if not event.get('body'):
            return create_error_response(400, "Request body is required")
        
        try:
            body = json.loads(event['body'])
        except json.JSONDecodeError:
            return create_error_response(400, "Invalid JSON in request body")
        
        # Validate required fields
        required_fields = ['name', 'email', 'job_id']
        missing_fields = [field for field in required_fields if not body.get(field)]
        
        if missing_fields:
            return create_error_response(
                400, 
                f"Missing required fields: {', '.join(missing_fields)}"
            )
        
        # Validate email format
        email = body.get('email', '')
        if '@' not in email:
            return create_error_response(400, "Invalid email format")
        
        # Validate job_id is numeric
        try:
            job_id = str(body.get('job_id'))
        except (ValueError, TypeError):
            return create_error_response(400, "job_id must be a valid string")
        
        # Create candidate in ATS
        logger.info(f"Creating candidate: {body.get('name')} for job {body.get('job_id')}")
        client = BreezyClient()
        result = client.create_candidate(body)
        
        return create_response(201, {
            'success': True,
            'data': result,
            'message': 'Candidate created successfully'
        })
        
    except ValueError as e:
        logger.error(f"Validation error: {str(e)}")
        return create_error_response(400, f"Invalid parameters: {str(e)}")
    
    except Exception as e:
        logger.error(f"Error in create_candidate: {str(e)}")
        return create_error_response(500, f"Failed to create candidate: {str(e)}")


def get_applications(event: Dict, context: Any) -> Dict:
    """
    GET /applications endpoint
    Fetches applications, optionally filtered by job_id
    
    Query Parameters:
        - job_id: Filter by job ID (optional)
        - page: Page number (default: 1)
        - per_page: Results per page (default: 100)
        
    Returns:
        List of applications in standardized format
    """
    try:
        # Parse query parameters
        query_params = event.get('queryStringParameters') or {}
        job_id = query_params.get('job_id')
        page = int(query_params.get('page', 1))
        per_page = int(query_params.get('per_page', 100))
        
        # Validate pagination parameters
        if page < 1:
            return create_error_response(400, "Page number must be greater than 0")
        if per_page < 1 or per_page > 500:
            return create_error_response(400, "Per page must be between 1 and 500")
        
        # Initialize ATS client and fetch applications
        logger.info(f"Fetching applications - job_id: {job_id}, page: {page}, per_page: {per_page}")
        client = BreezyClient()
        applications = client.get_applications(job_id=job_id, page=page, per_page=per_page)
        
        return create_response(200, {
            'success': True,
            'data': applications,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'count': len(applications)
            },
            'filters': {
                'job_id': job_id
            } if job_id else {}
        })
        
    except ValueError as e:
        logger.error(f"Validation error: {str(e)}")
        return create_error_response(400, f"Invalid parameters: {str(e)}")
    
    except Exception as e:
        logger.error(f"Error in get_applications: {str(e)}")
        return create_error_response(500, f"Failed to fetch applications: {str(e)}")
