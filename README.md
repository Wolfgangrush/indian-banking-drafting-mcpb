<div align="center">

<img src="docs/banner.png" width="820"/>

**Local-first drafting connector for Indian Banking forums — DRT, DRAT, NCLT and Civil Court.**

Visit the live site: [wolfgangrush.github.io](https://wolfgangrush.github.io)

</div>

<div align="center">

![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)
![Pipeline](https://img.shields.io/badge/pipeline-6%20agents-blue.svg)
![Forums](https://img.shields.io/badge/forums-DRT%20·%20DRAT%20·%20NCLT%20·%20Civil-orange.svg)
![Local-first](https://img.shields.io/badge/local--first-yes-success.svg)

</div>


# wolfgang_rush — Indian Banking & DRT Drafting

**MCPB Desktop Extension** for banking + DRT + SARFAESI + NI Act 138 + IBC drafting work.

> *Also available as a Claude Code Plugin:* *[github.com/Wolfgangrush/indian-banking-drafting-litigation](https://github.com/Wolfgangrush/indian-banking-drafting-litigation)*

## Case types (10)

- `drt-original-application` — DRT Section 19 RDDB
- `drat-appeal` — DRAT Section 20 RDDB
- `sarfaesi-13-2-notice` — SARFAESI Section 13(2)
- `sarfaesi-14-cmm-dm-application` — SARFAESI Section 14
- `sarfaesi-17-securitisation-application` — SARFAESI Section 17
- `ni-act-138-complaint` — NI Act Section 138
- `ni-act-138-reply-notice` — Reply to statutory notice
- `ibc-section-7-application` — IBC Section 7 financial creditor
- `ibc-section-95-application` — IBC Section 95 personal guarantor
- `civil-recovery-suit` — CPC + NI Act recovery suit

## Install

Claude Desktop App → **Settings → Extensions → Install Extension** → `wolfgang-indian-banking-drafting.mcpb` → Enable

## System requirements

Claude Desktop App ≥ 0.10.0 · Python ≥ 3.10 (with `mcp[cli]` and `python-docx` via `uv`) · `pandoc` · `pdftotext` (optional)

## Privacy

Zero data collection by the publisher. Case documents you load are sent to the AI model you use (Claude or Gemini), which sees real names, numbers, and figures. **<https://wolfgangrush.github.io/privacy/>**


## Architecture · how the six agents work

This connector runs a strict six-agent pipeline locally on your machine:

| Agent | What it does | Output |
|---|---|---|
| **Reader** | Reads every input document. Extracts structured facts with per-document audit log. Optional user-supplied statute PDFs in `laws/` are checked if present (does not halt if absent). | `case-facts.md` + `case-facts.docx` |
| **Format** | Loads the case-type-specific skill + bench/state/forum-config + pleading base. Maps Reader's facts into the format placeholders. | `format-shell.md` + `format-shell.docx` |
| **Drafter** | Writes the first complete draft — Cause Title, Statutory Opening, Synopsis, Statement of Facts, Grounds, Prayer, Verification, Counsel Block, Index, Annexure List. | `draft-v1.md` + `draft-v1.docx` |
| **Verifier** | Anti-hallucination firewall. Compares draft-v1 against case-facts.md fact-by-fact. Flags hallucinated dates, fabricated citations, unsupported assertions, orphan annexure markers, missing factual basis. | `verification-report.md` + `verification-report.docx` |
| **Refiner** | Applies every Verifier flag. Polishes language to formal Indian pleading register. Enforces Registry formatting. Strips AI-style markers. | `draft-v2.md` + `draft-v2.docx` |
| **Overseer** | Reads draft-v2 with opposing-counsel lens. Finds weak prayers, contradictory facts, attackable defects, missing limbs of argument. Suggests hardening. | `opposing-notes.md` + `final-draft.docx` |

The pipeline is **forced by the connector itself** — the `get_agent_instructions()` tool is the mandatory first call when you ask for a draft and returns an 11-step orchestration script that names every agent's tool call. The Drafter cannot legitimately produce final output without the Reader having saved `case-facts.md` first. The `save_artifact` tool's allow-list rejects standalone python-docx or JavaScript generator scripts.

→ **Full pipeline architecture: [wolfgangrush.github.io/mcpb/agents/](https://wolfgangrush.github.io/mcpb/agents/)**

## 🔒 Confidentiality & placeholder labels (not a privacy control)

The connector does **not** run a pseudonymisation gateway, a three-layer privacy firewall, or local re-substitution inside `save_draft_as_docx`:

- **Case documents you load are sent to the AI model you use (Claude or Gemini)**, and the model sees real names, numbers, and figures present in those files.
- **The `[Placeholder]` labels in `case-facts.md` are a drafting aid, NOT a privacy control.** Any mapping or real-value notes in `case-facts.md` are readable by downstream agents and the AI model.
- **Mask identifiers beforehand if confidentiality requires it.** Remove or mask client identifiers before loading documents into your case folder; the separate `pseudonymisation-gateway` repository can be used by hand for that as an optional manual step.

## ⚖️ DPDP Act 2023 — what this means for you

**Publisher position.** wolfgang_rush, in its capacity as software publisher, is **neither a Data Fiduciary nor a Data Processor** under the DPDP Act 2023 in respect of this connector. The connector MCP server runs locally on your machine; there is no wolfgang_rush server, no telemetry, and no API endpoint that the publisher controls. Section 2(i) requires "determining purpose and means of processing" — wolfgang_rush determines neither.

**User position.** You — the advocate using this connector — are the **Data Fiduciary** for your own client's personal data. This was true before installing the connector and remains true after. Your obligations under Sections 4, 5, 6, 8, 9, 11, 13 of the DPDP Act 2023 continue independent of this connector.

**What the connector does and does not do.** The MCP server executes file reads and `.docx` rendering locally without sending telemetry to the publisher, and the Reader's per-document audit log supports data accuracy (Section 8(8)). However, **case documents you load are sent to the AI model you use (Claude or Gemini), which sees real names, numbers, and figures**; the connector does not provide an automatic pseudonymisation gateway, and `[Placeholder]` labels in `case-facts.md` are a drafting aid, not a privacy control. If confidentiality requires it, remove or mask client identifiers before loading documents (the separate `pseudonymisation-gateway` repository can be used by hand as an optional manual step). This connector does not, by itself, satisfy any DPDP notice / consent / grievance-redressal obligation, and does not govern the AI model provider's processing — that is governed by your AI provider's own terms.

→ **Full DPDP applicability analysis: [wolfgangrush.github.io/mcpb/dpdp/](https://wolfgangrush.github.io/mcpb/dpdp/)**

## Multilingual install guides

[हिन्दी](https://wolfgangrush.github.io/mcpb/hi/) · [मराठी](https://wolfgangrush.github.io/mcpb/mr/) · [தமிழ்](https://wolfgangrush.github.io/mcpb/ta/) · [తెలుగు](https://wolfgangrush.github.io/mcpb/te/) · [বাংলা](https://wolfgangrush.github.io/mcpb/bn/) · [ગુજરાતી](https://wolfgangrush.github.io/mcpb/gu/) · [ಕನ್ನಡ](https://wolfgangrush.github.io/mcpb/kn/) · [ਪੰਜਾਬੀ](https://wolfgangrush.github.io/mcpb/pa/) · [മലയാളം](https://wolfgangrush.github.io/mcpb/ml/) · [اردو](https://wolfgangrush.github.io/mcpb/ur/)

## ⚠️ AI verification disclaimer · 🔒 Confidentiality notice

> **⚠️ AI can make mistakes — please verify the information before filing.**
> Every draft produced by this connector is a STARTING POINT. The Verifier
> agent runs an anti-hallucination firewall and the Overseer agent runs an
> opposing-counsel review, but neither replaces an advocate's independent
> verification of statutory references, citation accuracy, factual fidelity,
> and Registry-formatting compliance with the user's High Court / forum.
> The advocate filing the pleading remains responsible for the contents.
>
> **🔒 Confidentiality notice.** Case documents you load are sent to the AI
> model you use (Claude or Gemini), and the model sees real names, numbers,
> and figures. The `[Placeholder]` labels in `case-facts.md` are a drafting
> aid, NOT a privacy control, and no automatic pseudonymisation or local
> re-substitution runs inside the connector. If confidentiality requires it,
> remove or mask client identifiers before loading documents (the separate
> `pseudonymisation-gateway` repository can be used by hand as an optional
> manual step).

## Examples

Three example prompts that demonstrate core functionality. Full prompt text with expected tool sequence is in `SAMPLE-CASES/README.md`.

- *"Draft a SARFAESI Section 13(2) demand notice for a non-performing asset."*
- *"Draft a SARFAESI Section 14 application before the CMM / DM for assistance in taking physical possession of a secured asset."*
- *"Draft an application before the Debts Recovery Tribunal under Section 17 of the SARFAESI Act."*

See `SAMPLE-CASES/README.md` for the full prompt text and the expected tool-call sequence the Anthropic reviewer can use to exercise the pipeline end-to-end.

## License

MIT. **Publisher:** wolfgang_rush · wolfgangrush@gmail.com · <https://github.com/Wolfgangrush/indian-banking-drafting-mcpb>
