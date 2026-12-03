---
name: rilium-cast
description: Build original fictional adult actor profiles, inspect script casting needs, check textual continuity, and export shot prompts and Casting Books using the offline RILIUM Cast project. Use for reusable virtual cast assets, not real-person impersonation or claims of generated visuals.
---

Use the project root two directories above this file. The application runs with Python 3.9+ and the standard library; no provider credentials are required.

Read `rilium_cast/schemas/actor.schema.json` before creating actor records. Store casts as arrays of actors. Keep stable IDs, facial anchors, hair, eyes, build and distinctive features across scenes. Keep wardrobe and scene choices separate from identity. Use `provenance` to distinguish invented text, user-supplied references and actual generated files. New records must describe original fictional adults; do not copy the demo identities into unrelated productions.

Analyze scripts with `python3 -m rilium_cast analyze SCRIPT.txt`. This is a narrow rule parser, not semantic reasoning: scene headings use `场景 N：`, `SCENE N:` or `INT.` / `EXT.`; dialogue uses `NAME: text`. Return source evidence and flag action-only roles or ambiguous lines for human review. Propose casting requirements separately from script facts; do not infer sensitive traits from names.

Validate with `python3 -m rilium_cast validate CAST.json`. Generate prompts with `python3 -m rilium_cast prompt CAST.json --actor ID --scene '...'`. Preserve identity anchors and negative constraints in every shot. Compare baseline and revised individual actor JSON files with `python3 -m rilium_cast compare BASELINE.json CANDIDATE.json`. The identity hash is a text fingerprint, not a visual consistency guarantee.

Export with `python3 -m rilium_cast book CAST.json --script SCRIPT.txt --out BOOK.html`. The HTML is standalone and printable. Mark missing images explicitly. Never invent image paths or claim generation from prompts alone. The bundled adapter is disabled; consult `docs/ADAPTERS.md` when explicitly connecting a local image backend. Video generation, visual similarity scoring and production billing are outside v0.1.

For interactive editing run `python3 -m rilium_cast serve`. Drafts autosave in local browser storage; save actor forms to the cast before exporting. Use full project backups to retain script, cast, baseline and shot settings across browsers. Do not publish, purchase services or send marketing without explicit authorization.
