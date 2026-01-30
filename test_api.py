"""
Simple test script to verify BreezyHR API integration
Run this after starting serverless-offline
"""
import requests
import json
import os

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("Warning: python-dotenv not installed. Run: pip install python-dotenv")

BASE_URL = "http://localhost:3000"

def test_get_jobs():
    """Test GET /jobs endpoint"""
    print("\n=== Testing GET /jobs ===")
    response = requests.get(f"{BASE_URL}/jobs")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.json()

def test_create_candidate(job_id):
    """Test POST /candidates endpoint"""
    print("\n=== Testing POST /candidates ===")
    candidate_data = {
        "name": "Test Candidate",
        "email": "test@example.com",
        "phone": "+1-555-123-4567",
        "job_id": job_id
    }
    response = requests.post(
        f"{BASE_URL}/candidates",
        headers={"Content-Type": "application/json"},
        json=candidate_data
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.json()

def test_get_applications(job_id=None):
    """Test GET /applications endpoint"""
    print("\n=== Testing GET /applications ===")
    url = f"{BASE_URL}/applications"
    if job_id:
        url += f"?job_id={job_id}"
    response = requests.get(url)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.json()

if __name__ == "__main__":
    print("BreezyHR API Integration Test")
    print("=" * 50)
    print("Make sure serverless-offline is running!")
    print("Run: npx serverless offline")
    print("=" * 50)
    
    try:
        # Test 1: Get jobs
        jobs_response = test_get_jobs()
        
        # Test 2: Get applications (all)
        test_get_applications()
        
        # Test 3: Create candidate (if jobs exist)
        if jobs_response.get('data') and len(jobs_response['data']) > 0:
            job_id = jobs_response['data'][0]['id']
            print(f"\nUsing job_id: {job_id}")
            
            # Create candidate
            test_create_candidate(job_id)
            
            # Get applications for specific job
            test_get_applications(job_id)
        else:
            print("\n⚠️  No jobs found. Create a position in BreezyHR first!")
        
        print("\n✅ All tests completed!")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to API")
        print("Make sure serverless-offline is running: npx serverless offline")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
