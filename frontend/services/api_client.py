
import requests

from frontend.config.settings import API_BASE_URL, API_TIMEOUT


class APIError(Exception):
    """Custom exception for API errors."""
    pass


def api_request(method, endpoint, **kwargs):
    """Send an HTTP request to the FastAPI backend."""

    url = f"{API_BASE_URL.rstrip('/')}/{endpoint.lstrip('/')}"

    try:
        response = requests.request(
            method=method,
            url=url,
            timeout=API_TIMEOUT,
            **kwargs
        )

        response.raise_for_status()

        if not response.content:
            return {}

        try:
            return response.json()
        except ValueError:
            return {"message": response.text}

    except requests.exceptions.ConnectionError:
        raise APIError(
            "Cannot connect to the backend. "
            "Make sure FastAPI is running."
        )

    except requests.exceptions.Timeout:
        raise APIError("The backend request timed out.")

    except requests.exceptions.HTTPError:
        try:
            error_data = response.json()
        except ValueError:
            error_data = response.text

        raise APIError(
            f"API Error ({response.status_code}): {error_data}"
        )

    except requests.exceptions.RequestException as error:
        raise APIError(f"Request failed: {error}")


def api_get(endpoint, params=None):
    return api_request("GET", endpoint, params=params)


def api_post(endpoint, json=None, data=None, files=None):
    return api_request(
        "POST",
        endpoint,
        json=json,
        data=data,
        files=files
    )


def api_put(endpoint, json=None, data=None):
    return api_request(
        "PUT",
        endpoint,
        json=json,
        data=data
    )


def api_delete(endpoint):
    return api_request("DELETE", endpoint)


def check_api_connection():
    try:
        result = api_get("/health")
        return True, result

    except APIError as error:
        return False, str(error)
