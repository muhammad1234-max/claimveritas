# The optional query planner

A language model may turn a question into search instructions. It is **off by default**, and the search never depends on it. `planner.py` is ready and tested with fixtures.

**No language model was called in this phase.** The brief allows existing project credentials only where they are explicitly authorized. Permission to send the development questions to the free Groq service was asked for and had not been given when this report was written. So there are no planner results. Fixture tests show that the checks work. They say nothing about any model.

## What it may return

The schema has the language, the question in clean spelling, an English version, topics, facts with the user's own words behind them, authorities and laws that the user named, missing facts, questions to ask, and at most four searches. There is no field for an answer.

## Checks before anything is searched

| Check | What happens |
|---|---|
| The reply does not match the schema | No plan. The search runs without one |
| A fact without the user's words behind it | Removed |
| A number, law, section or authority that the question does not contain | Removed |
| A lost "not", "without" or number in the English version | The original question is used instead |
| Advice such as "you should" | Removed |
| A question that asks for a CNIC, phone number or address | Removed |
| Time limit, status error, request limit | No plan, no retry |

Everything removed is listed in the result.

## How searches are joined

All searches of a plan share one word signal and one meaning signal, and only the best match counts. Four paraphrases of one idea therefore give no more weight than one. The original question always keeps its own signals.

## Switching it on

The settings are read only from the process environment. A key in `.env` is never picked up by accident.

```text
CLAIMVERITAS_PLANNER=1
CLAIMVERITAS_PLANNER_BASE_URL=https://api.groq.com/openai/v1
CLAIMVERITAS_PLANNER_MODEL=<a model listed by the provider today>
CLAIMVERITAS_PLANNER_API_KEY=<key>
```

Optional: `_TIMEOUT_SECONDS` (12), `_MAX_OUTPUT_TOKENS` (900), `_MAX_REQUESTS` (50 for one run), `_STRICT_SCHEMA` (1). Model names change, so none is written in the code. According to the [Groq documentation](https://console.groq.com/docs/structured-outputs), strict schemas work only with its GPT-OSS 20B and 120B models. Check the provider's model list before a run.

## Before real users

A question can hold private facts. Sending it to an outside service needs the user's consent, a look at the provider's terms on storage and training, and removal of names, numbers and addresses first. None of this is built.
