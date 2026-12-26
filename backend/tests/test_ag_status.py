import importlib
import os
import sys
from types import SimpleNamespace

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.api.ag import status_job


def test_status_job_exposes_celery_failure_message(monkeypatch):
    celery_module = importlib.import_module("app.workers.celery_app")
    fake_result = SimpleNamespace(state="FAILURE", info=RuntimeError("generation failed"))
    fake_celery = SimpleNamespace(AsyncResult=lambda job_id: fake_result)
    monkeypatch.setattr(celery_module, "celery_app", fake_celery)

    result = status_job("job-id", None)

    assert result.status == "FAILURE"
    assert result.message == "generation failed"
