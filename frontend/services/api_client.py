
import requests

from frontend.config.settings import API_BASE_URL, API_TIMEOUT


class APIError(Exception):
    def __init__(self, message, status_code=None, detail=None):
        super().__init__(message)
        self.status_code = status_code
        self.detail = detail


def api_request(method, endpoint, **kwargs):
    url = f"{API_BASE_URL.rstrip('/')}/{endpoint.lstrip('/')}"

    try:
        response = requests.request(
            method, url, timeout=API_TIMEOUT, **kwargs
        )
        response.raise_for_status()

        if not response.content:
            return {}

        try:
            return response.json()
        except ValueError:
            return {"message": response.text}

    except requests.exceptions.ConnectionError:
        raise APIError( "We're having trouble connecting. "
                        "Please try again in a few moments.")

    except requests.exceptions.Timeout:
        raise APIError("The backend request timed out.")

    except requests.exceptions.HTTPError:
        try:
            data = response.json()
        except ValueError:
            data = {"message": response.text}

        detail = data.get("detail", data)
        message = (
            detail.get("message", "API request failed.")
            if isinstance(detail, dict)
            else str(detail)
        )

        raise APIError(
            message,
            status_code=response.status_code,
            detail=detail
        )

    except requests.exceptions.RequestException as error:
        raise APIError(f"Request failed: {error}")


def api_get(endpoint, params=None):
    return api_request("GET", endpoint, params=params)


def api_post(endpoint, json=None, data=None, files=None):
    return api_request("POST", endpoint, json=json, data=data, files=files)


def api_put(endpoint, json=None, data=None):
    return api_request("PUT", endpoint, json=json, data=data)


def api_delete(endpoint):
    return api_request("DELETE", endpoint)


def check_api_connection():
    try:
        return True, api_get("/health")
    except APIError as error:
        return False, str(error)
