# Ready-to-use coding-agent prompt

```text
Build a production-ready MCP server in Python using FastMCP 3.2 for an insurance recommendation assistant.

Goal:
Create multiple MCP tools that improve UX and inclusion for insurance customers. The system must recommend insurance contract types, present them in a horizontal scrollable card UI, generate structured contract JSON from user-provided data, detect missing or invalid inputs, support electronic signature with explicit user consent, require human approval before policy activation, and persist the final JSON to a database.

Assumptions:
- Python 3.11+
- FastMCP 3.2
- Pydantic v2
- SQLite for local development; make DB adapter swappable to Postgres/SQL Server
- "Prefab integration" means the tools should return UI payloads that can be rendered as polished card-based components by a host frontend. If the exact Prefab SDK is unavailable, define a stable adapter interface and JSON schema for carousel cards, form sections, badges, and action buttons.

Requirements:
1. MCP tools:
   - recommend_contracts(profile)
   - validate_profile(profile, selected_contract?)
   - generate_contract_draft(selected_contract, profile)
   - request_missing_fields(profile, selected_contract)
   - submit_signature_for_approval(draft, signer_name, user_approved)
   - approve_and_persist_contract(draft, human_approved)
2. Recommendation UX:
   - Return a horizontal carousel / swipeable UI payload
   - Each card shows insurance type, price range, deductible, coverage highlights, key exclusions, and CTA buttons
   - Optimize for accessibility: high-contrast metadata, clear labels, keyboard-friendly action IDs, concise card text, and screen-reader-friendly fields in the payload
3. Validation / inclusion:
   - Never invent missing data
   - If data is missing, return a structured list of missing fields and a friendly explanation asking the user to provide them
   - If data is invalid, return specific errors. Example: if age < 18, explain the user cannot legally sign the contract
   - Design validations to support users with low literacy: plain-language messages and short field descriptions
4. Contract generation:
   - Produce structured JSON only from known facts
   - Keep empty / unknown values absent from output instead of hallucinating them
   - Include policy section, applicant section, pricing section, notices, and missing_fields
5. Signature + approval:
   - Require explicit electronic-signature confirmation from the user
   - Move the contract to PENDING_HUMAN_APPROVAL
   - Only after human approval, persist final JSON to DB
6. Database:
   - Store contract_type, status, payload_json, created_at, and ID
   - Add repository pattern so storage can be swapped later
7. Architecture:
   - Separate files for models, recommendation engine, workflow/orchestration, DB access, and server registration
   - Add tests for age validation, recommendation ranking, and missing-field behavior
8. Non-functional requirements:
   - Clean code, typed functions, docstrings, deterministic validators, no hidden global state except DB initialization
   - Error responses must be structured and user-safe
   - Keep business rules configurable

Deliverables:
- Full project structure
- pyproject.toml
- README with run instructions
- app/server.py, app/models.py, app/engine.py, app/workflow.py, app/db.py
- tests/
- Example MCP requests and responses

Acceptance criteria:
- A profile with vehicle_owner=true ranks auto insurance higher than unrelated products
- Age under 18 returns legal-signing validation error
- Missing fields remain missing and are never fabricated in the JSON draft
- Approved signed contracts are inserted into the database
- UI payload is a carousel schema that can be rendered by a frontend or prefab adapter
```
