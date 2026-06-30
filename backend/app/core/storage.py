"""Artifact storage. Azure Blob in production; local filesystem fallback for dev.

Used by the report-generation Celery task to persist downloadable reports.
"""

from __future__ import annotations

import contextlib
from pathlib import Path

from app.config import settings

_LOCAL_DIR = Path("generated_reports")


def save_report(name: str, content: str | bytes) -> str:
    """Persist a report artifact and return a locator (blob URL or local path)."""
    if settings.azure_blob_connection_string:
        return _save_blob(name, content)
    return _save_local(name, content)


def _save_local(name: str, content: str | bytes) -> str:
    _LOCAL_DIR.mkdir(parents=True, exist_ok=True)
    path = _LOCAL_DIR / name
    mode = "wb" if isinstance(content, bytes) else "w"
    encoding = None if isinstance(content, bytes) else "utf-8"
    with open(path, mode, encoding=encoding) as fh:
        fh.write(content)
    return str(path.resolve())


def _save_blob(name: str, content: str | bytes) -> str:
    from azure.storage.blob import BlobServiceClient

    client = BlobServiceClient.from_connection_string(
        settings.azure_blob_connection_string
    )
    container = "reports"
    with contextlib.suppress(Exception):  # container may already exist
        client.create_container(container)
    blob = client.get_blob_client(container=container, blob=name)
    data = content.encode("utf-8") if isinstance(content, str) else content
    blob.upload_blob(data, overwrite=True)
    return blob.url
