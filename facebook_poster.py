"""Publish posts to a Facebook Page using the Facebook Graph API.

No secrets are stored here. Page ID, access token and API version are
read from environment variables (see .env.example):

    FACEBOOK_PAGE_ID
    FACEBOOK_PAGE_ACCESS_TOKEN
    FACEBOOK_API_VERSION        (optional, defaults to "v27.0")
    FACEBOOK_AUTO_POST          (optional, "true" to enable auto-post)

Usage:
    from facebook_poster import publish_post, get_facebook_config

    post_id = publish_post("Hello Facebook!", page_id, access_token)
"""

import os

import requests


class FacebookPostError(Exception):
    """Raised when publishing to Facebook fails."""


DEFAULT_API_VERSION = "v27.0"


def get_facebook_config():
    """Read Facebook settings from the environment.

    Returns a dict with keys: page_id, access_token, api_version,
    auto_post (bool). Missing values are empty strings / False.
    """
    return {
        "page_id": os.getenv("FACEBOOK_PAGE_ID", "").strip(),
        "access_token": os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN", "").strip(),
        "api_version": os.getenv(
            "FACEBOOK_API_VERSION", DEFAULT_API_VERSION
        ).strip() or DEFAULT_API_VERSION,
        "auto_post": os.getenv("FACEBOOK_AUTO_POST", "false").strip().lower()
        == "true",
    }


def publish_post(message, page_id, access_token, api_version=DEFAULT_API_VERSION):
    """Publish ``message`` to a Facebook Page feed.

    Args:
        message: The post text to publish.
        page_id: The Facebook Page ID.
        access_token: A Page Access Token with permission to publish.
        api_version: Facebook Graph API version, e.g. "v27.0".

    Returns:
        The Facebook post ID (str) on success.

    Raises:
        FacebookPostError: If the request fails or Facebook returns an error.
        ValueError: If message, page_id or access_token is missing.
    """
    if not message or not str(message).strip():
        raise ValueError("Facebook post message is empty.")
    if not page_id:
        raise ValueError("FACEBOOK_PAGE_ID is not set.")
    if not access_token:
        raise ValueError("FACEBOOK_PAGE_ACCESS_TOKEN is not set.")

    url = f"https://graph.facebook.com/{api_version}/{page_id}/feed"

    try:
        response = requests.post(
            url,
            data={"message": message, "access_token": access_token},
            timeout=30,
        )
    except requests.RequestException as error:
        raise FacebookPostError(
            f"Could not reach Facebook Graph API: {error}"
        ) from error

    try:
        payload = response.json()
    except ValueError as error:
        raise FacebookPostError(
            f"Facebook returned an unreadable response "
            f"(HTTP {response.status_code})."
        ) from error

    if response.status_code != 200 or "id" not in payload:
        error = payload.get("error", {}) if isinstance(payload, dict) else {}
        detail = (
            error.get("message")
            or error.get("type")
            or payload.get("message")
            or f"HTTP {response.status_code}"
        )
        raise FacebookPostError(f"Facebook post failed: {detail}")

    return str(payload["id"])
