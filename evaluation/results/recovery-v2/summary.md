# Read-only hosted evaluation

No provider calls made by scorer.

```json
{
  "cases": 20,
  "status_counts": {
    "completed": 9,
    "missing": 10,
    "failed": 1
  },
  "accuracy": {
    "count": 7,
    "total": 20,
    "percent": 35.0
  },
  "accuracy_wilson_95": {
    "low_percent": 18.119182410108206,
    "high_percent": 56.714572331476376
  },
  "confusion_matrix": {
    "SUPPORTED": {
      "SUPPORTED": 5,
      "CONTRADICTED": 0,
      "INSUFFICIENT_EVIDENCE": 0,
      "NEEDS_REVIEW": 1,
      "FAILED": 5
    },
    "CONTRADICTED": {
      "SUPPORTED": 0,
      "CONTRADICTED": 2,
      "INSUFFICIENT_EVIDENCE": 0,
      "NEEDS_REVIEW": 0,
      "FAILED": 2
    },
    "INSUFFICIENT_EVIDENCE": {
      "SUPPORTED": 0,
      "CONTRADICTED": 1,
      "INSUFFICIENT_EVIDENCE": 0,
      "NEEDS_REVIEW": 0,
      "FAILED": 4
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
    "count": 8,
    "total": 15,
    "percent": 53.333333333333336
  },
  "retrieval_recall_at_5": {
    "micro": {
      "count": 9,
      "total": 22,
      "percent": 40.90909090909091
    },
    "macro_percent": 46.666666666666664
  },
  "retrieval_excluded": 5,
  "insufficient_recall": {
    "count": 0,
    "total": 5,
    "percent": 0.0
  },
  "quote_integrity": {
    "count": 17,
    "total": 17,
    "percent": 100.0
  },
  "quote_measurement_cases": 10,
  "tool_success": {
    "count": 54,
    "total": 54,
    "percent": 100.0
  },
  "tool_measurement_cases": 10,
  "review_rate": {
    "count": 2,
    "total": 20,
    "percent": 10.0
  },
  "needs_review_predictions": {
    "count": 1,
    "total": 20,
    "percent": 5.0
  },
  "abstention_rate": {
    "count": 1,
    "total": 20,
    "percent": 5.0
  },
  "decisive_coverage": {
    "count": 8,
    "total": 20,
    "percent": 40.0
  },
  "selective_accuracy": {
    "count": 7,
    "total": 8,
    "percent": 87.5
  },
  "per_category": {
    "supported": {
      "cases": 6,
      "status_counts": {
        "completed": 3,
        "missing": 3
      },
      "accuracy": {
        "count": 3,
        "total": 6,
        "percent": 50.0
      },
      "accuracy_wilson_95": {
        "low_percent": 18.76163064826506,
        "high_percent": 81.23836935173495
      },
      "retrieval_at_5": {
        "count": 3,
        "total": 6,
        "percent": 50.0
      },
      "retrieval_recall_at_5": {
        "micro": {
          "count": 3,
          "total": 7,
          "percent": 42.857142857142854
        },
        "macro_percent": 50.0
      },
      "retrieval_excluded": 0,
      "insufficient_recall": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "quote_integrity": {
        "count": 3,
        "total": 3,
        "percent": 100.0
      },
      "quote_measurement_cases": 3,
      "tool_success": {
        "count": 12,
        "total": 12,
        "percent": 100.0
      },
      "tool_measurement_cases": 3,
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
        "count": 3,
        "total": 6,
        "percent": 50.0
      },
      "selective_accuracy": {
        "count": 3,
        "total": 3,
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
      "retrieval_measurement_cases": 3,
      "failure_reason_counts": {},
      "provider_requests_known": 9,
      "provider_request_count_complete": false,
      "latency": {
        "measured": 3,
        "missing": 3,
        "p50": 18.011,
        "p95": 19.245
      },
      "provider_usage_complete": false,
      "usage_unknown_cases": 3,
      "known_token_totals": {
        "input_tokens": 6036,
        "output_tokens": 964,
        "total_tokens": 7000,
        "reasoning_tokens_known": 473
      },
      "reasoning_usage_complete": false,
      "known_usage_cost_component_usd": 0.021712,
      "estimated_cost_usd": null
    },
    "contradicted": {
      "cases": 4,
      "status_counts": {
        "completed": 2,
        "missing": 2
      },
      "accuracy": {
        "count": 2,
        "total": 4,
        "percent": 50.0
      },
      "accuracy_wilson_95": {
        "low_percent": 15.003898915214947,
        "high_percent": 84.99610108478505
      },
      "retrieval_at_5": {
        "count": 2,
        "total": 4,
        "percent": 50.0
      },
      "retrieval_recall_at_5": {
        "micro": {
          "count": 2,
          "total": 4,
          "percent": 50.0
        },
        "macro_percent": 50.0
      },
      "retrieval_excluded": 0,
      "insufficient_recall": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "quote_integrity": {
        "count": 5,
        "total": 5,
        "percent": 100.0
      },
      "quote_measurement_cases": 2,
      "tool_success": {
        "count": 14,
        "total": 14,
        "percent": 100.0
      },
      "tool_measurement_cases": 2,
      "review_rate": {
        "count": 0,
        "total": 4,
        "percent": 0.0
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
        "count": 2,
        "total": 4,
        "percent": 50.0
      },
      "selective_accuracy": {
        "count": 2,
        "total": 2,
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
      "retrieval_measurement_cases": 2,
      "failure_reason_counts": {},
      "provider_requests_known": 6,
      "provider_request_count_complete": false,
      "latency": {
        "measured": 2,
        "missing": 2,
        "p50": 16.332,
        "p95": 16.5
      },
      "provider_usage_complete": false,
      "usage_unknown_cases": 2,
      "known_token_totals": {
        "input_tokens": 3788,
        "output_tokens": 589,
        "total_tokens": 4377,
        "reasoning_tokens_known": 86
      },
      "reasoning_usage_complete": false,
      "known_usage_cost_component_usd": 0.013466,
      "estimated_cost_usd": null
    },
    "multi_hop": {
      "cases": 5,
      "status_counts": {
        "completed": 3,
        "missing": 2
      },
      "accuracy": {
        "count": 2,
        "total": 5,
        "percent": 40.0
      },
      "accuracy_wilson_95": {
        "low_percent": 11.762077423264783,
        "high_percent": 76.9275718723987
      },
      "retrieval_at_5": {
        "count": 3,
        "total": 5,
        "percent": 60.0
      },
      "retrieval_recall_at_5": {
        "micro": {
          "count": 4,
          "total": 11,
          "percent": 36.36363636363637
        },
        "macro_percent": 40.0
      },
      "retrieval_excluded": 0,
      "insufficient_recall": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "quote_integrity": {
        "count": 7,
        "total": 7,
        "percent": 100.0
      },
      "quote_measurement_cases": 3,
      "tool_success": {
        "count": 20,
        "total": 20,
        "percent": 100.0
      },
      "tool_measurement_cases": 3,
      "review_rate": {
        "count": 1,
        "total": 5,
        "percent": 20.0
      },
      "needs_review_predictions": {
        "count": 1,
        "total": 5,
        "percent": 20.0
      },
      "abstention_rate": {
        "count": 1,
        "total": 5,
        "percent": 20.0
      },
      "decisive_coverage": {
        "count": 2,
        "total": 5,
        "percent": 40.0
      },
      "selective_accuracy": {
        "count": 2,
        "total": 2,
        "percent": 100.0
      },
      "multi_hop_evidence_success": {
        "count": 0,
        "total": 5,
        "percent": 0.0
      },
      "provider_failures": 0,
      "budget_stops": 0,
      "authorization_or_budget_stops": 0,
      "retrieval_measurement_cases": 3,
      "failure_reason_counts": {},
      "provider_requests_known": 9,
      "provider_request_count_complete": false,
      "latency": {
        "measured": 3,
        "missing": 2,
        "p50": 22.725,
        "p95": 29.049
      },
      "provider_usage_complete": false,
      "usage_unknown_cases": 2,
      "known_token_totals": {
        "input_tokens": 11332,
        "output_tokens": 1663,
        "total_tokens": 12995,
        "reasoning_tokens_known": 805
      },
      "reasoning_usage_complete": false,
      "known_usage_cost_component_usd": 0.039294,
      "estimated_cost_usd": null
    },
    "insufficient": {
      "cases": 5,
      "status_counts": {
        "completed": 1,
        "failed": 1,
        "missing": 3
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
        "count": 2,
        "total": 2,
        "percent": 100.0
      },
      "quote_measurement_cases": 2,
      "tool_success": {
        "count": 8,
        "total": 8,
        "percent": 100.0
      },
      "tool_measurement_cases": 2,
      "review_rate": {
        "count": 1,
        "total": 5,
        "percent": 20.0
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
        "count": 1,
        "total": 5,
        "percent": 20.0
      },
      "selective_accuracy": {
        "count": 0,
        "total": 1,
        "percent": 0.0
      },
      "multi_hop_evidence_success": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "provider_failures": 0,
      "budget_stops": 0,
      "authorization_or_budget_stops": 1,
      "retrieval_measurement_cases": 2,
      "failure_reason_counts": {
        "request_authorization_or_budget_failure": 1
      },
      "provider_requests_known": 4,
      "provider_request_count_complete": false,
      "latency": {
        "measured": 2,
        "missing": 3,
        "p50": 8.323,
        "p95": 20.988
      },
      "provider_usage_complete": false,
      "usage_unknown_cases": 3,
      "known_token_totals": {
        "input_tokens": 2970,
        "output_tokens": 444,
        "total_tokens": 3414,
        "reasoning_tokens_known": 139
      },
      "reasoning_usage_complete": false,
      "known_usage_cost_component_usd": 0.01038,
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
  "authorization_or_budget_stops": 1,
  "retrieval_measurement_cases": 10,
  "failure_reason_counts": {
    "request_authorization_or_budget_failure": 1
  },
  "provider_requests_known": 28,
  "provider_request_count_complete": false,
  "latency": {
    "measured": 10,
    "missing": 10,
    "p50": 18.011,
    "p95": 29.049
  },
  "provider_usage_complete": false,
  "provider_usage": [
    {
      "input_tokens": 1714,
      "output_tokens": 248,
      "total_tokens": 1962,
      "reasoning_tokens": 105
    },
    {
      "input_tokens": 2124,
      "output_tokens": 446,
      "total_tokens": 2570,
      "reasoning_tokens": 286
    },
    {
      "input_tokens": 2198,
      "output_tokens": 270,
      "total_tokens": 2468,
      "reasoning_tokens": 82
    },
    null,
    null,
    null,
    {
      "input_tokens": 1697,
      "output_tokens": 235,
      "total_tokens": 1932,
      "reasoning_tokens": 86
    },
    {
      "input_tokens": 2091,
      "output_tokens": 354,
      "total_tokens": 2445,
      "reasoning_tokens": 0
    },
    null,
    null,
    {
      "input_tokens": 3499,
      "output_tokens": 457,
      "total_tokens": 3956,
      "reasoning_tokens": 208
    },
    {
      "input_tokens": 3325,
      "output_tokens": 777,
      "total_tokens": 4102,
      "reasoning_tokens": 447
    },
    null,
    {
      "input_tokens": 4508,
      "output_tokens": 429,
      "total_tokens": 4937,
      "reasoning_tokens": 150
    },
    null,
    {
      "input_tokens": 2760,
      "output_tokens": 406,
      "total_tokens": 3166,
      "reasoning_tokens": 139
    },
    {
      "input_tokens": 210,
      "output_tokens": 38,
      "total_tokens": 248,
      "reasoning_tokens": 0
    },
    null,
    null,
    null
  ],
  "usage_unknown_cases": 10,
  "known_token_totals": {
    "input_tokens": 24126,
    "output_tokens": 3660,
    "total_tokens": 27786,
    "reasoning_tokens_known": 1503
  },
  "reasoning_usage_complete": false,
  "known_usage_cost_component_usd": 0.084852,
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
  "commit": "68b458f8ec155e663aacd24a516ad294fe3b986a",
  "evaluator_file_hashes": {
    "backend\\app\\evaluation\\ai_assisted.py": "da411b8e2b52fd5f11bef63a67e63146b4c0c4d507efb7953ccfe2b2f253bf1d",
    "backend\\app\\evaluation\\annotations.py": "9f34b03a11942d310c993dee37f92d33dfc35470c0e9fd17a37910880d819d05",
    "backend\\app\\evaluation\\benchmark.py": "4054f947f9376fc7c997c423fd3b54aff1041ed2d8fc4e5591373dbe2a885cc3",
    "backend\\app\\evaluation\\exploratory.py": "d15e8fd1668f465aaee482c48f9531a820e57c3613d91f8f88519ec91ad71ce2",
    "backend\\app\\evaluation\\metrics.py": "dbcd2e829756e7e59315dd4b09298492eac7a4f73bd9f95a4ac244ce8f383785",
    "backend\\app\\evaluation\\planning.py": "891d628cb0e8c6151b72cd29cea52c960edb8b2e6fa5981d94d02238872feaf1",
    "backend\\app\\evaluation\\records.py": "565e327880a168d6645d23b7a0cb7d12d25e3a9ae7b2bd17929227efff08f18f",
    "backend\\app\\evaluation\\reporting.py": "024e61f0ca90c3867308c9957ec98b15c7c708a2f994de250906fa02f215e65a",
    "backend\\app\\evaluation\\runner.py": "fd223cbe20614cb40ac428b8944dcd41a35a77545ef8f656de16723e1ae9a369",
    "backend\\app\\evaluation\\__init__.py": "7232dc1c103f85f0e947890c036ca95c2ff141a489a040ff7604f0866a168d45"
  },
  "prompt_code_sha256": "6c3d390905dd3c14fb8ae40cfb69cb70656b1f0b0639914b0f6ff16cb26e807c",
  "records_sha256": "d699cd693f843e2d651b238e4d9585f9af5563cbff45d0c8ffa303ec78a57726"
}
```
