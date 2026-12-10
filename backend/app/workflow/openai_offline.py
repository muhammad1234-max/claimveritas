"""OpenAI ModelClient integration without a live factory or provider fallback."""

from app.api.workflow_service import WorkflowService
from app.core.openai_offline import OfflineOpenAIClient, OpenAIAudit
from app.workflow.groq_optimized import OptimizedGroqModel

MODEL_ID = "offline-openai-responses-gpt-6.1-sol"


class OpenAIOfflineModel:
    def __init__(self, directory, *, transport, sections, counter):
        self.client = OfflineOpenAIClient(directory, transport=transport)
        # Reuse lossless context/alias packing and bounds. The internal Groq mock
        # is never invoked; only its deterministic prompt transformation is used.
        self.context = OptimizedGroqModel(lambda *a: None, sections=sections, counter=counter)

    def complete(self, *, prompt, response_schema):
        prompt = self.context.transform_prompt(prompt, response_schema)
        result = self.client.complete(prompt=prompt, response_schema=response_schema)
        self.context.validate_response(result, response_schema)
        return result

    def result_identity(self):
        return {"model_id": MODEL_ID}

    def audit(self):
        return self.client.audit()


class OpenAIOfflineService(WorkflowService):
    """Existing G7 persistence/read/review and mandatory G4 reload checks."""

    model_id = MODEL_ID
    accepted_model_ids = {MODEL_ID}
    reasoning_prefix = "Offline fake OpenAI response. "

    def validate_provider_audit(self, value):
        return OpenAIAudit.model_validate(value).model_dump(mode="json")
