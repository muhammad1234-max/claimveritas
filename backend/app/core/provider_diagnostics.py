"""Closed-vocabulary diagnostics: never retain provider messages or arbitrary identifiers."""

import re

CODES = frozenset(
    {
        "json_validate_failed",
        "tool_use_failed",
        "model_not_found",
        "invalid_api_key",
        "invalid_request_error",
        "rate_limit_exceeded",
        "context_length_exceeded",
        "insufficient_quota",
        "permission_denied",
        "invalid_value",
        "unsupported_value",
        "unsupported_parameter",
        "invalid_json_schema",
    }
)
TYPES = frozenset(
    {
        "invalid_request_error",
        "authentication_error",
        "permission_error",
        "rate_limit_error",
        "server_error",
        "not_found_error",
        "invalid_request",
    }
)
ROOTS = frozenset(
    {
        "model",
        "messages",
        "response_format",
        "max_completion_tokens",
        "reasoning_effort",
        "reasoning_format",
        "include_reasoning",
        "stream",
    }
)
PARTS = ROOTS | frozenset(
    {
        "json_schema",
        "schema",
        "properties",
        "claims",
        "items",
        "start",
        "end",
        "text",
        "ambiguous",
        "required",
        "additionalProperties",
        "$defs",
        "AtomicClaim",
        "$ref",
        "strict",
        "name",
        "content",
        "role",
        "type",
    }
)
STATUSES = frozenset(
    {
        "parsed",
        "unrecognized",
        "malformed",
        "oversize",
        "unexpected_content_type",
        "unexpected_encoding",
        "read_failure",
    }
)
CATEGORY_BY_CODE = {
    "unsupported_parameter": "unsupported_parameter",
    "invalid_json_schema": "schema_rejected",
    "json_validate_failed": "output_validation",
    "context_length_exceeded": "output_budget",
    "model_not_found": "model_permission",
    "permission_denied": "model_permission",
    "invalid_api_key": "authentication",
    "rate_limit_exceeded": "rate_limit",
}
DIAGNOSTIC_CATEGORIES = frozenset(CATEGORY_BY_CODE.values())
# Start-anchored local hints, never excerpts or arbitrary captures. Unknown messages
# stay unknown. These hints describe provider assertions, not independently proven causes.
MESSAGE_RULES = (
    (
        "unsupported_parameter",
        r"(?:unsupported (?:parameter|argument)\b|(?:the )?(?:parameter )?"
        r"[`'\"]?(?:reasoning_effort|reasoning_format|include_reasoning|stream)"
        r"[`'\"]? (?:is |is currently )?not supported\b)",
    ),
    (
        "schema_rejected",
        r"(?:(?:invalid|unsupported) (?:json )?schema\b|"
        r"schema validation (?:failed|error)\b|"
        r"(?:the )?(?:json )?schema (?:is invalid|is not supported)\b)",
    ),
    (
        "output_budget",
        r"(?:(?:the )?[`'\"]?(?:max_completion_tokens|max_tokens)[`'\"]? "
        r"(?:must be (?:at least|greater than|>=)|is too (?:small|low)|"
        r"is not enough|limit (?:reached|exceeded))\b|"
        r"(?:maximum context length|output token limit|completion token limit) "
        r"(?:is |was )?(?:exceeded|reached)\b|"
        r"(?:not enough|insufficient) (?:output |completion )?tokens\b)",
    ),
    (
        "model_permission",
        r"(?:(?:the )?model [`'\"]?openai/gpt-oss-(?:120|20)b[`'\"]? "
        r"(?:does not exist|is not (?:available|enabled))\b|"
        r"(?:you|your (?:account|organization)) (?:do|does) not have access to "
        r"(?:the |this )?model\b|"
        r"access (?:to (?:the |this )?model )?(?:is )?denied\b)",
    ),
)


def message_category(value):
    if not isinstance(value, str) or len(value) > 2048:
        return None
    message = value.strip().lower()
    for category, pattern in MESSAGE_RULES:
        if re.match(pattern, message):
            return category
    return None


def parameter(value):
    if not isinstance(value, str) or len(value) > 128:
        return None
    path = re.sub(r"\[(\d{1,3})\]", r".\1", value)
    parts = path.split(".")
    if parts[0] not in ROOTS or any(
        p not in PARTS and not re.fullmatch(r"\d{1,3}", p) for p in parts
    ):
        return None
    return path


def sanitize_diagnostics(value):
    result = {"body_status": "unrecognized"}
    if not isinstance(value, dict):
        return result
    if isinstance(value.get("body_status"), str) and value["body_status"] in STATUSES:
        result["body_status"] = value["body_status"]
    if isinstance(value.get("code"), str) and value["code"] in CODES:
        result["code"] = value["code"]
    if isinstance(value.get("type"), str) and value["type"] in TYPES:
        result["type"] = value["type"]
    path = parameter(value.get("param"))
    if path:
        result["param"] = path
    category = CATEGORY_BY_CODE.get(result.get("code"))
    if category is None and isinstance(value.get("category"), str):
        category = value["category"] if value["category"] in DIAGNOSTIC_CATEGORIES else None
    if category:
        result["category"] = category
    # These summaries are local constants, never copied from a provider message.
    if result.get("code") == "json_validate_failed":
        result["summary"] = "Provider could not generate output matching the requested JSON schema."
    elif result.get("code") == "invalid_json_schema":
        result["summary"] = "Provider rejected the supplied JSON schema."
    return result


def error_fields(payload):
    error = payload.get("error") if isinstance(payload, dict) else None
    if not isinstance(error, dict):
        return {"body_status": "unrecognized"}
    return sanitize_diagnostics(
        {
            "body_status": "parsed",
            "code": error.get("code"),
            "type": error.get("type"),
            "param": error.get("param"),
            "category": message_category(error.get("message")),
        }
    )
