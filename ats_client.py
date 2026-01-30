"""
ATS Client for BreezyHR API Integration
Handles all communication with BreezyHR API
"""
import os
import requests
from typing import Dict, List, Optional, Union
import logging

# Load environment variables from .env file for local development
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not required in Lambda environment

logger = logging.getLogger()
logger.setLevel(logging.INFO)


class BreezyClient:
    """Client for interacting with BreezyHR ATS API"""
    
    def __init__(self):
        self.email = os.environ.get('BREEZY_EMAIL')
        self.password = os.environ.get('BREEZY_PASSWORD')
        self.company_id = os.environ.get('BREEZY_COMPANY_ID')
        self.base_url = os.environ.get('BREEZY_BASE_URL', 'https://api.breezy.hr/v3')
        
        if not self.email or not self.password:
            raise ValueError("BREEZY_EMAIL and BREEZY_PASSWORD environment variables are required")
        if not self.company_id:
            raise ValueError("BREEZY_COMPANY_ID environment variable is required")
        
        # Get access token via sign-in
        self.access_token = self._sign_in()
        
        self.headers = {
            'Authorization': self.access_token,
            'Content-Type': 'application/json'
        }
    
    def _sign_in(self) -> str:
        """
        Sign in to BreezyHR and get access token
        
        Returns:
            Access token string
        """
        url = f"{self.base_url}/signin"
        payload = {
            'email': self.email,
            'password': self.password
        }
        
        try:
            response = requests.post(
                url,
                json=payload,
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            
            if response.status_code >= 400:
                error_msg = f"BreezyHR Sign-in Error: {response.status_code}"
                try:
                    error_data = response.json()
                    error_msg = f"{error_msg} - {error_data.get('error', str(error_data))}"
                except:
                    error_msg = f"{error_msg} - {response.text}"
                raise Exception(error_msg)
            
            data = response.json()
            access_token = data.get('access_token')
            
            if not access_token:
                raise Exception("No access token received from BreezyHR")
            
            logger.info("Successfully signed in to BreezyHR")
            return access_token
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Sign-in failed: {str(e)}")
            raise Exception(f"Failed to sign in to BreezyHR: {str(e)}")
    
    def _make_request(self, method: str, endpoint: str, params: Optional[Dict] = None, 
                     data: Optional[Dict] = None) -> Dict:
        """
        Make HTTP request to BreezyHR API
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            params: Query parameters
            data: Request body data
            
        Returns:
            Response data as dictionary
            
        Raises:
            Exception: If request fails
        """
        url = f"{self.base_url}/{endpoint}"
        
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=self.headers,
                params=params,
                json=data,
                timeout=30
            )
            
            # Log request details
            logger.info(f"{method} {url} - Status: {response.status_code}")
            
            # Handle errors
            if response.status_code >= 400:
                error_msg = f"BreezyHR API Error: {response.status_code}"
                try:
                    error_data = response.json()
                    error_msg = f"{error_msg} - {error_data.get('error', str(error_data))}"
                except:
                    error_msg = f"{error_msg} - {response.text}"
                
                raise Exception(error_msg)
            
            # Return JSON response
            if response.status_code == 204:  # No content
                return {}
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {str(e)}")
            raise Exception(f"Failed to connect to BreezyHR API: {str(e)}")
    
    def get_jobs(self, page: int = 1, per_page: int = 100) -> List[Dict]:
        """
        Fetch all open jobs from BreezyHR
        
        Args:
            page: Page number for pagination
            per_page: Number of results per page (BreezyHR uses 'limit')
            
        Returns:
            List of job dictionaries in standardized format
        """
        # BreezyHR uses state filter and doesn't use per_page, uses limit instead
        params = {
            'state': 'published'  # Only get published (open) positions
        }
        
        try:
            # Get positions for the company
            endpoint = f"company/{self.company_id}/positions"
            response = self._make_request('GET', endpoint, params=params)
            
            # Transform to standard format
            jobs = []
            positions = response if isinstance(response, list) else []
            
            for position in positions:
                jobs.append({
                    'id': position.get('_id', ''),
                    'title': position.get('name', ''),
                    'location': self._extract_location(position),
                    'status': self._map_job_status(position.get('state')),
                    'external_url': position.get('friendly_url', '') or ''
                })
            
            # Handle pagination (simple slice for now)
            start_idx = (page - 1) * per_page
            end_idx = start_idx + per_page
            return jobs[start_idx:end_idx]
            
        except Exception as e:
            logger.error(f"Error fetching jobs: {str(e)}")
            raise
    
    def _extract_location(self, position: Dict) -> str:
        """Extract location from position data"""
        location = position.get('location', {})
        if isinstance(location, dict):
            # BreezyHR stores location as nested object
            city = location.get('city', '')
            state = location.get('state', '')
            country = location.get('country', {})
            country_name = country.get('name', '') if isinstance(country, dict) else ''
            
            parts = [p for p in [city, state, country_name] if p]
            if parts:
                return ', '.join(parts)
        elif isinstance(location, str):
            return location
        return 'Remote'
    
    def _map_job_status(self, breezy_state: str) -> str:
        """Map BreezyHR position state to standard format"""
        status_map = {
            'published': 'OPEN',
            'closed': 'CLOSED',
            'draft': 'DRAFT',
            'archived': 'CLOSED'
        }
        return status_map.get(breezy_state, 'DRAFT')
    
    def create_candidate(self, candidate_data: Dict) -> Dict:
        """
        Create a new candidate in BreezyHR and add them to a position
        
        Args:
            candidate_data: Dictionary with candidate information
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
        position_id = candidate_data.get('job_id')
        
        # Prepare candidate payload for BreezyHR
        payload = {
            'name': candidate_data.get('name', ''),
            'email_address': candidate_data.get('email', ''),
            'phone_number': candidate_data.get('phone', ''),
            'origin': 'API',
            'source': 'API Integration'
        }
        
        # Add resume URL if provided (BreezyHR accepts resume_url in candidate payload)
        if candidate_data.get('resume_url'):
            payload['resume_url'] = candidate_data.get('resume_url')
        
        try:
            # Create candidate for the specific position
            endpoint = f"company/{self.company_id}/position/{position_id}/candidates"
            response = self._make_request('POST', endpoint, data=payload)
            
            candidate_id = response.get('_id', '')
            
            return {
                'id': candidate_id,
                'name': response.get('name', candidate_data.get('name')),
                'email': candidate_data.get('email'),
                'application_id': candidate_id  # In BreezyHR, candidate is automatically added to position
            }
            
        except Exception as e:
            logger.error(f"Error creating candidate: {str(e)}")
            raise
    
    def get_applications(self, job_id: Optional[str] = None, page: int = 1, 
                        per_page: int = 100) -> List[Dict]:
        """
        Fetch applications (candidates), optionally filtered by job_id (position_id)
        
        Args:
            job_id: Optional position ID to filter applications
            page: Page number for pagination
            per_page: Number of results per page
            
        Returns:
            List of application dictionaries in standardized format
        """
        try:
            applications = []
            
            if job_id:
                # Get candidates for specific position
                endpoint = f"company/{self.company_id}/position/{job_id}/candidates"
                response = self._make_request('GET', endpoint)
                candidates = response if isinstance(response, list) else []
                
                for candidate in candidates:
                    applications.append({
                        'id': candidate.get('_id', ''),
                        'candidate_name': candidate.get('name', ''),
                        'email': candidate.get('email_address', ''),
                        'status': self._map_application_status(candidate.get('stage', {}).get('name', ''))
                    })
            else:
                # Get all positions and their candidates
                positions_endpoint = f"company/{self.company_id}/positions"
                positions_response = self._make_request('GET', positions_endpoint, params={'state': 'published'})
                positions = positions_response if isinstance(positions_response, list) else []
                
                for position in positions:
                    position_id = position.get('_id')
                    try:
                        candidates_endpoint = f"company/{self.company_id}/position/{position_id}/candidates"
                        candidates_response = self._make_request('GET', candidates_endpoint)
                        candidates = candidates_response if isinstance(candidates_response, list) else []
                        
                        for candidate in candidates:
                            applications.append({
                                'id': candidate.get('_id', ''),
                                'candidate_name': candidate.get('name', ''),
                                'email': candidate.get('email_address', ''),
                                'status': self._map_application_status(candidate.get('stage', {}).get('name', ''))
                            })
                    except Exception as e:
                        logger.warning(f"Error fetching candidates for position {position_id}: {str(e)}")
                        continue
            
            # Handle pagination (simple slice)
            start_idx = (page - 1) * per_page
            end_idx = start_idx + per_page
            return applications[start_idx:end_idx]
            
        except Exception as e:
            logger.error(f"Error fetching applications: {str(e)}")
            raise
    
    def _map_application_status(self, stage_name: str) -> str:
        """Map BreezyHR stage name to standard format"""
        # BreezyHR uses customizable stages, map common ones
        stage_lower = stage_name.lower() if stage_name else ''
        
        if 'applied' in stage_lower or 'new' in stage_lower:
            return 'APPLIED'
        elif 'screen' in stage_lower or 'phone' in stage_lower or 'interview' in stage_lower:
            return 'SCREENING'
        elif 'reject' in stage_lower or 'declined' in stage_lower:
            return 'REJECTED'
        elif 'hired' in stage_lower or 'offer' in stage_lower:
            return 'HIRED'
        else:
            return 'APPLIED'  # Default to APPLIED for unknown stages
