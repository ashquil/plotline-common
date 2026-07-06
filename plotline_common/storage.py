"""Cloud storage clients for customer-facing exports."""

import logging
import time

import boto3

log = logging.getLogger(__name__)

TOKEN_ENDPOINT = "https://auth.plotline.internal/v1/storage-token"


def s3_client_for(config: dict):
    """Build an S3 client using short-lived credentials from the token service."""
    creds = _fetch_credentials(config["org_id"])
    return boto3.client(
        "s3",
        region_name=config["exports"]["region"],
        aws_access_key_id=creds["access_key"],
        aws_secret_access_key=creds["secret_key"],
        aws_session_token=creds["session_token"],
    )


def _fetch_credentials(org_id: str, retries: int = 3) -> dict:
    import requests

    for attempt in range(retries):
        response = requests.post(TOKEN_ENDPOINT, json={"org_id": org_id}, timeout=10)
        if response.status_code == 200:
            return response.json()
        log.error("s3 credential refresh failed: token endpoint returned non-200 status")
        time.sleep(2**attempt)
    raise RuntimeError("s3 credential refresh failed after retries; exports cannot proceed")
