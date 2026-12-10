"""Mode admission and asynchronous hosted execution over the existing G7 service."""

from datetime import UTC, datetime
from functools import partial
from threading import Thread
from uuid import UUID, uuid4

from fastapi import HTTPException
from sqlalchemy import text

from app.api.schemas import RunResponse
from app.api.service import ROOT, DemoService
from app.api.workflow_service import WorkflowService
from app.core.budget import BudgetDenied
from app.core.config import Settings
from app.core.groq_diagnostic_trial import _write_exclusive
from app.core.openai_session import ProjectLock, SessionStore
from app.core.openai_workflow_trial import WorkflowAudit
from app.workflow.openai_application import ApplicationAudit, application_dependencies, stored_audit
from app.workflow.schemas import Limits


class HostedService(WorkflowService):
    model_id = "openai:gpt-6.1-sol"
    assessment_mode = "hosted"
    response_model = RunResponse
    reasoning_prefix = "OpenAI assessment. "
    allows_hosted = True

    def __init__(self, engine, *, store=None, fake=None, executor=None):
        # G5's inherited name denotes a serialized JSON byte guard, not actual
        # provider tokens. Responses independently caps completion tokens at 1024.
        options = dict(limits=Limits(timeout_seconds=300, max_output_tokens=8192))
        if executor is not None:
            options["executor"] = executor
        super().__init__(engine, **options)
        self.store, self.fake = store, fake
        if store is not None and store.policy.mode == "offline_fake_application":
            self.model_id = "offline-openai-application-gpt-6.1-sol"
            self.assessment_mode = "mock"
            self.reasoning_prefix = "OFFLINE FAKE OpenAI protocol assessment. "
        self.accepted_model_ids = {self.model_id}

    def validate_provider_audit(self, value):
        if value.get("protocol") == "openai-application-v1":
            parsed = ApplicationAudit.model_validate(value)
            expected = "hosted" if self.assessment_mode == "hosted" else "offline_fake_application"
            if parsed.execution_mode != expected:
                raise ValueError("Application audit mode mismatch")
            return parsed.model_dump(mode="json")
        # Previously accepted hosted records remain readable with their old schema.
        return WorkflowAudit.model_validate(value).model_dump(mode="json")

    def ready(self):
        if self.store is None:
            raise HTTPException(503)
        try:
            self.store.verify()
            if self.store.policy.mode == "hosted":
                settings = Settings()
                if (
                    not settings.live_llm_enabled
                    or settings.app_inference_mode != "openai"
                    or settings.llm_provider != "openai"
                    or settings.llm_model != "gpt-6.1-sol"
                    or not settings.openai_api_key.get_secret_value()
                ):
                    raise BudgetDenied("Hosted configuration disabled")
        except Exception:
            raise HTTPException(403) from None
        super().ready()
        return dict(status="ok", mode="openai", provider_calls="bounded_authorized_session")

    def submit_request(self, body):
        run_id = body.request_id or uuid4()
        with self.engine.connect() as conn:
            old = (
                conn.execute(
                    text("SELECT input_text,model_id FROM runs WHERE id=:id"), {"id": run_id}
                )
                .mappings()
                .one_or_none()
            )
        if old:
            if old["input_text"] != body.text or old["model_id"] != self.model_id:
                raise HTTPException(409)
            return self.get(run_id)
        self.ready()
        try:
            lock = ProjectLock(self.store.root)
        except BudgetDenied:
            raise HTTPException(503) from None
        try:
            self.store.admit(run_id, body.text)
            internal = body.model_copy(
                update={"mock_scenario": "openai-session:" + self.store.session_id}
            )
            if not self._reserve(run_id, internal):
                raise BudgetDenied("Duplicate run reservation")
            worker = Thread(target=self._background, args=(run_id, internal, lock), daemon=True)
            worker.start()
            return DemoService.get(self, run_id)
        except Exception:
            lock.close()
            raise HTTPException(403) from None

    def _background(self, run_id, body, lock):
        try:
            factory = partial(
                application_dependencies,
                self.store.root,
                self.engine.url.render_as_string(hide_password=False),
                self.store.session_id,
                run_id,
                body.text,
                self.fake,
            )
            output = self.executor(body.text, factory, limits=self.limits)
            if self.store.accounting(run_id)["unknown_usage_requests"]:
                self.store.stop("provider_timeout")
            output["provider_audit"] = stored_audit(self.store, run_id)
            output.update(model_id=self.model_id, assessment_mode=self.assessment_mode)
            self._finish(run_id, body.text, output)
        except Exception:
            self.store.stop("internal_processing_error")
            self._fail(run_id, "workflow_or_output_failure")
        finally:
            try:
                _write_exclusive(
                    self.store.run_directory(run_id) / "finished.json",
                    dict(finished_at=datetime.now(UTC).isoformat()),
                )
            finally:
                lock.close()

    def get(self, run_id):
        with self.engine.connect() as conn:
            row = (
                conn.execute(
                    text("SELECT status,started_at,mock_scenario FROM runs WHERE id=:id"),
                    {"id": run_id},
                )
                .mappings()
                .one_or_none()
            )
        if (
            row
            and row["status"] == "running"
            and row["mock_scenario"].startswith("openai-session:")
        ):
            expired = (datetime.now(UTC) - row["started_at"]).total_seconds() > 330
            lock = None
            try:
                lock = ProjectLock(self.store.root if self.store else ROOT)
            except BudgetDenied:
                pass
            if expired or lock is not None:
                self._fail(run_id, "interrupted_nonresumable")
            if lock is not None:
                lock.close()
        return DemoService.get(self, run_id)


class ApplicationService:
    """Only normal API selector. Offline is default; a flag alone is not approval."""

    def __init__(self, engine, *, hosted=None):
        self.engine = engine
        self.offline = WorkflowService(engine)
        self.injected_hosted = hosted

    def hosted(self):
        if self.injected_hosted is not None:
            return self.injected_hosted
        try:
            return HostedService(
                self.engine, store=SessionStore(ROOT, Settings().openai_session_id)
            )
        except Exception:
            raise HTTPException(403) from None

    def mode_info(self):
        mode = "openai" if self.injected_hosted is not None else Settings().app_inference_mode
        info = dict(
            inference_mode=mode,
            model_id="offline-scripted-mock",
            transport="scripted",
            admission_ready=True,
            max_atomic_claims=5,
            max_reformulations=1,
            worker_seconds=90,
        )
        if mode == "openai":
            info.update(
                model_id="gpt-6.1-sol", transport="live", admission_ready=False, worker_seconds=300
            )
            try:
                service = self.hosted()
                info["transport"] = "fake_https" if service.fake is not None else "live"
                service.store.verify()
                settings = Settings()
                info["admission_ready"] = service.fake is not None or (
                    settings.live_llm_enabled and bool(settings.openai_api_key.get_secret_value())
                )
            except Exception:
                pass
        return info

    def submit_request(self, body):
        mode = self.mode_info()["inference_mode"]
        if body.inference_mode != mode:
            raise HTTPException(403)
        return (
            self.hosted().submit_request(body)
            if mode == "openai"
            else self.offline.submit_request(body)
        )

    def get(self, run_id):
        with self.engine.connect() as conn:
            model = conn.execute(
                text("SELECT model_id FROM runs WHERE id=:id"), {"id": run_id}
            ).scalar_one_or_none()
        if self.injected_hosted is not None and model == self.injected_hosted.model_id:
            return self.injected_hosted.get(run_id)
        if model == "openai:gpt-6.1-sol":
            return HostedService(self.engine).get(run_id)
        if model == "offline-openai-application-gpt-6.1-sol":
            reader = HostedService(self.engine)
            reader.model_id, reader.assessment_mode = model, "mock"
            reader.accepted_model_ids = {model}
            return reader.get(run_id)
        return self.offline.get(run_id)

    def accounting(self, run_id):
        with self.engine.connect() as conn:
            marker = conn.execute(
                text("SELECT mock_scenario FROM runs WHERE id=:id"), {"id": run_id}
            ).scalar_one_or_none()
        if not marker or not marker.startswith("openai-session:"):
            raise HTTPException(404)
        root = self.injected_hosted.store.root if self.injected_hosted else ROOT
        session_id = UUID(marker.split(":", 1)[1])
        if not (root / "artifacts/openai-sessions" / str(session_id) / "manifest.json").is_file():
            raise HTTPException(503, detail="ACCOUNTING_UNAVAILABLE")
        store = SessionStore(root, session_id)
        audit = stored_audit(store, run_id)
        execution_finished = (store.run_directory(run_id) / "finished.json").exists()
        released = False
        if execution_finished:
            try:
                lock = ProjectLock(root)
                lock.close()
                released = True
            except BudgetDenied:
                pass
        return dict(
            ledger={**store.accounting(run_id), "calls": audit["calls"]},
            provider_audit=audit,
            execution_finished=execution_finished,
            ready_for_next=released,
        )

    def review(self, result_id, body):
        return self.offline.review(result_id, body)

    def ready(self):
        return (
            self.hosted().ready()
            if self.mode_info()["inference_mode"] == "openai"
            else self.offline.ready()
        )
