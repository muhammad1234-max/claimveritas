# Read-only hosted evaluation

No provider calls made by scorer.

```json
{
  "cases": 20,
  "status_counts": {
    "completed": 1,
    "missing": 18,
    "failed": 1
  },
  "accuracy": {
    "count": 1,
    "total": 20,
    "percent": 5.0
  },
  "accuracy_wilson_95": {
    "low_percent": 0.8881448800795402,
    "high_percent": 23.613119344674203
  },
  "confusion_matrix": {
    "SUPPORTED": {
      "SUPPORTED": 1,
      "CONTRADICTED": 0,
      "INSUFFICIENT_EVIDENCE": 0,
      "NEEDS_REVIEW": 0,
      "FAILED": 10
    },
    "CONTRADICTED": {
      "SUPPORTED": 0,
      "CONTRADICTED": 0,
      "INSUFFICIENT_EVIDENCE": 0,
      "NEEDS_REVIEW": 0,
      "FAILED": 4
    },
    "INSUFFICIENT_EVIDENCE": {
      "SUPPORTED": 0,
      "CONTRADICTED": 0,
      "INSUFFICIENT_EVIDENCE": 0,
      "NEEDS_REVIEW": 0,
      "FAILED": 5
    },
    "NEEDS_REVIEW": {
      "SUPPORTED": 0,
      "CONTRADICTED": 0,
      "INSUFFICIENT_EVIDENCE": 0,
      "NEEDS_REVIEW": 0,
      "FAILED": 0
    }
  },
  "retrieval_at_5": {
    "count": 2,
    "total": 15,
    "percent": 13.333333333333334
  },
  "retrieval_recall_at_5": {
    "micro": {
      "count": 2,
      "total": 22,
      "percent": 9.090909090909092
    },
    "macro_percent": 13.333333333333334
  },
  "retrieval_excluded": 5,
  "insufficient_recall": {
    "count": 0,
    "total": 5,
    "percent": 0.0
  },
  "quote_integrity": {
    "count": 1,
    "total": 1,
    "percent": 100.0
  },
  "quote_measurement_cases": 2,
  "tool_success": {
    "count": 4,
    "total": 4,
    "percent": 100.0
  },
  "tool_measurement_cases": 2,
  "review_rate": {
    "count": 1,
    "total": 20,
    "percent": 5.0
  },
  "needs_review_predictions": {
    "count": 0,
    "total": 20,
    "percent": 0.0
  },
  "abstention_rate": {
    "count": 0,
    "total": 20,
    "percent": 0.0
  },
  "decisive_coverage": {
    "count": 1,
    "total": 20,
    "percent": 5.0
  },
  "selective_accuracy": {
    "count": 1,
    "total": 1,
    "percent": 100.0
  },
  "per_category": {
    "supported": {
      "cases": 6,
      "status_counts": {
        "completed": 1,
        "missing": 5
      },
      "accuracy": {
        "count": 1,
        "total": 6,
        "percent": 16.666666666666668
      },
      "accuracy_wilson_95": {
        "low_percent": 3.0053369748306635,
        "high_percent": 56.35028221864702
      },
      "retrieval_at_5": {
        "count": 1,
        "total": 6,
        "percent": 16.666666666666668
      },
      "retrieval_recall_at_5": {
        "micro": {
          "count": 1,
          "total": 7,
          "percent": 14.285714285714286
        },
        "macro_percent": 16.666666666666668
      },
      "retrieval_excluded": 0,
      "insufficient_recall": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "quote_integrity": {
        "count": 1,
        "total": 1,
        "percent": 100.0
      },
      "quote_measurement_cases": 1,
      "tool_success": {
        "count": 4,
        "total": 4,
        "percent": 100.0
      },
      "tool_measurement_cases": 1,
      "review_rate": {
        "count": 0,
        "total": 6,
        "percent": 0.0
      },
      "needs_review_predictions": {
        "count": 0,
        "total": 6,
        "percent": 0.0
      },
      "abstention_rate": {
        "count": 0,
        "total": 6,
        "percent": 0.0
      },
      "decisive_coverage": {
        "count": 1,
        "total": 6,
        "percent": 16.666666666666668
      },
      "selective_accuracy": {
        "count": 1,
        "total": 1,
        "percent": 100.0
      },
      "multi_hop_evidence_success": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "provider_failures": 0,
      "budget_stops": 0,
      "authorization_or_budget_stops": 0,
      "retrieval_measurement_cases": 1,
      "failure_reason_counts": {},
      "provider_requests_known": 3,
      "provider_request_count_complete": false,
      "latency": {
        "measured": 1,
        "missing": 5,
        "p50": 37.048,
        "p95": 37.048
      },
      "provider_usage_complete": false,
      "usage_unknown_cases": 5,
      "known_token_totals": {
        "input_tokens": 1684,
        "output_tokens": 389,
        "total_tokens": 2073,
        "reasoning_tokens_known": 239
      },
      "reasoning_usage_complete": false,
      "known_usage_cost_component_usd": 0.007258,
      "estimated_cost_usd": null
    },
    "contradicted": {
      "cases": 4,
      "status_counts": {
        "failed": 1,
        "missing": 3
      },
      "accuracy": {
        "count": 0,
        "total": 4,
        "percent": 0.0
      },
      "accuracy_wilson_95": {
        "low_percent": 0,
        "high_percent": 48.98908364545973
      },
      "retrieval_at_5": {
        "count": 1,
        "total": 4,
        "percent": 25.0
      },
      "retrieval_recall_at_5": {
        "micro": {
          "count": 1,
          "total": 4,
          "percent": 25.0
        },
        "macro_percent": 25.0
      },
      "retrieval_excluded": 0,
      "insufficient_recall": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "quote_integrity": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "quote_measurement_cases": 1,
      "tool_success": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "tool_measurement_cases": 1,
      "review_rate": {
        "count": 1,
        "total": 4,
        "percent": 25.0
      },
      "needs_review_predictions": {
        "count": 0,
        "total": 4,
        "percent": 0.0
      },
      "abstention_rate": {
        "count": 0,
        "total": 4,
        "percent": 0.0
      },
      "decisive_coverage": {
        "count": 0,
        "total": 4,
        "percent": 0.0
      },
      "selective_accuracy": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "multi_hop_evidence_success": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "provider_failures": 0,
      "budget_stops": 0,
      "authorization_or_budget_stops": 0,
      "retrieval_measurement_cases": 1,
      "failure_reason_counts": {
        "decomposition_offsets_invalid": 1,
        "incomplete_run": 1
      },
      "provider_requests_known": 1,
      "provider_request_count_complete": false,
      "latency": {
        "measured": 1,
        "missing": 3,
        "p50": 15.191,
        "p95": 15.191
      },
      "provider_usage_complete": false,
      "usage_unknown_cases": 3,
      "known_token_totals": {
        "input_tokens": 169,
        "output_tokens": 39,
        "total_tokens": 208,
        "reasoning_tokens_known": 0
      },
      "reasoning_usage_complete": false,
      "known_usage_cost_component_usd": 0.000728,
      "estimated_cost_usd": null
    },
    "multi_hop": {
      "cases": 5,
      "status_counts": {
        "missing": 5
      },
      "accuracy": {
        "count": 0,
        "total": 5,
        "percent": 0.0
      },
      "accuracy_wilson_95": {
        "low_percent": 0,
        "high_percent": 43.44824647831748
      },
      "retrieval_at_5": {
        "count": 0,
        "total": 5,
        "percent": 0.0
      },
      "retrieval_recall_at_5": {
        "micro": {
          "count": 0,
          "total": 11,
          "percent": 0.0
        },
        "macro_percent": 0.0
      },
      "retrieval_excluded": 0,
      "insufficient_recall": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "quote_integrity": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "quote_measurement_cases": 0,
      "tool_success": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "tool_measurement_cases": 0,
      "review_rate": {
        "count": 0,
        "total": 5,
        "percent": 0.0
      },
      "needs_review_predictions": {
        "count": 0,
        "total": 5,
        "percent": 0.0
      },
      "abstention_rate": {
        "count": 0,
        "total": 5,
        "percent": 0.0
      },
      "decisive_coverage": {
        "count": 0,
        "total": 5,
        "percent": 0.0
      },
      "selective_accuracy": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "multi_hop_evidence_success": {
        "count": 0,
        "total": 5,
        "percent": 0.0
      },
      "provider_failures": 0,
      "budget_stops": 0,
      "authorization_or_budget_stops": 0,
      "retrieval_measurement_cases": 0,
      "failure_reason_counts": {},
      "provider_requests_known": 0,
      "provider_request_count_complete": false,
      "latency": {
        "measured": 0,
        "missing": 5,
        "p50": null,
        "p95": null
      },
      "provider_usage_complete": false,
      "usage_unknown_cases": 5,
      "known_token_totals": {
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "reasoning_tokens_known": 0
      },
      "reasoning_usage_complete": false,
      "known_usage_cost_component_usd": 0.0,
      "estimated_cost_usd": null
    },
    "insufficient": {
      "cases": 5,
      "status_counts": {
        "missing": 5
      },
      "accuracy": {
        "count": 0,
        "total": 5,
        "percent": 0.0
      },
      "accuracy_wilson_95": {
        "low_percent": 0,
        "high_percent": 43.44824647831748
      },
      "retrieval_at_5": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "retrieval_recall_at_5": {
        "micro": {
          "count": 0,
          "total": 0,
          "percent": null
        },
        "macro_percent": null
      },
      "retrieval_excluded": 5,
      "insufficient_recall": {
        "count": 0,
        "total": 5,
        "percent": 0.0
      },
      "quote_integrity": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "quote_measurement_cases": 0,
      "tool_success": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "tool_measurement_cases": 0,
      "review_rate": {
        "count": 0,
        "total": 5,
        "percent": 0.0
      },
      "needs_review_predictions": {
        "count": 0,
        "total": 5,
        "percent": 0.0
      },
      "abstention_rate": {
        "count": 0,
        "total": 5,
        "percent": 0.0
      },
      "decisive_coverage": {
        "count": 0,
        "total": 5,
        "percent": 0.0
      },
      "selective_accuracy": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "multi_hop_evidence_success": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "provider_failures": 0,
      "budget_stops": 0,
      "authorization_or_budget_stops": 0,
      "retrieval_measurement_cases": 0,
      "failure_reason_counts": {},
      "provider_requests_known": 0,
      "provider_request_count_complete": false,
      "latency": {
        "measured": 0,
        "missing": 5,
        "p50": null,
        "p95": null
      },
      "provider_usage_complete": false,
      "usage_unknown_cases": 5,
      "known_token_totals": {
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "reasoning_tokens_known": 0
      },
      "reasoning_usage_complete": false,
      "known_usage_cost_component_usd": 0.0,
      "estimated_cost_usd": null
    }
  },
  "multi_hop_evidence_success": {
    "count": 0,
    "total": 5,
    "percent": 0.0
  },
  "provider_failures": 0,
  "budget_stops": 0,
  "authorization_or_budget_stops": 0,
  "retrieval_measurement_cases": 2,
  "failure_reason_counts": {
    "decomposition_offsets_invalid": 1,
    "incomplete_run": 1
  },
  "provider_requests_known": 4,
  "provider_request_count_complete": false,
  "latency": {
    "measured": 2,
    "missing": 18,
    "p50": 15.191,
    "p95": 37.048
  },
  "provider_usage_complete": false,
  "provider_usage": [
    {
      "input_tokens": 1684,
      "output_tokens": 389,
      "total_tokens": 2073,
      "reasoning_tokens": 239
    },
    null,
    null,
    null,
    null,
    null,
    {
      "input_tokens": 169,
      "output_tokens": 39,
      "total_tokens": 208,
      "reasoning_tokens": 0
    },
    null,
    null,
    null,
    null,
    null,
    null,
    null,
    null,
    null,
    null,
    null,
    null,
    null
  ],
  "usage_unknown_cases": 18,
  "known_token_totals": {
    "input_tokens": 1853,
    "output_tokens": 428,
    "total_tokens": 2281,
    "reasoning_tokens_known": 239
  },
  "reasoning_usage_complete": false,
  "known_usage_cost_component_usd": 0.007986,
  "estimated_cost_usd": null,
  "annotation_protocol": "dual-model-ai-exploratory-v1",
  "reference_provenance": "ai_annotated_exploratory_not_human_validated",
  "independently_human_generated": false,
  "human_validated": false,
  "primary_metric_label": "verdict_agreement_with_ai_annotated_reference",
  "reference_limitations": [
    "AI-annotated exploratory references: neither independent human gold nor human validated.",
    "Agreement with these labels is reference agreement, not independently measured legal accuracy.",
    "The coding assistant adjudicated source/structure; it is not a third independent reviewer.",
    "Reviewer identities, context separation and source supply are reported, not authenticated.",
    "GPT-family overlap, correlated errors, shared training data and development exposure can bias results.",
    "Twenty selected cases, artificial negatives and overlapping provisions limit generalization.",
    "G4 proves original quotation authenticity, not legal entailment or premise necessity.",
    "Original independent-human and later actual-owner-validation requirements remain unmet."
  ],
  "source_sha256": "8f0b656302f9864cc87e040c371f209a9d65ae1a6cecc25ca5eb737e872d721a",
  "document_id": "EU_2024_1689_OJ_2024_07_12_EN",
  "model": "openai:gpt-6.1-sol",
  "input_usd_per_million": 2,
  "output_usd_per_million": 10,
  "pricing_basis": "recorded_standard_uncached_estimate_reconfirm_before_execution",
  "commit": "92c499cb1ebfb617ad35f0657f67af4262169062",
  "evaluator_file_hashes": {
    "backend\\app\\evaluation\\ai_assisted.py": "da411b8e2b52fd5f11bef63a67e63146b4c0c4d507efb7953ccfe2b2f253bf1d",
    "backend\\app\\evaluation\\annotations.py": "9f34b03a11942d310c993dee37f92d33dfc35470c0e9fd17a37910880d819d05",
    "backend\\app\\evaluation\\benchmark.py": "4054f947f9376fc7c997c423fd3b54aff1041ed2d8fc4e5591373dbe2a885cc3",
    "backend\\app\\evaluation\\exploratory.py": "d15e8fd1668f465aaee482c48f9531a820e57c3613d91f8f88519ec91ad71ce2",
    "backend\\app\\evaluation\\metrics.py": "dbcd2e829756e7e59315dd4b09298492eac7a4f73bd9f95a4ac244ce8f383785",
    "backend\\app\\evaluation\\planning.py": "891d628cb0e8c6151b72cd29cea52c960edb8b2e6fa5981d94d02238872feaf1",
    "backend\\app\\evaluation\\records.py": "565e327880a168d6645d23b7a0cb7d12d25e3a9ae7b2bd17929227efff08f18f",
    "backend\\app\\evaluation\\reporting.py": "024e61f0ca90c3867308c9957ec98b15c7c708a2f994de250906fa02f215e65a",
    "backend\\app\\evaluation\\runner.py": "d0e15d16bc4e8e79a4cf8324adfbdfb27a28c8167f247fa24542d08aaebf4da9",
    "backend\\app\\evaluation\\__init__.py": "7232dc1c103f85f0e947890c036ca95c2ff141a489a040ff7604f0866a168d45"
  },
  "prompt_code_sha256": "6c3d390905dd3c14fb8ae40cfb69cb70656b1f0b0639914b0f6ff16cb26e807c",
  "records_sha256": "22197ce5b43fcd8b1522fb8ae1d30ceb9d8fceac24954cdef398cb498469efb7"
}
```
