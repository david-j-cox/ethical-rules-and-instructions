# TODO

## Before Data Collection

- [ ] **Generate Alembic migration**: No initial migration has been created yet. The app auto-creates tables on startup (fine for dev), but production needs a proper migration. Run: `cd backend && alembic revision --autogenerate -m "initial schema"` against a running Postgres.
- [ ] **Fix IFC comprehension check for counterbalancing**: Comprehension question 3 ("which option was recommended?") hard-codes `"Option A"` as the correct answer. When the counterbalanced instructed option is B, this will mark correct answers wrong. The comprehension check needs to be dynamic based on the participant's assignment, or the question should be reworded to be option-neutral.
- [ ] **Replace placeholder consent text**: Consent text contains `[Institution Name]` and `[researcher@institution.edu]` — fill in with actual IRB-approved text.
- [ ] **IRB review**: Confirm final consent language, study procedures, and data handling with IRB before launching.
- [ ] **Set production environment variables**: `SECRET_KEY`, `DATABASE_URL`, `CORS_ORIGINS` all need real values (see `docs/DEPLOYMENT.md`).
- [ ] **End-to-end pilot test**: Run the full flow (welcome → completion) in a staging environment with 2-3 test participants before going live.

## Infrastructure

- [ ] **Add authentication to admin/export endpoints**: Currently open — add API key or basic auth before deploying.
- [ ] **Set up CI/CD**: No GitHub Actions or similar pipeline exists yet. Consider: lint, type-check, pytest, build on push.
- [ ] **Docker Compose end-to-end test**: Verify the full `docker compose up` flow works cleanly on a fresh machine.
- [ ] **Vercel + Render deployment**: Follow `docs/DEPLOYMENT.md` to deploy — not yet done.

## Study Module Enhancements

- [ ] **Second study module**: The platform was designed for multiple studies. Only `demo_study` (placeholder) and `instruction_following_conflict_v1` exist so far.
- [ ] **IFC practice feedback is client-side random**: Practice trial feedback uses `Math.random()` instead of server-seeded RNG. Low priority since practice data isn't analyzed, but could be made deterministic for consistency.
- [ ] **Configurable comprehension retry limit**: The `comprehension_max_retries` field is in the study config metadata but not enforced in the frontend comprehension page.
- [ ] **Block break screen**: The IFC task transitions between blocks quickly. Consider adding a participant-paced "Take a break" screen between blocks.

## Analysis

- [ ] **Validate analysis pipeline with simulated data**: Run `simulate_ifc.py`, export CSVs, run `analyze_ifc.py`, and confirm outputs look correct.
- [ ] **Add Jupyter notebook option**: The analysis scripts are CLI-based. A notebook version may be more convenient for exploratory analysis.
