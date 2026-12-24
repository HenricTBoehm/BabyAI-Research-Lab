# ECA-01 — PRQ-05 Seed Freeze v2

2026-12-24 · **FROZEN — seed design only. No pilot authorization.**

## Owner decision

> Ich bestätige, dass keine weiteren undokumentierten ECA-01-Seeds bekannt sind, genehmige das Versuchsdesign mit 160 Läufen und gebe PRQ-05 – Seed Freeze v2 verbindlich frei. Keine Pilotfreigabe. htb

This records the explicit owner statement received in the conversation. It is not a digital signature or independently authenticated custody attestation.

## Bound source and evidence

- Main baseline `e93d9851edda924fbd354b4a060b033a02abfa7b`, tree `b93272e19d8d614fa9e6513e5b14dfa94aa9628e`; main CI [51540197366](https://github.com/HenricTBoehm/BabyAI-Research-Lab/actions/runs/51540197366): success.
- Machine-readable [freeze record](ECA-01-PRQ-05-Seed-Freeze-v2.json) identifies each approved artifact by Git blob and raw SHA-256, with separate canonical roster/inventory/exclusion digests.
- Recomputed prospective pilot and development CSVs exactly match the checked-in files. Historical inventory reproduces exactly. Namespace checks: 80 distinct seeds in each registered domain, 103 reserved historical values; all three v2 intersections empty. Owner states no further undocumented seeds known. Additional exclusion entries: none.
- Approved design: 20 paired replicates per fixture/arm, two fixtures, four arms, 160 assignments of 2,000 interactions, 320,000 planned interactions. No pilot started by this record.

## Disposition

**PRQ-05 PASS / SEED FREEZE v2 FROZEN.** The previous candidate filenames and bytes are preserved, now bound by this approval record; no silent renaming, reseeding, or migration. The approved historical inventory is complete to the owner's current knowledge, not a proof of unknown external experiment absence. A later discovery or proposed design change requires explicit new review and a new prospective freeze, retaining the present record.

The full operational plan (including custodian, exact runtime and prospective analysis contract) is not yet enrolled or authorized. PRQ-07 independent operative custody, PRQ-08 resource qualification, PRQ-09 final scientific approval and PRQ-10 execution authorization remain separate. Existing pilot HOLD and technical-only guard are unchanged. No scientific effectiveness claim.
