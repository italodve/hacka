import re
import json
import logging
from typing import Dict, Any, Optional
from urllib.parse import urlparse
import requests
from requests.exceptions import RequestException, Timeout, ConnectionError

logger = logging.getLogger(__name__)


class CurlRequestHandler:
    """Handler for parsing and executing HTTP requests from user input"""

    # HTTP methods
    HTTP_METHODS = ["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"]

    def __init__(self):
        self.timeout = 10  # Default timeout in seconds

    async def execute_request(self, command: str) -> Dict[str, Any]:
        """
        Execute an HTTP request based on the user's command

        Args:
            command: User's input command (e.g., "GET https://api.example.com")

        Returns:
            Dictionary containing response data or error information
        """
        try:
            # Parse the command
            parsed = self._parse_command(command)

            if not parsed:
                return {"error": "Could not parse the command. Try format: METHOD URL"}

            # Execute the request
            response = self._make_request(parsed)

            return response

        except Exception as e:
            logger.error(f"Error executing request: {str(e)}")
            return {"error": f"Request failed: {str(e)}"}

    def _parse_command(self, command: str) -> Optional[Dict[str, Any]]:
        """
        Parse the user's command into method, URL, headers, and body

        Supported formats:
        - GET https://example.com
        - POST https://example.com with body {"key": "value"}
        - POST https://example.com header Authorization: Bearer token
        """
        command = command.strip()

        if not command:
            return None

        # Split the command into parts
        parts = command.split()

        if not parts:
            return None

        # Check if first part is an HTTP method
        method = parts[0].upper()

        if method not in self.HTTP_METHODS:
            # If no method specified, assume GET
            method = "GET"
            url = parts[0]
        else:
            if len(parts) < 2:
                return None
            url = parts[1]

        # Validate URL
        if not self._is_valid_url(url):
            return None

        headers = {}
        body = None
        json_data = None

        # Parse additional parameters (headers and body)
        remaining = " ".join(parts[2:]) if len(parts) > 2 else ""

        if remaining:
            headers, body, json_data = self._parse_parameters(remaining)

        return {
            "method": method,
            "url": url,
            "headers": headers,
            "body": body,
            "json_data": json_data,
        }

    def _parse_parameters(
        self, params_str: str
    ) -> tuple[Dict[str, str], Optional[str], Optional[Dict]]:
        """
        Parse headers and body from the parameters string

        Formats:
        - header KEY: VALUE
        - body {...} or with {...}
        """
        headers = {}
        body = None
        json_data = None

        # Parse headers
        header_pattern = r"header\s+(\S+):\s*(.+?)(?=\s+(?:header|body|with)|$)"
        for match in re.finditer(header_pattern, params_str):
            key = match.group(1)
            value = match.group(2).strip()
            headers[key] = value

        # Parse body/JSON
        # Look for patterns like: body {...} or with {...}
        body_pattern = r"(?:body|with)\s*(\{.*\})"
        body_match = re.search(body_pattern, params_str)

        if body_match:
            body_str = body_match.group(1)
            try:
                # Try to parse as JSON
                json_data = json.loads(body_str)
                body = json.dumps(json_data)
            except json.JSONDecodeError:
                # If not valid JSON, treat as plain text
                body = body_str

        return headers, body, json_data

    def _is_valid_url(self, url: str) -> bool:
        """Validate if the URL is properly formatted"""
        try:
            result = urlparse(url)
            # Check if URL has a scheme and netloc
            return bool(result.scheme and result.netloc)
        except Exception:
            return False

    def _make_request(self, parsed: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make the actual HTTP request and return the response
        """
        try:
            method = parsed["method"]
            url = parsed["url"]
            headers = parsed.get("headers", {})
            body = parsed.get("body")
            json_data = parsed.get("json_data")

            # Prepare request kwargs
            kwargs = {
                "timeout": self.timeout,
                "allow_redirects": True,
                "verify": True,  # Verify SSL certificates
            }

            if headers:
                kwargs["headers"] = headers

            if json_data is not None:
                kwargs["json"] = json_data
            elif body:
                kwargs["data"] = body

            # Make the request based on method
            if method == "GET":
                response = requests.get(url, **kwargs)
            elif method == "POST":
                response = requests.post(url, **kwargs)
            elif method == "PUT":
                response = requests.put(url, **kwargs)
            elif method == "DELETE":
                response = requests.delete(url, **kwargs)
            elif method == "PATCH":
                response = requests.patch(url, **kwargs)
            elif method == "HEAD":
                response = requests.head(url, **kwargs)
            elif method == "OPTIONS":
                response = requests.options(url, **kwargs)
            else:
                return {"error": f"Unsupported HTTP method: {method}"}

            # Extract response data
            response_headers = dict(response.headers)

            # Try to parse response body as JSON, otherwise return as text
            try:
                body_content = response.json()
                body_str = json.dumps(body_content, indent=2)
            except (json.JSONDecodeError, ValueError):
                body_str = response.text

            return {
                "status_code": response.status_code,
                "headers": response_headers,
                "body": body_str,
            }

        except Timeout:
            return {"error": "Request timeout. The server took too long to respond."}
        except ConnectionError:
            return {
                "error": "Connection error. Could not connect to the server."
            }
        except RequestException as e:
            return {"error": f"Request error: {str(e)}"}
        except Exception as e:
            logger.error(f"Unexpected error in _make_request: {str(e)}")
            return {"error": f"Unexpected error: {str(e)}"}
