"""Paced CLI-only model, using the optimized contracts and durable journal."""

import json
import time
from queue import Empty, Queue
from threading import Event, Lock, Thread

from app.core.budget import BudgetDenied
from app.core.config import Settings
from app.core.groq import GroqClient, ProviderError
from app.core.groq_fake_https import FakeHTTPSReply, OfflineGroqHTTPS
from app.core.groq_http import GroqHTTPTransport
from app.core.groq_trial_admission import require_approval
from app.workflow.groq_optimized import OptimizedGroqModel
from app.workflow.groq_preparation import CONTRACTS
from app.workflow.mock import OfflineWorkflowModel

HOSTED_MODEL_ID = "groq:openai/gpt-oss-120b"


def bounded_http(sender, body, options, *, seconds=15):
    """Bound DNS/connect/read together. No further call is allowed after expiry.

    The daemon is owned by the disposable workflow process. The underlying sender
    also checks its deadline before POST, so DNS returning late cannot issue a POST.
    Worker exit/parent cleanup terminates any still-blocked daemon after failure.
    """
    if not 0 < seconds <= 15:
        raise BudgetDenied("Invalid per-request deadline")
    results = Queue(maxsize=1)
    cancelled = Event()
    deadline = time.monotonic() + seconds
    setter = getattr(sender, "bind_deadline", None)
    if setter is not None:
        setter(deadline)

    def dispatch():
        if cancelled.is_set() or time.monotonic() >= deadline:
            return
        try:
            results.put(("reply", sender(body, **options)))
        except TimeoutError:
            results.put(("timeout", None))
        except ProviderError as error:
            results.put(("provider", error.category))
        except Exception:
            results.put(("provider", "transport_failure"))

    Thread(target=dispatch, daemon=True).start()
    try:
        kind, value = results.get(timeout=seconds)
    except Empty:
        cancelled.set()
        raise TimeoutError("Scoped HTTP wall deadline exceeded") from None
    if kind == "timeout":
        raise TimeoutError("Scoped HTTP wall deadline exceeded")
    if kind == "provider":
        raise ProviderError(value)
    return value


class VirtualClock:
    def __init__(self):
        self.epoch, self.elapsed = time.time(), 0.0

    def wall(self):
        return self.epoch + self.elapsed

    def monotonic(self):
        return self.elapsed

    def sleep(self, seconds):
        self.elapsed += seconds


class RequestPacer:
    def __init__(self, journal, *, sleep=time.sleep):
        self.journal, self.sleep = journal, sleep
        self.last_dispatch = None
        self.last_response = None
        self.waited = 0.0

    def before_request(self):
        journal = self.journal
        journal._check_authorization()
        prior = journal._prior()  # Pending/invalid receipts forbid waiting or dispatch.
        if (journal.directory / "stopped.json").exists():
            raise BudgetDenied("Trial already stopped")
        now = journal.monotonic()
        anchor = self.last_response if self.last_response is not None else self.last_dispatch
        wait = max(0, 65 - (now - anchor)) if anchor is not None else 0
        if prior:
            wait = max(wait, 65 - (journal.clock() - prior[-1]["reserved_at"]))
        if now - journal.started + wait + 15 > 240:
            journal.stop("deadline")
            raise TimeoutError("Insufficient worker time for next request")
        if wait:
            self.sleep(wait)
            self.waited += wait
            if journal.monotonic() - now < wait:
                journal.stop("deadline")
                raise TimeoutError("Pacing wait interrupted")


class OfflineScenario:
    """Scripted replies, with alias text reconstructed solely from offered exact windows."""

    def __init__(self, scenario):
        self.scenario = scenario
        self.model = OfflineWorkflowModel(
            scenario if scenario in {"supported", "review", "insufficient"} else "supported"
        )

    def __call__(self, wire):
        body = json.loads(wire)
        name = body["response_format"]["json_schema"]["name"]
        if name == "Selection" and self.scenario == "rate_limit":
            return FakeHTTPSReply(
                429, b'{"error":{"code":"rate_limit_exceeded","message":"fixture private echo"}}'
            )
        if name == "Decomposition" and self.scenario == "timeout":
            time.sleep(30)  # Offline fault injection only; parent deadline tests terminate it.
            raise TimeoutError()
        prompt = body["messages"][0]["content"]
        instruction, _, encoded = prompt.rpartition("\n")
        payload = json.loads(encoded)
        if name == "Selection" and payload.get("aliases"):
            offered = {w["section_id"]: w for w in payload["windows"]}
            aliases = []
            for alias in payload["aliases"]:
                parent = offered[alias["container"]]
                a, b = (
                    alias["start"] + alias["delta"] - parent["start"],
                    alias["end"] + alias["delta"] - parent["start"],
                )
                aliases.append(dict(alias, text=parent["text"][a:b], origin=parent["origin"]))
            payload["windows"] = payload["windows"][:1] + aliases + payload["windows"][1:]
            prompt = instruction + "\n" + json.dumps(payload)
        response = self.model.complete(
            prompt=prompt, response_schema=next(s for s in CONTRACTS if s.__name__ == name)
        ).model_dump(mode="json")
        if name == "Selection" and self.scenario == "invalid_output":
            response = {"spans": "invalid"}
        data = {
            "object": "chat.completion",
            "model": body["model"],
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": json.dumps(response)},
                    "finish_reason": "stop",
                }
            ],
            "usage": {"prompt_tokens": 100, "completion_tokens": 40, "total_tokens": 140},
        }
        if name == "Selection" and self.scenario == "missing_usage":
            data.pop("usage")
        return FakeHTTPSReply(200, json.dumps(data).encode())


class ScopedGroqModel(OptimizedGroqModel):
    def __init__(self, *, root, directory, manifest, sections, counter, journal, sleep=time.sleep):
        self.root, self.directory, self.manifest = root, directory, manifest
        self.scope_lock = Lock()
        self.pacer = RequestPacer(journal, sleep=sleep)
        self.hosted = manifest["mode"] == "hosted_https"
        super().__init__(
            OfflineScenario(manifest["fixture"]),
            sections=sections,
            counter=counter,
            journal=journal,
        )
        if self.hosted:
            require_approval(root, directory, manifest)
            if journal.scope != "owner-approved-live-once":
                raise BudgetDenied("Hosted worker authorization required")
            base = Settings(_env_file=root / ".env")
            settings = self.settings.model_copy(
                update={"live_llm_enabled": True, "groq_api_key": base.groq_api_key}
            )

            def transport(body, **options):
                require_approval(root, directory, manifest)

                def dispatch(body, **options):
                    self.pacer.last_dispatch = journal.monotonic()
                    try:
                        return bounded_http(
                            GroqHTTPTransport(max_request_bytes=28160), body, options
                        )
                    finally:
                        self.pacer.last_response = journal.monotonic()

                return journal.exchange(dispatch, body, **options)

            self.settings = settings
            self.client = GroqClient(
                settings, transport=transport, offline=False, reasoning_effort="low"
            )
            self.audit_execution_mode = "hosted_https"
        else:
            fake = OfflineGroqHTTPS(OfflineScenario(manifest["fixture"]), max_requests=3)

            def transport(body, **options):
                def dispatch(body, **options):
                    self.pacer.last_dispatch = journal.monotonic()
                    try:
                        return bounded_http(fake, body, options)
                    finally:
                        self.pacer.last_response = journal.monotonic()

                return journal.exchange(dispatch, body, **options)

            self.client.transport = transport

    def complete(self, **kwargs):
        if not self.scope_lock.acquire(blocking=False):
            raise BudgetDenied("Concurrent CLI model requests forbidden")
        try:
            if self.client.blocked:
                self.journal.stop("request_budget")
                raise BudgetDenied("Provider client already stopped")
            if self.hosted:
                require_approval(self.root, self.directory, self.manifest)
            if self.client.records:
                remaining = self.client.records[-1]["rate_limits"].get(
                    "x-ratelimit-remaining-requests"
                )
                if (
                    remaining is not None
                    and remaining.isdecimal()
                    and int(remaining) * 0.9 < 3 - len(self.client.records)
                ):
                    self.journal.stop("request_budget")
                    raise BudgetDenied("Provider-reported daily request headroom too low")
            self.pacer.before_request()
            return super().complete(**kwargs)
        finally:
            self.scope_lock.release()

    def result_identity(self):
        if not self.hosted:
            return {}
        return {
            "model_id": HOSTED_MODEL_ID,
            "assessment_mode": "hosted",
            "notice": (
                "Groq model assessment; quotations are independently source-verified. "
                "Not legal advice or compliance certification."
            ),
        }
