# Read-only hosted evaluation

No provider calls made by scorer.

```json
{
  "cases": 20,
  "status_counts": {
    "completed": 20
  },
  "accuracy": {
    "count": 15,
    "total": 20,
    "percent": 75.0
  },
  "accuracy_wilson_95": {
    "low_percent": 53.1299122381256,
    "high_percent": 88.81382985923342
  },
  "confusion_matrix": {
    "SUPPORTED": {
      "SUPPORTED": 9,
      "CONTRADICTED": 0,
      "INSUFFICIENT_EVIDENCE": 0,
      "NEEDS_REVIEW": 2,
      "FAILED": 0
    },
    "CONTRADICTED": {
      "SUPPORTED": 0,
      "CONTRADICTED": 4,
      "INSUFFICIENT_EVIDENCE": 0,
      "NEEDS_REVIEW": 0,
      "FAILED": 0
    },
    "INSUFFICIENT_EVIDENCE": {
      "SUPPORTED": 0,
      "CONTRADICTED": 2,
      "INSUFFICIENT_EVIDENCE": 2,
      "NEEDS_REVIEW": 1,
      "FAILED": 0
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
    "count": 15,
    "total": 15,
    "percent": 100.0
  },
  "retrieval_recall_at_5": {
    "micro": {
      "count": 17,
      "total": 22,
      "percent": 77.27272727272727
    },
    "macro_percent": 85.55555555555557
  },
  "retrieval_excluded": 5,
  "insufficient_recall": {
    "count": 2,
    "total": 5,
    "percent": 40.0
  },
  "quote_integrity": {
    "count": 30,
    "total": 30,
    "percent": 100.0
  },
  "quote_measurement_cases": 20,
  "tool_success": {
    "count": 106,
    "total": 106,
    "percent": 100.0
  },
  "tool_measurement_cases": 20,
  "review_rate": {
    "count": 3,
    "total": 20,
    "percent": 15.0
  },
  "needs_review_predictions": {
    "count": 3,
    "total": 20,
    "percent": 15.0
  },
  "abstention_rate": {
    "count": 5,
    "total": 20,
    "percent": 25.0
  },
  "decisive_coverage": {
    "count": 15,
    "total": 20,
    "percent": 75.0
  },
  "selective_accuracy": {
    "count": 13,
    "total": 15,
    "percent": 86.66666666666667
  },
  "per_category": {
    "supported": {
      "cases": 6,
      "status_counts": {
        "completed": 6
      },
      "accuracy": {
        "count": 6,
        "total": 6,
        "percent": 100.0
      },
      "accuracy_wilson_95": {
        "low_percent": 60.96657120978346,
        "high_percent": 100
      },
      "retrieval_at_5": {
        "count": 6,
        "total": 6,
        "percent": 100.0
      },
      "retrieval_recall_at_5": {
        "micro": {
          "count": 6,
          "total": 7,
          "percent": 85.71428571428571
        },
        "macro_percent": 91.66666666666667
      },
      "retrieval_excluded": 0,
      "insufficient_recall": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "quote_integrity": {
        "count": 6,
        "total": 6,
        "percent": 100.0
      },
      "quote_measurement_cases": 6,
      "tool_success": {
        "count": 24,
        "total": 24,
        "percent": 100.0
      },
      "tool_measurement_cases": 6,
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
        "count": 6,
        "total": 6,
        "percent": 100.0
      },
      "selective_accuracy": {
        "count": 6,
        "total": 6,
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
      "retrieval_measurement_cases": 6,
      "failure_reason_counts": {},
      "provider_requests_known": 18,
      "provider_request_count_complete": true,
      "latency": {
        "measured": 6,
        "missing": 0,
        "p50": 23.069,
        "p95": 25.371
      },
      "provider_usage_complete": true,
      "usage_unknown_cases": 0,
      "known_token_totals": {
        "input_tokens": 11628,
        "output_tokens": 1834,
        "total_tokens": 13462,
        "reasoning_tokens_known": 889
      },
      "reasoning_usage_complete": true,
      "known_usage_cost_component_usd": 0.041596,
      "estimated_cost_usd": 0.041596
    },
    "contradicted": {
      "cases": 4,
      "status_counts": {
        "completed": 4
      },
      "accuracy": {
        "count": 4,
        "total": 4,
        "percent": 100.0
      },
      "accuracy_wilson_95": {
        "low_percent": 51.01091635454027,
        "high_percent": 100
      },
      "retrieval_at_5": {
        "count": 4,
        "total": 4,
        "percent": 100.0
      },
      "retrieval_recall_at_5": {
        "micro": {
          "count": 4,
          "total": 4,
          "percent": 100.0
        },
        "macro_percent": 100.0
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
      "quote_measurement_cases": 4,
      "tool_success": {
        "count": 22,
        "total": 22,
        "percent": 100.0
      },
      "tool_measurement_cases": 4,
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
        "count": 4,
        "total": 4,
        "percent": 100.0
      },
      "selective_accuracy": {
        "count": 4,
        "total": 4,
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
      "retrieval_measurement_cases": 4,
      "failure_reason_counts": {},
      "provider_requests_known": 12,
      "provider_request_count_complete": true,
      "latency": {
        "measured": 4,
        "missing": 0,
        "p50": 24.047,
        "p95": 31.945
      },
      "provider_usage_complete": true,
      "usage_unknown_cases": 0,
      "known_token_totals": {
        "input_tokens": 8641,
        "output_tokens": 1116,
        "total_tokens": 9757,
        "reasoning_tokens_known": 273
      },
      "reasoning_usage_complete": true,
      "known_usage_cost_component_usd": 0.028442,
      "estimated_cost_usd": 0.028442
    },
    "multi_hop": {
      "cases": 5,
      "status_counts": {
        "completed": 5
      },
      "accuracy": {
        "count": 3,
        "total": 5,
        "percent": 60.0
      },
      "accuracy_wilson_95": {
        "low_percent": 23.07242812760128,
        "high_percent": 88.2379225767352
      },
      "retrieval_at_5": {
        "count": 5,
        "total": 5,
        "percent": 100.0
      },
      "retrieval_recall_at_5": {
        "micro": {
          "count": 7,
          "total": 11,
          "percent": 63.63636363636363
        },
        "macro_percent": 66.66666666666666
      },
      "retrieval_excluded": 0,
      "insufficient_recall": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "quote_integrity": {
        "count": 12,
        "total": 12,
        "percent": 100.0
      },
      "quote_measurement_cases": 5,
      "tool_success": {
        "count": 34,
        "total": 34,
        "percent": 100.0
      },
      "tool_measurement_cases": 5,
      "review_rate": {
        "count": 2,
        "total": 5,
        "percent": 40.0
      },
      "needs_review_predictions": {
        "count": 2,
        "total": 5,
        "percent": 40.0
      },
      "abstention_rate": {
        "count": 2,
        "total": 5,
        "percent": 40.0
      },
      "decisive_coverage": {
        "count": 3,
        "total": 5,
        "percent": 60.0
      },
      "selective_accuracy": {
        "count": 3,
        "total": 3,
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
      "retrieval_measurement_cases": 5,
      "failure_reason_counts": {},
      "provider_requests_known": 15,
      "provider_request_count_complete": true,
      "latency": {
        "measured": 5,
        "missing": 0,
        "p50": 30.213,
        "p95": 41.29
      },
      "provider_usage_complete": true,
      "usage_unknown_cases": 0,
      "known_token_totals": {
        "input_tokens": 19136,
        "output_tokens": 2407,
        "total_tokens": 21543,
        "reasoning_tokens_known": 955
      },
      "reasoning_usage_complete": true,
      "known_usage_cost_component_usd": 0.062342,
      "estimated_cost_usd": 0.062342
    },
    "insufficient": {
      "cases": 5,
      "status_counts": {
        "completed": 5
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
        "count": 2,
        "total": 5,
        "percent": 40.0
      },
      "quote_integrity": {
        "count": 5,
        "total": 5,
        "percent": 100.0
      },
      "quote_measurement_cases": 5,
      "tool_success": {
        "count": 26,
        "total": 26,
        "percent": 100.0
      },
      "tool_measurement_cases": 5,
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
        "count": 3,
        "total": 5,
        "percent": 60.0
      },
      "decisive_coverage": {
        "count": 2,
        "total": 5,
        "percent": 40.0
      },
      "selective_accuracy": {
        "count": 0,
        "total": 2,
        "percent": 0.0
      },
      "multi_hop_evidence_success": {
        "count": 0,
        "total": 0,
        "percent": null
      },
      "provider_failures": 0,
      "budget_stops": 0,
      "authorization_or_budget_stops": 0,
      "retrieval_measurement_cases": 5,
      "failure_reason_counts": {},
      "provider_requests_known": 19,
      "provider_request_count_complete": true,
      "latency": {
        "measured": 5,
        "missing": 0,
        "p50": 31.332,
        "p95": 35.993
      },
      "provider_usage_complete": true,
      "usage_unknown_cases": 0,
      "known_token_totals": {
        "input_tokens": 17853,
        "output_tokens": 1274,
        "total_tokens": 19127,
        "reasoning_tokens_known": 387
      },
      "reasoning_usage_complete": true,
      "known_usage_cost_component_usd": 0.048446,
      "estimated_cost_usd": 0.048446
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
  "retrieval_measurement_cases": 20,
  "failure_reason_counts": {},
  "provider_requests_known": 64,
  "provider_request_count_complete": true,
  "latency": {
    "measured": 20,
    "missing": 0,
    "p50": 25.371,
    "p95": 35.993
  },
  "provider_usage_complete": true,
  "provider_usage": [
    {
      "input_tokens": 1721,
      "output_tokens": 278,
      "total_tokens": 1999,
      "reasoning_tokens": 135
    },
    {
      "input_tokens": 2124,
      "output_tokens": 474,
      "total_tokens": 2598,
      "reasoning_tokens": 314
    },
    {
      "input_tokens": 2198,
      "output_tokens": 268,
      "total_tokens": 2466,
      "reasoning_tokens": 72
    },
    {
      "input_tokens": 2086,
      "output_tokens": 210,
      "total_tokens": 2296,
      "reasoning_tokens": 62
    },
    {
      "input_tokens": 1822,
      "output_tokens": 255,
      "total_tokens": 2077,
      "reasoning_tokens": 106
    },
    {
      "input_tokens": 1677,
      "output_tokens": 349,
      "total_tokens": 2026,
      "reasoning_tokens": 200
    },
    {
      "input_tokens": 1697,
      "output_tokens": 236,
      "total_tokens": 1933,
      "reasoning_tokens": 87
    },
    {
      "input_tokens": 1973,
      "output_tokens": 302,
      "total_tokens": 2275,
      "reasoning_tokens": 0
    },
    {
      "input_tokens": 2414,
      "output_tokens": 229,
      "total_tokens": 2643,
      "reasoning_tokens": 0
    },
    {
      "input_tokens": 2557,
      "output_tokens": 349,
      "total_tokens": 2906,
      "reasoning_tokens": 186
    },
    {
      "input_tokens": 3505,
      "output_tokens": 343,
      "total_tokens": 3848,
      "reasoning_tokens": 90
    },
    {
      "input_tokens": 3186,
      "output_tokens": 838,
      "total_tokens": 4024,
      "reasoning_tokens": 516
    },
    {
      "input_tokens": 4034,
      "output_tokens": 503,
      "total_tokens": 4537,
      "reasoning_tokens": 179
    },
    {
      "input_tokens": 4444,
      "output_tokens": 398,
      "total_tokens": 4842,
      "reasoning_tokens": 113
    },
    {
      "input_tokens": 3967,
      "output_tokens": 325,
      "total_tokens": 4292,
      "reasoning_tokens": 57
    },
    {
      "input_tokens": 2760,
      "output_tokens": 442,
      "total_tokens": 3202,
      "reasoning_tokens": 177
    },
    {
      "input_tokens": 7612,
      "output_tokens": 128,
      "total_tokens": 7740,
      "reasoning_tokens": 33
    },
    {
      "input_tokens": 1855,
      "output_tokens": 238,
      "total_tokens": 2093,
      "reasoning_tokens": 84
    },
    {
      "input_tokens": 2825,
      "output_tokens": 85,
      "total_tokens": 2910,
      "reasoning_tokens": 0
    },
    {
      "input_tokens": 2801,
      "output_tokens": 381,
      "total_tokens": 3182,
      "reasoning_tokens": 93
    }
  ],
  "usage_unknown_cases": 0,
  "known_token_totals": {
    "input_tokens": 57258,
    "output_tokens": 6631,
    "total_tokens": 63889,
    "reasoning_tokens_known": 2504
  },
  "reasoning_usage_complete": true,
  "known_usage_cost_component_usd": 0.180826,
  "estimated_cost_usd": 0.180826,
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
  "commit": "0dc0fa636c4d64c0c3fcf7fa41546a4649a191f1",
  "evaluator_file_hashes": {
    "backend\\app\\evaluation\\ai_assisted.py": "da411b8e2b52fd5f11bef63a67e63146b4c0c4d507efb7953ccfe2b2f253bf1d",
    "backend\\app\\evaluation\\annotations.py": "9f34b03a11942d310c993dee37f92d33dfc35470c0e9fd17a37910880d819d05",
    "backend\\app\\evaluation\\benchmark.py": "4054f947f9376fc7c997c423fd3b54aff1041ed2d8fc4e5591373dbe2a885cc3",
    "backend\\app\\evaluation\\exploratory.py": "d15e8fd1668f465aaee482c48f9531a820e57c3613d91f8f88519ec91ad71ce2",
    "backend\\app\\evaluation\\metrics.py": "dbcd2e829756e7e59315dd4b09298492eac7a4f73bd9f95a4ac244ce8f383785",
    "backend\\app\\evaluation\\planning.py": "891d628cb0e8c6151b72cd29cea52c960edb8b2e6fa5981d94d02238872feaf1",
    "backend\\app\\evaluation\\records.py": "50f6bb0eeefa693b5852abd4299a08fe5a8ff0ec241c135f60252b09fc2fb294",
    "backend\\app\\evaluation\\reporting.py": "024e61f0ca90c3867308c9957ec98b15c7c708a2f994de250906fa02f215e65a",
    "backend\\app\\evaluation\\runner.py": "7ccd7096db5f03e3e129a1c52e29c8c4da0e34577bfdf151dc2144957046901e",
    "backend\\app\\evaluation\\__init__.py": "7232dc1c103f85f0e947890c036ca95c2ff141a489a040ff7604f0866a168d45"
  },
  "prompt_code_sha256": "6c3d390905dd3c14fb8ae40cfb69cb70656b1f0b0639914b0f6ff16cb26e807c",
  "records_sha256": "5aeefccd2d357147cdabec1199eba51247acdff18b4048f1bcd22d062bf90843"
}
```
