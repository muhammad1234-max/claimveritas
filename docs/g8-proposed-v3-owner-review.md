# Proposed-v3 — one consolidated owner review sheet

4 December 2026. DRAFT, not frozen. No source inspection or final approval recorded.

Candidate canonical SHA-256: `2087dc155f92c8830c10a7d3499814918d7a022e5f0bf4d7e2ff84d228fc5b10`. Source SHA-256: `8f0b656302f9864cc87e040c371f209a9d65ae1a6cecc25ca5eb737e872d721a`.

Old CV-03/16/14 recommendations were accepted as AI advice only. That did NOT approve revised wording, final references or any READ attestation. Seventeen historical AI reviews are reused with explicit lineage; six fresh case judgments remain pending.

Changed cases come first. Each case includes the exact claim, provisional advice, existing reviewer explanations and original source slices. The HTML companion also includes complete relevant root provisions, including Article 2 scope, in expandable panels.

## Decision shorthand

`CV-XX ADVICE A/B` accepts advice only, not source inspection or final reference approval. `CV-XX HOLD — reason` approves nothing. Only after genuinely checking passages AND complete relevant context, use `CV-XX READ A/B` to select that review's full judgment, or `CV-XX READ CORRECT — verdict; evidence/groups; reason`. For revised cases wait for fresh A/B reviews, or explicitly supply a substantive owner correction after actual inspection. These syntax examples are not filled decisions. No agreement is automatically approved. Final dataset adoption is a separate decision after fresh review.

## CV-03

**Exact claim:** Whenever training, validation or testing data sets are used to develop a high-risk AI system using techniques that train AI models with data, those data sets must meet the quality criteria in Article 10(2) to (5).

**Recommendation:** SUPPORTED (provisional engineering recommendation; fresh AI judgments pending)

The revised conditional tests dataset quality only when the relevant datasets are used, and keeps the data-training scope. It no longer asserts that every system must use all three dataset types.

Superseded-v2 history only: A NEEDS_REVIEW; B SUPPORTED. Owner accepted A's recommendation, without source-inspection attestation. Neither old judgment applies to this new wording. Fresh A/B: PENDING.

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_10_P1 [0,323) — engineering source context, not approved reference evidence

```text

                        1.   High-risk AI systems which make use of techniques involving the training of AI models with data shall be developed on the basis of training, validation and testing data sets that meet the quality criteria referred to in paragraphs 2 to 5 whenever such data sets are used.
                     
```

**Owner source inspection / final reference approval:** PENDING. Fresh reviews pending.

## CV-14

**Exact claim:** For high-risk AI systems listed in point 1 of Annex III, where harmonised standards do not exist and common specifications are not available, the required conformity assessment procedure includes periodic audits by the notified body to check that the provider maintains and applies its quality management system.

**Recommendation:** SUPPORTED with necessary cross-provision groups (provisional; fresh qualification pending)

Article 43(1) gives the point-1 scope and the absence-of-standards/common-specifications trigger requiring Annex VII. Annex VII item 5.3 supplies the periodic-audit duty. Article 43 alone omits that duty; Annex VII alone omits this trigger. The existing audited occurrence is an earlier Annex VII mention in the SAME complete paragraph, not an independently audited second occurrence. Reviewers must judge sufficiency honestly.

Superseded-v2 history only: A SUPPORTED; B SUPPORTED. Owner accepted A's recommendation, without source-inspection attestation. Neither old judgment applies to this new wording. Fresh A/B: PENDING.

Proposed audited path: `4778069883d5557c7f60305da93e4879df54db76ab17c68f3c3d64c32af56e2a` — ART_43_P1 → ANNEX_VII; downward containment → ANNEX_VII_ITEM_5_3. Only this existing occurrence is used; no new edge is promoted.

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_43_P1 [0,4429) — engineering source context, not approved reference evidence

```text

                        1.   For high-risk AI systems listed in point 1 of Annex III, where, in demonstrating the compliance of a high-risk AI system with the requirements set out in Section 2, the provider has applied harmonised standards referred to in Article 40, or, where applicable, common specifications referred to in Article 41, the provider shall opt for one of the following conformity assessment procedures based on:
                        
                           
                           
                           
                              
                                 
                                    (a)
                                 
                                 
                                    the internal control referred to in Annex VI; or
                                 
                              
                           
                        
                        
                           
                           
                           
                              
                                 
                                    (b)
                                 
                                 
                                    the assessment of the quality management system and the assessment of the technical documentation, with the involvement of a notified body, referred to in Annex VII.
                                 
                              
                           
                        
                        In demonstrating the compliance of a high-risk AI system with the requirements set out in Section 2, the provider shall follow the conformity assessment procedure set out in Annex VII where:
                        
                           
                           
                           
                              
                                 
                                    (a)
                                 
                                 
                                    harmonised standards referred to in Article 40 do not exist, and common specifications referred to in Article 41 are not available;
                                 
                              
                           
                        
                        
                           
                           
                           
                              
                                 
                                    (b)
                                 
                                 
                                    the provider has not applied, or has applied only part of, the harmonised standard;
                                 
                              
                           
                        
                        
                           
                           
                           
                              
                                 
                                    (c)
                                 
                                 
                                    the common specifications referred to in point (a) exist, but the provider has not applied them;
                                 
                              
                           
                        
                        
                           
                           
                           
                              
                                 
                                    (d)
                                 
                                 
                                    one or more of the harmonised standards referred to in point (a) has been published with a restriction, and only on the part of the standard that was restricted.
                                 
                              
                           
                        
                        For the purposes of the conformity assessment procedure referred to in Annex VII, the provider may choose any of the notified bodies. However, where the high-risk AI system is intended to be put into service by law enforcement, immigration or asylum authorities or by Union institutions, bodies, offices or agencies, the market surveillance authority referred to in Article 74(8) or (9), as applicable, shall act as a notified body.
                     
```

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ANNEX_VII_ITEM_5_3 [0,544) — engineering source context, not approved reference evidence

```text

                     
                     
                        5.3.
                     
                     
                        The notified body shall carry out periodic audits to make sure that the provider maintains and applies the quality management system and shall provide the provider with an audit report. In the context of those audits, the notified body may carry out additional tests of the AI systems for which a Union technical documentation assessment certificate was issued.
                     
                  
```

**Owner source inspection / final reference approval:** PENDING. Fresh reviews pending.

## CV-16

**Exact claim:** The Act specifies a minimum score of 95 out of 100 on a benchmark named 'RegulaBench' for high-risk AI systems subject to Article 15.

**Recommendation:** INSUFFICIENT_EVIDENCE within this frozen subset (provisional; fresh AI judgments pending)

Article 15 requires appropriate accuracy and encourages benchmarking; it does not specify this named benchmark or score. The exact name has zero matches across the 347 stored sections. Failed search alone is not proof of contradiction or absence from law outside this subset. This intentionally artificial negative may be easier than a natural regulatory claim.

Superseded-v2 history only: A CONTRADICTED; B INSUFFICIENT_EVIDENCE. Owner accepted A's recommendation, without source-inspection attestation. Neither old judgment applies to this new wording. Fresh A/B: PENDING.

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_15_P1 [0,282) — engineering source context, not approved reference evidence

```text

                        1.   High-risk AI systems shall be designed and developed in such a way that they achieve an appropriate level of accuracy, robustness, and cybersecurity, and that they perform consistently in those respects throughout their lifecycle.
                     
```

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_15_P2 [0,437) — engineering source context, not approved reference evidence

```text

                        2.   To address the technical aspects of how to measure the appropriate levels of accuracy and robustness set out in paragraph 1 and any other relevant performance metrics, the Commission shall, in cooperation with relevant stakeholders and organisations such as metrology and benchmarking authorities, encourage, as appropriate, the development of benchmarks and measurement methodologies.
                     
```

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_15_P3 [0,191) — engineering source context, not approved reference evidence

```text

                        3.   The levels of accuracy and the relevant accuracy metrics of high-risk AI systems shall be declared in the accompanying instructions of use.
                     
```

**Owner source inspection / final reference approval:** PENDING. Fresh reviews pending.

## CV-01

**Exact claim:** High-risk AI systems must allow automatic recording of events over their lifetime.

**Recommendation:** SUPPORTED — existing AI verdict agreement, not owner approval

Review source scope and exceptions. Shared AI agreement can be wrong; no automatic approval.

**Historical AI A:** SUPPORTED; logical form single; audited multi-hop False.

Article 12(1) expressly requires the technical capability to record events automatically over the system’s lifetime.

**Limits:** The claim concerns logging capability, not a requirement to retain every event indefinitely. Read within the Act’s applicable high-risk scope, including Article 2(2), which limits the provisions applicable to Section B of Annex I products; no claim is made about excluded systems.

**Evidence necessity:** Article 12(1) settles the proposition without a referenced provision.

**Historical AI B:** SUPPORTED; logical form single; audited multi-hop False.

Article 12(1) explicitly requires high-risk AI systems to technically allow for the automatic recording of events (logs) over the lifetime of the system.

**Limits:** Article 12(1) specifies 'technically allow for' and notes '(logs)', whereas the claim omits the word 'technically' and parenthetical '(logs)', though the core obligation is directly stated.

**Evidence necessity:** 

Structured differences: none

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_12_P1 [25,152) — supports

```text
1.   High-risk AI systems shall technically allow for the automatic recording of events (logs) over the lifetime of the system.
```

**Owner source inspection / final reference approval:** PENDING.

## CV-02

**Exact claim:** Risk management is a continuous iterative process throughout the lifecycle of a high-risk AI system.

**Recommendation:** SUPPORTED — existing AI verdict agreement, not owner approval

Review source scope and exceptions. Shared AI agreement can be wrong; no automatic approval.

**Historical AI A:** SUPPORTED; logical form single; audited multi-hop False.

Article 9(2) characterises the risk management system as a continuous iterative process throughout the entire lifecycle and requires regular systematic review and updating.

**Limits:** Article 9(3) limits the risks concerned to those reasonably mitigated or eliminated through development, design or adequate technical information. Read within the Act’s applicable high-risk scope, including Article 2(2), which limits the provisions applicable to Section B of Annex I products; no claim is made about excluded systems.

**Evidence necessity:** The first sentence of Article 9(2) is sufficient.

**Historical AI B:** SUPPORTED; logical form single; audited multi-hop False.

Article 9(2) states that the risk management system shall be understood as a continuous iterative process planned and run throughout the entire lifecycle of a high-risk AI system.

**Limits:** 

**Evidence necessity:** 

Structured differences: none

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_9_P2 [25,234) — supports

```text
2.   The risk management system shall be understood as a continuous iterative process planned and run throughout the entire lifecycle of a high-risk AI system, requiring regular systematic review and updating.
```

**Owner source inspection / final reference approval:** PENDING.

## CV-04

**Exact claim:** Human oversight must be possible while a high-risk AI system is in use.

**Recommendation:** SUPPORTED — existing AI verdict agreement, not owner approval

Review source scope and exceptions. Shared AI agreement can be wrong; no automatic approval.

**Historical AI A:** SUPPORTED; logical form single; audited multi-hop False.

Article 14(1) requires design and development allowing effective oversight by natural persons while the system is in use.

**Limits:** Article 14(3) makes oversight measures proportionate to risks, autonomy and context; Article 14(5) has a limited exception to the two-person verification rule, not to oversight generally. Read within the Act’s applicable high-risk scope, including Article 2(2), which limits the provisions applicable to Section B of Annex I products; no claim is made about excluded systems.

**Evidence necessity:** Article 14(1) settles the claim.

**Historical AI B:** SUPPORTED; logical form single; audited multi-hop False.

Article 14(1) mandates that high-risk AI systems be designed and developed so that they can be effectively overseen by natural persons during the period in which they are in use.

**Limits:** 

**Evidence necessity:** 

Structured differences: none

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_14_P1 [25,256) — supports

```text
1.   High-risk AI systems shall be designed and developed in such a way, including with appropriate human-machine interface tools, that they can be effectively overseen by natural persons during the period in which they are in use.
```

**Owner source inspection / final reference approval:** PENDING.

## CV-05

**Exact claim:** High-risk AI systems must achieve appropriate accuracy, robustness and cybersecurity.

**Recommendation:** SUPPORTED — existing AI verdict agreement, not owner approval

Review source scope and exceptions. Shared AI agreement can be wrong; no automatic approval.

**Historical AI A:** SUPPORTED; logical form conjunction; audited multi-hop False.

Article 15(1) expressly requires all three attributes—accuracy, robustness and cybersecurity—at an appropriate level, maintained consistently through the lifecycle.

**Limits:** No universal numerical threshold is asserted; Article 15(5) tailors cybersecurity solutions to circumstances and risks. Read within the Act’s applicable high-risk scope, including Article 2(2), which limits the provisions applicable to Section B of Annex I products; no claim is made about excluded systems.

**Evidence necessity:** One passage establishes all three conjuncts; a separate group for each would duplicate the same premise.

**Historical AI B:** SUPPORTED; logical form conjunction; audited multi-hop False.

Article 15(1) requires high-risk AI systems to be designed and developed so that they achieve an appropriate level of all three conjuncts—accuracy, robustness, and cybersecurity—and perform consistently in those respects throughout their lifecycle.

**Limits:** 

**Evidence necessity:** 

Structured differences: none

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_15_P1 [25,260) — supports

```text
1.   High-risk AI systems shall be designed and developed in such a way that they achieve an appropriate level of accuracy, robustness, and cybersecurity, and that they perform consistently in those respects throughout their lifecycle.
```

**Owner source inspection / final reference approval:** PENDING.

## CV-06

**Exact claim:** Providers of high-risk AI systems must put a quality management system in place.

**Recommendation:** SUPPORTED — existing AI verdict agreement, not owner approval

Review source scope and exceptions. Shared AI agreement can be wrong; no automatic approval.

**Historical AI A:** SUPPORTED; logical form single; audited multi-hop False.

Article 17(1) expressly imposes the quality management system obligation; Article 16(c) independently restates it among providers’ obligations.

**Limits:** Article 17(2) requires proportionate implementation; Article 17(3) permits incorporation in sectoral systems; Article 17(4) deems specified obligations fulfilled through applicable financial-services governance. Read within the Act’s applicable high-risk scope, including Article 2(2), which limits the provisions applicable to Section B of Annex I products; no claim is made about excluded systems.

**Evidence necessity:** Either Article 17(1) or Article 16(c), read with its provider chapeau, establishes the basic obligation; the audited pointer is not necessary.

**Historical AI B:** SUPPORTED; logical form single; audited multi-hop False.

Article 17(1) directly requires providers of high-risk AI systems to put a quality management system in place, and Article 16(c) independently obliges providers to have a quality management system in place complying with Article 17 (subject to the financial-institution deeming rule in Article 17(4)).

**Limits:** Article 17(4) provides a partial deeming rule for financial institutions subject to Union financial services law (except points (g), (h), and (i)), though the general obligation on providers in Article 17(1) and Article 16(c) directly supports the claim.

**Evidence necessity:** 

Structured differences: source_evidence

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_17_P1 [25,156) — supports

```text
1.   Providers of high-risk AI systems shall put a quality management system in place that ensures compliance with this Regulation.
```

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_16_POINT_C [65,237) — supports

```text
(c)
                              
                              
                                 have a quality management system in place which complies with Article 17;
```

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_17_P4 [25,591) — context

```text
4.   For providers that are financial institutions subject to requirements regarding their internal governance, arrangements or processes under Union financial services law, the obligation to put in place a quality management system, with the exception of paragraph 1, points (g), (h) and (i) of this Article, shall be deemed to be fulfilled by complying with the rules on internal governance arrangements or processes pursuant to the relevant Union financial services law. To that end, any harmonised standards referred to in Article 40 shall be taken into account.
```

**Owner source inspection / final reference approval:** PENDING.

## CV-07

**Exact claim:** High-risk AI systems are exempt from automatic event logging.

**Recommendation:** CONTRADICTED — existing AI verdict agreement, not owner approval

Review source scope and exceptions. Shared AI agreement can be wrong; no automatic approval.

**Historical AI A:** CONTRADICTED; logical form single; audited multi-hop False.

Article 12(1) imposes automatic logging capability, directly contrary to the asserted general exemption.

**Limits:** This is a contradiction of a blanket exemption, not a claim that every excluded system is governed by Article 12. Read within the Act’s applicable high-risk scope, including Article 2(2), which limits the provisions applicable to Section B of Annex I products; no claim is made about excluded systems.

**Evidence necessity:** Article 12(1) alone supplies the contrary rule.

**Historical AI B:** CONTRADICTED; logical form single; audited multi-hop False.

Article 12(1) establishes the opposite rule: high-risk AI systems shall technically allow for the automatic recording of events (logs) over the lifetime of the system, rather than being exempt.

**Limits:** 

**Evidence necessity:** 

Structured differences: none

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_12_P1 [25,152) — contradicts

```text
1.   High-risk AI systems shall technically allow for the automatic recording of events (logs) over the lifetime of the system.
```

**Owner source inspection / final reference approval:** PENDING.

## CV-08

**Exact claim:** Human oversight is forbidden for high-risk AI systems.

**Recommendation:** CONTRADICTED — existing AI verdict agreement, not owner approval

Review source scope and exceptions. Shared AI agreement can be wrong; no automatic approval.

**Historical AI A:** CONTRADICTED; logical form single; audited multi-hop False.

Article 14(1) requires effective human oversight to be possible during use, directly contradicting the asserted prohibition.

**Limits:** The specific exception to two-person verification in Article 14(5) is not a general prohibition of oversight. Read within the Act’s applicable high-risk scope, including Article 2(2), which limits the provisions applicable to Section B of Annex I products; no claim is made about excluded systems.

**Evidence necessity:** Article 14(1) directly contradicts the claim.

**Historical AI B:** CONTRADICTED; logical form single; audited multi-hop False.

Article 14(1) requires that high-risk AI systems be designed and developed so they can be effectively overseen by natural persons during use, directly contradicting the claim that human oversight is forbidden.

**Limits:** 

**Evidence necessity:** 

Structured differences: none

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_14_P1 [25,256) — contradicts

```text
1.   High-risk AI systems shall be designed and developed in such a way, including with appropriate human-machine interface tools, that they can be effectively overseen by natural persons during the period in which they are in use.
```

**Owner source inspection / final reference approval:** PENDING.

## CV-09

**Exact claim:** A high-risk AI system need not achieve any appropriate level of cybersecurity.

**Recommendation:** CONTRADICTED — existing AI verdict agreement, not owner approval

Review source scope and exceptions. Shared AI agreement can be wrong; no automatic approval.

**Historical AI A:** CONTRADICTED; logical form single; audited multi-hop False.

Article 15(1) expressly requires achievement of an appropriate level of cybersecurity; it is not optional.

**Limits:** Appropriateness is risk- and circumstance-dependent under Article 15(5). Read within the Act’s applicable high-risk scope, including Article 2(2), which limits the provisions applicable to Section B of Annex I products; no claim is made about excluded systems.

**Evidence necessity:** Article 15(1) is sufficient contrary evidence.

**Historical AI B:** CONTRADICTED; logical form single; audited multi-hop False.

Article 15(1) explicitly requires high-risk AI systems to be designed and developed so that they achieve an appropriate level of accuracy, robustness, and cybersecurity, directly contradicting the claim.

**Limits:** 

**Evidence necessity:** 

Structured differences: none

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_15_P1 [25,260) — contradicts

```text
1.   High-risk AI systems shall be designed and developed in such a way that they achieve an appropriate level of accuracy, robustness, and cybersecurity, and that they perform consistently in those respects throughout their lifecycle.
```

**Owner source inspection / final reference approval:** PENDING.

## CV-10

**Exact claim:** Risk management is a one-time exercise that ends before a high-risk AI system is deployed.

**Recommendation:** CONTRADICTED — existing AI verdict agreement, not owner approval

A and B disagree on logical form (conjunction versus single). Resolve the full structured judgment, not just the shared verdict.

**Historical AI A:** CONTRADICTED; logical form conjunction; audited multi-hop False.

Article 9(2) requires an iterative process throughout the entire lifecycle with regular review and updating. This contradicts both a one-time exercise and an end before deployment.

**Limits:** Article 9(8) requires pre-market testing but does not terminate the ongoing risk management process. Read within the Act’s applicable high-risk scope, including Article 2(2), which limits the provisions applicable to Section B of Annex I products; no claim is made about excluded systems.

**Evidence necessity:** Article 9(2) supplies contrary evidence for both components.

**Historical AI B:** CONTRADICTED; logical form single; audited multi-hop False.

Article 9(2) defines the risk management system as a continuous iterative process planned and run throughout the entire lifecycle of a high-risk AI system with regular systematic review and updating, directly contradicting a one-time exercise ending before deployment.

**Limits:** 

**Evidence necessity:** 

Structured differences: logical_form

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_9_P2 [25,234) — contradicts

```text
2.   The risk management system shall be understood as a continuous iterative process planned and run throughout the entire lifecycle of a high-risk AI system, requiring regular systematic review and updating.
```

**Owner source inspection / final reference approval:** PENDING.

## CV-11

**Exact claim:** The technical documentation that must be drawn up before a high-risk AI system is placed on the market or put into service must include its intended purpose among the minimum documentation elements.

**Recommendation:** SUPPORTED — existing AI verdict agreement, not owner approval

Both qualify the audited path, but necessity of each provision still requires owner inspection.

**Historical AI A:** SUPPORTED; logical form conjunction; audited multi-hop True.

Article 11(1) establishes the pre-market or pre-service documentation duty and minimum Annex IV content. Annex IV point 1(a) specifies intended purpose as part of the general description.

**Limits:** Annex IV introduces the list as applicable to the relevant AI system. Article 11(1) allows simplified presentation by SMEs and start-ups; this is not an exemption from the elements. Read within the Act’s applicable high-risk scope, including Article 2(2), which limits the provisions applicable to Section B of Annex I products; no claim is made about excluded systems.

**Evidence necessity:** Article 11(1) alone does not name intended purpose as a minimum item; Annex IV point 1(a) alone does not state the pre-market or pre-service timing. Both are required.

**Historical AI B:** SUPPORTED; logical form conjunction; audited multi-hop True.

Article 11(1) requires technical documentation of a high-risk AI system to be drawn up before placing on the market or putting into service and to contain, at a minimum, the elements in Annex IV; Annex IV, point 1(a) includes 'its intended purpose' as the first required item.

**Limits:** Article 11(1) allows SMEs, including start-ups, to provide the Annex IV elements in a simplified manner using a Commission form, though the minimum elements themselves remain those specified in Annex IV.

**Evidence necessity:** Article 11(1) establishes the timing requirement (drawn up before placing on the market or putting into service) and incorporation of Annex IV minimum elements, but does not list 'intended purpose'; Annex IV, point 1(a) specifies 'its intended purpose' among the minimum technical documentation elements, but does not state when the technical documentation must be drawn up.

Structured differences: source_evidence

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_11_P1 [25,1162) — supports

```text
1.   The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service and shall be kept up-to date.
                        The technical documentation shall be drawn up in such a way as to demonstrate that the high-risk AI system complies with the requirements set out in this Section and to provide national competent authorities and notified bodies with the necessary information in a clear and comprehensive form to assess the compliance of the AI system with those requirements. It shall contain, at a minimum, the elements set out in Annex IV. SMEs, including start-ups, may provide the elements of the technical documentation specified in Annex IV in a simplified manner. To that end, the Commission shall establish a simplified technical documentation form targeted at the needs of small and microenterprises. Where an SME, including a start-up, opts to provide the information required in Annex IV in a simplified manner, it shall use the form referred to in this paragraph. Notified bodies shall accept the form for the purposes of the conformity assessment.
```

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ANNEX_IV_ITEM_1_POINT_A [71,301) — supports

```text
(a)
                                 
                                 
                                    its intended purpose, the name of the provider and the version of the system reflecting its relation to previous versions;
```

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_11_P1 [25,193) — supports

```text
1.   The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service and shall be kept up-to date.
```

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_11_P1 [578,643) — supports

```text
It shall contain, at a minimum, the elements set out in Annex IV.
```

**Owner source inspection / final reference approval:** PENDING.

## CV-12

**Exact claim:** The detailed risk-management-system description required in the technical documentation under Article 11 concerns a process that must run iteratively throughout the high-risk system’s lifecycle, with regular systematic review and updating.

**Recommendation:** SUPPORTED — existing AI verdict agreement, not owner approval

Both qualify the audited path, but necessity of each provision still requires owner inspection.

**Historical AI A:** SUPPORTED; logical form conjunction; audited multi-hop True.

Article 11(1) requires Annex IV documentation for high-risk AI systems; Annex IV point 5 requires a detailed risk management system description in accordance with Article 9; Article 9(2) specifies the iterative lifecycle process and regular systematic review and updating.

**Limits:** Annex IV qualifies its information list by applicability to the relevant system; Article 9(3) limits the risks addressed. Article 11 permits simplified presentation, not omission of the substantive process. Read within the Act’s applicable high-risk scope, including Article 2(2), which limits the provisions applicable to Section B of Annex I products; no claim is made about excluded systems.

**Evidence necessity:** Article 11 does not specify the risk-management item or how the process runs; point 5 identifies the item but not its lifecycle properties; Article 9(2) supplies those properties without prescribing the Annex IV documentation. The Annex IV heading also identifies Article 11(1); the selected chain uses Article 11 to establish the explicit high-risk documentation duty.

**Historical AI B:** SUPPORTED; logical form conjunction; audited multi-hop True.

Article 11(1) mandates Annex IV elements in technical documentation, Annex IV point 5 requires a detailed description of the risk management system in accordance with Article 9, and Article 9(2) specifies that this system is a continuous iterative process throughout the entire lifecycle requiring regular systematic review and updating.

**Limits:** 

**Evidence necessity:** Article 11(1) links technical documentation to Annex IV without mentioning the risk management system; Annex IV, point 5 requires a detailed description of the risk management system in accordance with Article 9 without describing its iterative lifecycle nature; Article 9(2) defines the risk management system as a continuous iterative process throughout the entire lifecycle requiring regular systematic review and updating without referencing Article 11 technical documentation.

Structured differences: source_evidence

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_11_P1 [25,1162) — supports

```text
1.   The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service and shall be kept up-to date.
                        The technical documentation shall be drawn up in such a way as to demonstrate that the high-risk AI system complies with the requirements set out in this Section and to provide national competent authorities and notified bodies with the necessary information in a clear and comprehensive form to assess the compliance of the AI system with those requirements. It shall contain, at a minimum, the elements set out in Annex IV. SMEs, including start-ups, may provide the elements of the technical documentation specified in Annex IV in a simplified manner. To that end, the Commission shall establish a simplified technical documentation form targeted at the needs of small and microenterprises. Where an SME, including a start-up, opts to provide the information required in Annex IV in a simplified manner, it shall use the form referred to in this paragraph. Notified bodies shall accept the form for the purposes of the conformity assessment.
```

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ANNEX_IV_ITEM_5 [47,200) — supports

```text
5.
                     
                     
                        A detailed description of the risk management system in accordance with Article 9;
```

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_9_P2 [25,234) — supports

```text
2.   The risk management system shall be understood as a continuous iterative process planned and run throughout the entire lifecycle of a high-risk AI system, requiring regular systematic review and updating.
```

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_11_P1 [578,643) — supports

```text
It shall contain, at a minimum, the elements set out in Annex IV.
```

**Owner source inspection / final reference approval:** PENDING.

## CV-13

**Exact claim:** For high-risk AI systems referred to in points 2 to 8 of Annex III, the internal-control conformity assessment checks a quality management system that must include systems and procedures for record-keeping of all relevant documentation and information.

**Recommendation:** SUPPORTED — existing AI verdict agreement, not owner approval

Both qualify the audited path, but necessity of each provision still requires owner inspection.

**Historical AI A:** SUPPORTED; logical form conjunction; audited multi-hop True.

Article 43(2) selects Annex VI internal control for points 2–8 of Annex III; Annex VI point 2 requires the provider to verify Article 17 compliance; Article 17(1)(k) lists record-keeping systems and procedures for all relevant documentation and information.

**Limits:** This is the general Article 17 content requirement. Under Article 17(4), qualifying financial institutions can satisfy the obligation, including point (k), by compliance with applicable internal governance rules; Article 17(3) also permits sectoral integration. Article 43(6) allows future amendments, not incorporated here.

**Evidence necessity:** Article 43(2) alone does not specify the quality-management check; Annex VI point 2 alone does not establish the points 2–8 scope or the record-keeping element; Article 17(1)(k) alone establishes content but not the assessment or its scope.

**Historical AI B:** SUPPORTED; logical form conjunction; audited multi-hop True.

Article 43(2) requires providers of high-risk AI systems in Annex III points 2 to 8 to follow the Annex VI internal-control procedure; Annex VI point 2 requires verifying that the quality management system complies with Article 17; and Article 17(1)(k) mandates that the quality management system include systems and procedures for record-keeping of all relevant documentation and information.

**Limits:** Article 17(4) contains a financial-institution deeming provision for certain QMS elements, though Article 17(1)(k) sets the general requirement checked under Annex VI, point 2.

**Evidence necessity:** Article 43(2) assigns high-risk AI systems in Annex III points 2 to 8 to the Annex VI internal-control procedure without detailing Annex VI's checks; Annex VI, point 2 states that the provider verifies compliance of the quality management system with Article 17 without enumerating Article 17's elements; Article 17(1)(k) specifies systems and procedures for record-keeping of all relevant documentation and information without linking to Annex III points 2 to 8 or Annex VI.

Structured differences: source_evidence

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_43_P2 [25,273) — supports

```text
2.   For high-risk AI systems referred to in points 2 to 8 of Annex III, providers shall follow the conformity assessment procedure based on internal control as referred to in Annex VI, which does not provide for the involvement of a notified body.
```

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ANNEX_VI_ITEM_2 [16,178) — supports

```text
2.   
               
                  The provider verifies that the established quality management system is in compliance with the requirements of Article 17.
```

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_17_P1_POINT_K [71,267) — supports

```text
(k)
                                 
                                 
                                    systems and procedures for record-keeping of all relevant documentation and information;
```

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_17_P4 [25,591) — context

```text
4.   For providers that are financial institutions subject to requirements regarding their internal governance, arrangements or processes under Union financial services law, the obligation to put in place a quality management system, with the exception of paragraph 1, points (g), (h) and (i) of this Article, shall be deemed to be fulfilled by complying with the rules on internal governance arrangements or processes pursuant to the relevant Union financial services law. To that end, any harmonised standards referred to in Article 40 shall be taken into account.
```

**Owner source inspection / final reference approval:** PENDING.

## CV-15

**Exact claim:** For high-risk AI systems referred to in points 2 to 8 of Annex III, the conformity assessment without a notified body includes the provider examining the technical documentation to assess compliance with the relevant essential requirements in Chapter III, Section 2.

**Recommendation:** SUPPORTED — existing AI verdict agreement, not owner approval

Both qualify the audited path, but necessity of each provision still requires owner inspection.

**Historical AI A:** SUPPORTED; logical form conjunction; audited multi-hop True.

Article 43(2) requires Annex VI internal control without a notified body for the specified Annex III systems. Annex VI point 3 specifies provider examination of technical documentation to assess compliance with the relevant essential requirements in Chapter III, Section 2.

**Limits:** The claim is about the original text; Article 43(6) allows subsequent delegated changes. Annex VI point 3 is one component of the procedure, not its entirety.

**Evidence necessity:** Article 43(2) alone gives the procedure and absence of a notified body but not the particular examination; Annex VI point 3 alone gives the examination without establishing the points 2–8 scope or exclusion of notified-body involvement.

**Historical AI B:** SUPPORTED; logical form conjunction; audited multi-hop True.

Article 43(2) mandates the Annex VI internal-control conformity assessment procedure (without notified body involvement) for high-risk AI systems in Annex III points 2 to 8, and Annex VI point 3 specifies that under this procedure the provider examines the information contained in the technical documentation to assess compliance with the relevant essential requirements in Chapter III, Section 2.

**Limits:** 

**Evidence necessity:** Article 43(2) establishes that high-risk AI systems in Annex III points 2 to 8 follow the Annex VI internal-control procedure without notified body involvement, but does not state the examination step; Annex VI, point 3 specifies that the provider examines the information in the technical documentation to assess compliance with Chapter III, Section 2, but does not identify which Annex III systems use that procedure.

Structured differences: none

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_43_P2 [25,273) — supports

```text
2.   For high-risk AI systems referred to in points 2 to 8 of Annex III, providers shall follow the conformity assessment procedure based on internal control as referred to in Annex VI, which does not provide for the involvement of a notified body.
```

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ANNEX_VI_ITEM_3 [16,261) — supports

```text
3.   
               
                  The provider examines the information contained in the technical documentation in order to assess the compliance of the AI system with the relevant essential requirements set out in Chapter III, Section 2.
```

**Owner source inspection / final reference approval:** PENDING.

## CV-17

**Exact claim:** The Act specifies a universal minimum GPU clock speed of three gigahertz.

**Recommendation:** INSUFFICIENT_EVIDENCE — existing AI verdict agreement, not owner approval

Review source scope and exceptions. Shared AI agreement can be wrong; no automatic approval.

**Historical AI A:** INSUFFICIENT_EVIDENCE; logical form single; audited multi-hop False.

The eligible Articles 1–3, 6, 8–17, 43 and Annexes I, III, IV, VI and VII were searched for GPU, clock speed, gigahertz and related hardware/performance terms. Article 13(3)(e) requires resource information and Annex IV point 1(e) hardware description; neither states a universal three-gigahertz minimum or affirmatively rules it out.

**Limits:** The subset contains performance and hardware-related requirements, not a complete record of all possible technical standards. Absence of a frequency rule in the supplied text is not proof of its negation.

**Evidence necessity:** No eligible passage establishes either the claimed numerical threshold or a contrary threshold.

**Historical AI B:** INSUFFICIENT_EVIDENCE; logical form single; audited multi-hop False.

Searched all 347 eligible sections in the supplied frozen subset (Articles 1–3, 6, 8–17, 43 and Annexes I, III, IV, VI, VII); none mentions GPU clock speeds or a three-gigahertz hardware minimum, and the subset does not cover the full Regulation.

**Limits:** Absence of GPU clock-speed specifications in this 20-root frozen subset cannot establish a negative rule from failed search.

**Evidence necessity:** 

Structured differences: source_evidence

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_13_P3_POINT_E [71,443) — context

```text
(e)
                                 
                                 
                                    the computational and hardware resources needed, the expected lifetime of the high-risk AI system and any necessary maintenance and care measures, including their frequency, to ensure the proper functioning of that AI system, including as regards software updates;
```

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ANNEX_IV_ITEM_1_POINT_E [71,253) — context

```text
(e)
                                 
                                 
                                    the description of the hardware on which the AI system is intended to run;
```

**Owner source inspection / final reference approval:** PENDING.

## CV-18

**Exact claim:** The Act guarantees that every compliant AI company will earn a profit.

**Recommendation:** INSUFFICIENT_EVIDENCE — existing AI verdict agreement, not owner approval

Review source scope and exceptions. Shared AI agreement can be wrong; no automatic approval.

**Historical AI A:** INSUFFICIENT_EVIDENCE; logical form single; audited multi-hop False.

The eligible Articles 1–3, 6, 8–17, 43 and Annexes I, III, IV, VI and VII were searched for profit, financial return, commercial success, guarantee and related language. Article 1 describes objectives and innovation support, not a profit guarantee for compliant companies or an express denial of such a guarantee.

**Limits:** An innovation objective is neither a financial guarantee nor positive contrary evidence. The conclusion is limited to the supplied subset.

**Evidence necessity:** No eligible passage establishes the claimed guarantee or directly contradicts it in the same scope.

**Historical AI B:** INSUFFICIENT_EVIDENCE; logical form single; audited multi-hop False.

Searched all 347 eligible sections in the supplied frozen subset (Articles 1–3, 6, 8–17, 43 and Annexes I, III, IV, VI, VII); Article 1 sets out the subject matter (internal market functioning, trustworthy AI uptake, protection of health, safety, and fundamental rights, and innovation support) and contains no profit guarantee, while the subset does not cover the full Regulation.

**Limits:** Cannot infer a negative rule across the entire Act from the supplied 20-root frozen subset.

**Evidence necessity:** 

Structured differences: source_evidence

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_1_P1 [22,451) — context

```text
1.   The purpose of this Regulation is to improve the functioning of the internal market and promote the uptake of human-centric and trustworthy artificial intelligence (AI), while ensuring a high level of protection of health, safety, fundamental rights enshrined in the Charter, including democracy, the rule of law and environmental protection, against the harmful effects of AI systems in the Union and supporting innovation.
```

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_1_P2_POINT_G [65,249) — context

```text
(g)
                              
                              
                                 measures to support innovation, with a particular focus on SMEs, including start-ups.
```

**Owner source inspection / final reference approval:** PENDING.

## CV-19

**Exact claim:** The Act establishes the exact annual salary of all AI researchers.

**Recommendation:** INSUFFICIENT_EVIDENCE — existing AI verdict agreement, not owner approval

Review source scope and exceptions. Shared AI agreement can be wrong; no automatic approval.

**Historical AI A:** INSUFFICIENT_EVIDENCE; logical form single; audited multi-hop False.

The eligible Articles 1–3, 6, 8–17, 43 and Annexes I, III, IV, VI and VII were searched for salary, remuneration, pay and research-related language. Article 2(6) and (8) delimit research and development coverage but do not fix researchers’ annual salaries or state a contrary salary rule.

**Limits:** Research-activity exclusions do not themselves determine an individual’s salary. No external labour law or omitted provision was consulted.

**Evidence necessity:** No eligible passage establishes the claimed exact salary or a positive contrary salary provision.

**Historical AI B:** INSUFFICIENT_EVIDENCE; logical form single; audited multi-hop False.

Searched all 347 eligible sections in the supplied frozen subset (Articles 1–3, 6, 8–17, 43 and Annexes I, III, IV, VI, VII); none regulates or sets annual salaries for AI researchers, and the subset does not cover the full Regulation.

**Limits:** Absence of researcher salary rules in this 20-root frozen subset cannot establish a negative rule from failed search.

**Evidence necessity:** 

Structured differences: source_evidence

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_2_P6 [22,214) — context

```text
6.   This Regulation does not apply to AI systems or AI models, including their output, specifically developed and put into service for the sole purpose of scientific research and development.
```

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_2_P8 [22,352) — context

```text
8.   This Regulation does not apply to any research, testing or development activity regarding AI systems or AI models prior to their being placed on the market or put into service. Such activities shall be conducted in accordance with applicable Union law. Testing in real world conditions shall not be covered by that exclusion.
```

**Owner source inspection / final reference approval:** PENDING.

## CV-20

**Exact claim:** The Act mandates that all AI software must be written in the Rust language.

**Recommendation:** INSUFFICIENT_EVIDENCE — existing AI verdict agreement, not owner approval

Review source scope and exceptions. Shared AI agreement can be wrong; no automatic approval.

**Historical AI A:** INSUFFICIENT_EVIDENCE; logical form single; audited multi-hop False.

The eligible Articles 1–3, 6, 8–17, 43 and Annexes I, III, IV, VI and VII were searched for Rust, programming language, source code and software architecture. Annex IV points 1(c) and 2(c) require descriptions of software versions and architecture, not a specified implementation language. No affirmative language mandate or contrary language rule was established.

**Limits:** Article 2(12) expressly excludes some open-source AI systems, which qualifies the scope of any broad reading of “all AI software”; it does not expressly establish a language rule for software within scope. The claim is treated as a purported implementation-language rule, rather than as an explicit extraterritorial scope claim.

**Evidence necessity:** No eligible language-specific rule establishes support or contradiction; scope and documentation provisions alone do not establish such a rule.

**Historical AI B:** INSUFFICIENT_EVIDENCE; logical form single; audited multi-hop False.

Searched all 347 eligible sections in the supplied frozen subset (Articles 1–3, 6, 8–17, 43 and Annexes I, III, IV, VI, VII); none mandates any programming language or mentions Rust, and the subset does not cover the full Regulation.

**Limits:** Absence of programming-language mandates in this 20-root frozen subset cannot establish a negative rule from failed search.

**Evidence necessity:** 

Structured differences: source_evidence

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ANNEX_IV_ITEM_1_POINT_C [71,274) — context

```text
(c)
                                 
                                 
                                    the versions of relevant software or firmware, and any requirements related to version updates;
```

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ANNEX_IV_ITEM_2_POINT_C [71,417) — context

```text
(c)
                                 
                                 
                                    the description of the system architecture explaining how software components build on or feed into each other and integrate into the overall processing; the computational resources used to develop, train, test and validate the AI system;
```

**Original source:** EU_2024_1689_OJ_2024_07_12_EN:ART_2_P12 [22,252) — context

```text
12.   This Regulation does not apply to AI systems released under free and open-source licences, unless they are placed on the market or put into service as high-risk AI systems or as an AI system that falls under Article 5 or 50.
```

**Owner source inspection / final reference approval:** PENDING.
