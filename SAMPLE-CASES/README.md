# Sample Cases — Reviewer Examples

## Example 1 — DRT Section 19 original application

> *"Draft a DRT original application under Section 19 RDDB Act for recovery of ₹[SUM-X] from [BORROWER] with default events documented and security interest enumerated."*

Tool sequence: get_agent_instructions() → list_case_types → create_case_folder("drt-original-application") → get_case_type_format("drt-original-application") → get_pleading_base → Reader/Format/Drafter (+ optional Verifier/Refiner/Overseer) with save_artifact → save_draft_as_docx

## Example 2 — NI Act 138 cheque-dishonour complaint

> *"Draft a complaint under Section 138 NI Act for dishonour of cheque No. [CHQ-N] dated [DATE] for ₹[SUM-Y] drawn by [DRAWER] with statutory notice served and 15-day window expired."*

Tool sequence: get_agent_instructions() → list_case_types → create_case_folder("ni-act-138-complaint") → get_case_type_format("ni-act-138-complaint") → get_pleading_base → Reader/Format/Drafter (+ optional Verifier/Refiner/Overseer) with save_artifact → save_draft_as_docx

## Example 3 — IBC Section 7 financial creditor application

> *"Draft an IBC Section 7 application as financial creditor against [CORPORATE-DEBTOR] for default of ₹[SUM-Z] under credit facilities sanctioned on [DATE], with Form 2 IRP consent and Section 2A BBEA statement of account."*

Tool sequence: get_agent_instructions() → list_case_types → create_case_folder("ibc-section-7-application") → get_case_type_format("ibc-section-7-application") → get_pleading_base → Reader/Format/Drafter (+ optional Verifier/Refiner/Overseer) with save_artifact → save_draft_as_docx

## Notes
- All placeholders. No real client data. `save_draft_as_docx` requires `pandoc`.

---

## Synthetic case folder for Anthropic reviewer

A fully-fictional, AAAK-pseudonymised case folder is bundled at:

`SAMPLE-CASES/synthetic-ni-act-138-cheque-dishonour/`

It contains 3 source documents (.docx) plus a `case-facts-background.md` narrative.

**To exercise the pipeline end-to-end**, point `read_case_folder(path)` at this folder and follow the orchestration script returned by `get_agent_instructions()`. The Reader stage will extract facts, the Format stage will load the case-type SKILL.md template, and the remaining four agents (Drafter → Verifier → Refiner → Overseer) will produce `final-draft.docx`.

All identifiers in the bundled documents are fictional `[Placeholder]` labels. Note that this connector does not run an automatic pseudonymisation gateway or local re-substitution: case documents loaded into the pipeline are sent to the AI model you use (Claude or Gemini), which sees real names, numbers, and figures, and `[Placeholder]` labels in `case-facts.md` are a drafting aid, not a privacy control. If confidentiality requires it, remove or mask real client identifiers before loading documents (the separate `pseudonymisation-gateway` repository can be used by hand as an optional manual step).

