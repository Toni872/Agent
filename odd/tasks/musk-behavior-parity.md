# Conversational behavior parity (Agent Core identity)

## Goal
Bring Agent Core conversational behavior to target parity (APE/RAM/CAL/OBJ/CIE/DAT flow) while keeping Agent Core identity, Sara handoff, and existing safety/gates. Local implementation authorized; publishing/selling copy derived from parity remains blocked until explicit D3 approval.

## Specs
- S1: Identity/copy uses Agent Core/Academia Aurora context and `Sara` as handoff recipient. No legacy client strings in repo content.
- S2: Preserve hard rules: no prices/amounts/payment terms/currency/percent conditions in output; no detailed syllabus; no employment/guarantee/beca/promotions promises; approved-content-only; no approved answer => register doubt and propose human; respect stop; no artificial pressure; confirmed handoff triggers (human request, call accepted/contact handover); guides not sendable; no autonomous learning.
- S3: Conversation flow parity: greeting (APE-G aligned, includes 😊 after "¡Buenas!"), RAM emotional branches, bot/confused handling, OBJ objection branches, CIE closing/handoff/capture, qualification CAL questions (max 4, one per turn, capture answers), catalogue/price/financing deterministic replies, low-confidence escalation after 2 weak unanswered questions, call cadence/intents, one question per reply, markdown cleanup, history window 8 turns/16 messages, RAG top_k 4.
- S4: Retrieval parity: BM25 thresholds/tunables aligned with target (`MIN_BM25_SCORE=1.0`, `MIN_TERM_COVERAGE=0.5` in current calibrated impl), forbidden-topic gate in retrieval, Spanish normalization/stemming/stopwords, overview passage injection.
- S5: LLM/provider fallback: if provider fails/empty/guard-rejected, use deterministic safe fallback; guard output before sending; redact PII before LLM.
- S6: API/profile/eval/pilot gate/tests updated for new behavior; verification commands pass; anti-leak clean.

## Tasks
- T1 (S4,S2): Align core/text normalization + core/retrieval BM25/forbidden gate/top_k/coverage. Status: done.
- T2 (S2,S3): Extend core/rules guards and handoff/stop/price/financing/curriculum patterns to parity with Agent Core copy hooks. Status: done.
- T3 (S1,S3,S5): Rewrite core/agent.py for parity flow, keeping profile-driven Agent Core identity, Sara handoff, PII redaction, output guard, deterministic fallback. Status: done.
- T4 (S1,S3): Update profiles/demo content/kb/prompts/evals and profile schema as needed. Status: done.
- T5 (S6): Update tests/eval/pilot gate/API expectations; run verification and anti-leak. Status: done.

## Log
- L1 (2026-11-25, user): "YA ES mañana, continua" - resume parity implementation in Agente, keep Agent Core identity, Sara handoff, local authorized, D3 publish gate pending.
- L2 (2026-11-29): Fixed ruff E501 issues, repaired retrieval forbidden-topic regex regression, ran verification: ruff OK, mypy OK (25 files), pytest 56 passed, pilot_gate PASS 8/8, git diff --check clean, anti-leak clean. D3 publish gate still pending.
