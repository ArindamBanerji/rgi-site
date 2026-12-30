# Trmeric Demo Diagnostic v1

Date: 2026-12-30
Repository: `rgi-site`
Demo path: `trmeric/`
Scope: diagnostic only; no demo code was changed.

## Current state summary

The deployed artifact is a Vite/React single-page application at `/trmeric/`:

- `trmeric/index.html` is a 671-byte shell titled `Trmeric · Portfolio intelligence`.
- `trmeric/assets/index-B4B9lBgQ.js` is the 373 KB application bundle.
- `trmeric/assets/charts-EWXaBtVK.js` is the 407 KB charting bundle.
- `trmeric/assets/react-runtime-C0zrqxqV.js` is the 143 KB React runtime.
- `trmeric/assets/index-BqC0EnS9.css` is the 14 KB stylesheet.
- Two DM Sans variable-font assets are bundled locally.

The application is replay-first. With no query-string mode, it uses the bundled synthetic dataset and replay functions. `?mode=live` enables requests to the same-origin adapter at `/trmeric/api`; the bundle does not contain a backend implementation. If the live adapter is unavailable, scoring falls back to the bundled replay and the UI displays that it is showing the replay. The adapter methods referenced by the bundle are `health`, `enterprises`, `experiments/summary`, `enterprises/{enterprise}/initiatives`, `score`, `verify`, `factor-importance/{enterprise}`, `propagation/simulate`, and `transfer/comparison`.

The bundled data contains 350 initiatives across `NovaTech`, `GreenScale`, and `FieldForce`, with four categories (`tech_modernization`, `compliance`, `field_ops`, and `vendor_eval`) and six normalized factors: strategic alignment, projected ROI, resource availability, technical risk, dependency complexity, and sponsor engagement. The footer explicitly labels the data as a “Synthetic enterprise portfolio.”

There is no `docs/session_state.md` in this `rgi-site` checkout, so no session-state append was made.

## Screen-by-screen inventory

### 1. Portfolio dashboard (`#dashboard`)

- Header branding: Trmeric / “Transformation intelligence.”
- Portfolio accuracy hero with a learning curve comparing `Learning policy` and `Frozen policy`.
- Accuracy is described as held-out accuracy after training decisions, averaged across seeds.
- Three enterprise cards: NovaTech, GreenScale, and FieldForce.
- Each card shows initiative count, held-out accuracy, conservation-gate open/closed counts, top factor, and a Tango preview with confidence and a gate badge.
- Clicking an enterprise card opens Live scoring for that enterprise.
- Current replay values are approximately 79.7%, 80.5%, and 82.2% accuracy, with 120, 115, and 115 initiatives respectively.

### 2. Live scoring (`#scoring`)

- Loads up to 150 initiatives for the selected enterprise.
- Lets the user select an initiative and adjust six factor sliders.
- Shows the initiative category and a narrative brief.
- `Score initiative` returns an action, confidence, action probabilities, mode, and receipt ID.
- The available actions vary by category; examples include approve/defer/redirect/kill, prioritize/escalate/restructure/defer, dispatch/escalate/reassign/defer, and select/shortlist/renegotiate/reject.
- The user selects an executed action and clicks `Verify outcome`.
- Replay verification simulates a local centroid shift and shows before/after factor bars; live verification sends the receipt and executed action to the adapter.
- The last five scored initiatives are retained in the current React session.

### 3. Factor discovery (`#discovery`)

- Displays a ranking panel for each enterprise.
- Shows the leading factor and variance-based factor bars.
- Calls `factor-importance/{enterprise}` for the selected enterprise and otherwise uses summary data.
- The copy says the same six factors can produce different hierarchies from each enterprise’s verified outcomes.

### 4. Cross-initiative propagation (`#propagation`)

- Shows a dependency graph with source, direct dependency, indirect dependency, and independent-control columns.
- The scenario is explicitly a simulated SAP migration delay.
- `Stall SAP Migration` activates the simulation, updates affected nodes and downstream actions, and surfaces changed category gates.
- A table compares before/after actions for affected initiatives.
- The interaction has a reset path and a retry path for adapter errors.

### 5. Evidence FAQ (`#evidence`)

Five expandable evidence sections answer:

1. Does it improve portfolio accuracy?
2. How does it discover what matters?
3. What happens when strategy changes?
4. How do dependencies propagate?
5. Can we reuse another division’s learning?

The sections include learning curves, factor rankings, rolling accuracy around a break, a propagation result, and a cold/NovaTech/blended/JM transfer comparison. Each section offers a downloadable JSON evidence payload. The screen also shows illustrative pilot pricing of `$0.02` per scored decision, explicitly qualified as illustrative terms.

## Interactions and runtime behavior

- Hash navigation selects the five screens.
- The enterprise selector persists the selected enterprise in `localStorage` under `trmeric.enterprise`.
- The mode badge switches between replay and live via `?mode=live` / `?mode=replay`.
- Default mode is replay; it is therefore usable without a backend.
- Initial loading calls health, enterprise, and experiment-summary paths, then screen-specific paths as needed.
- Errors have visible messages and retry controls in the loading state and relevant screens.
- Scoring and verification are interactive in both replay and live modes, but replay verification is a simulation rather than a production write.
- Charts are rendered through the bundled charting library and use accessible `role="img"` labels for the learning curve and dependency graph.

## Market-fit assessment

The demo aligns well with the decision-quality portion of Trmeric’s positioning: an enterprise transformation portfolio, initiative prioritization, risk signals, dependency propagation, evidence, and institutional learning. The SAP migration, cloud infrastructure, master-data, API gateway, network segmentation, identity-platform, audit, permit, and dispatch examples are credible transformation-program examples.

However, the current demo should be described as a focused “portfolio decision intelligence” proof, not as a full Trmeric product representation. Trmeric’s current public positioning describes a broader system connecting strategy, execution, and measurable outcomes, with Tango coordinating specialist agents across planning, mobilization, execution, governance, reporting, and value measurement. Its public platform description also calls out resources, budgets, decisions, outcomes, skills-based staffing, integrations, and baseline-to-realized-value tracking. Sources: [Trmeric’s platform page](https://trmeric.com/platform/), [Trmeric home page](https://trmeric.com/), and [the $6.5M funding announcement](https://trmeric.com/blog/trmeric-raises-6-5-million-led-by-hitachi-ventures-as-agentic-platform-powers-1-billion-in-enterprise-transformation/).

### What is realistic now

- Portfolio intake and prioritization: represented by the initiative cards, factor scoring, and category-specific actions.
- Transformation risk and governance: represented by technical risk, dependency complexity, conservation gates, and the stalled-regime simulation.
- Cross-initiative dependency reasoning: represented directly by the propagation graph.
- Institutional learning: represented by the learning curve, factor discovery, verification, and transfer comparison.
- CIO/PMO decision support: represented by the dashboard, evidence FAQ, held-out accuracy, and downloadable evidence.

### What is absent or underrepresented

- Technology spend and budget-versus-actuals: there is a projected ROI factor, but no budget, actual spend, forecast, cost center, or savings view.
- Provider/vendor lifecycle: `vendor_eval` exists as a category, but there is no provider directory, evaluation history, contract, renewal, sourcing, or partner comparison screen.
- Resource/capacity management: `resource_availability` is only a scalar factor; there is no skills inventory, capacity plan, staffing recommendation, or mobilization workflow.
- Intake and guided planning: the user can score an existing initiative, but cannot submit a request, clarify scope, draft a business case, or create a roadmap.
- Execution assurance: there are no milestones, owners, status updates, Jira/Azure DevOps/SAP/Microsoft Project signals, or work-back actions.
- Value realization: held-out accuracy is model evidence, not business outcome tracking. There is no baseline, benefit owner, realized value, time-to-value, or board-ready ROI reconciliation.
- Tango as a copilot: the UI shows a static “Tango preview” confidence panel, but no conversational copilot or agent orchestration experience.
- Persona views: there is one generic portfolio screen rather than distinct CIO, PMO, project, resource, solution-owner, or business-sponsor workflows.

### Plausibility and qualification issues

- The synthetic counts and accuracy figures are internally coherent for a demo, but they should remain labeled synthetic/replay. They are not evidence of Trmeric customer performance.
- The three enterprise names, initiative IDs, locations, and EX-series evidence labels read like realistic fixtures, but they are not attributed to real Trmeric customers in the bundle.
- The replay fallback is useful for demos but can make a disconnected page look operational. The mode badge and explicit replay wording should remain prominent.
- The `JM decision intelligence` footer and “JM hosted” comparison arm make the RGI/Judgment Memory contribution visible, but the relationship to Trmeric’s own product should be explained as an integration or evaluation layer rather than implying that the demo is Trmeric’s production application.
- The `color-scheme: light dark` root declaration and `@media(prefers-color-scheme:dark)` block remain in `trmeric/assets/index-BqC0EnS9.css`. This conflicts with the standing light-only rule and is the clearest current implementation gap.

## Gap analysis and prioritized update plan

### P1 — broken, misleading, or release-critical

1. **Remove dark-mode behavior.** Rebuild the SPA with light-only CSS: change the root color scheme, remove the dark media-token override, and check charts, badges, focus states, and the graph on a dark-system browser setting. This is a standing requirement, not a product feature request.
2. **Make replay/live state impossible to misread.** Add a short persistent explanation near the mode badge: replay uses bundled synthetic data; live requires the adapter. In live mode, show the adapter health timestamp and backend connection state.
3. **Qualify evidence labels.** Keep “held-out,” “EX-1,” and “averaged across seeds” only if the underlying methodology is available to the viewer. Add a visible “synthetic demonstration” qualifier on dashboard and evidence screens, not only in the footer.
4. **Separate product claims from RGI evaluation claims.** Rename or footnote `JM hosted` and “Learning policy” where needed so users understand which behavior is the demo’s decision-learning layer and which behavior represents Trmeric’s transformation workflow.
5. **Verify live adapter parity.** Exercise each referenced `/trmeric/api` endpoint against the deployed adapter. The current bundle has a graceful replay fallback, but a stale or missing adapter can silently reduce the demo to replay.

### P2 — missing Trmeric-relevant scenarios

1. **Spend intelligence and investment reallocation.** Add budget, forecast, actuals, variance, cost-to-value, and a “redirect funding” decision with verification and evidence.
2. **Resource mobilization.** Add skills, capacity, availability, and staffing constraints to a scenario where Tango recommends who to mobilize and a human confirms the assignment.
3. **Provider/partner evaluation and renewal.** Turn `vendor_eval` into a concrete workflow: compare providers, assess delivery/risk/fit, decide renew/renegotiate/replace, and preserve evidence for the next sourcing decision.
4. **Transformation intake to plan.** Add a request flow that turns a business need into a scoped initiative, estimated ROI, milestones, dependencies, and approval recommendation.
5. **Value realization and governance.** Add baseline versus realized benefit, time-to-value, owner, status evidence, and a board/steering-committee view that connects initiative decisions to outcomes.

### P3 — polish and developer/demo quality

1. Add a clear landing state with “Start with Portfolio dashboard,” “Try Live scoring,” and a short replay/live explanation.
2. Add a scenario picker or deep links for the strongest stories: SAP migration, cloud rollout, provider renewal, and spend reallocation.
3. Show the factor definitions in plain business language rather than only snake-case labels converted to title case.
4. Add a small methodology drawer explaining synthetic data, seed count, held-out evaluation, replay semantics, and the meaning of conservation gates.
5. Add copy/export for the score receipt, verification result, and evidence JSON.
6. Add mobile verification for the six-factor grid, dependency graph scroll region, tables, and chart legends.
7. Add a production build manifest or source/version stamp so a screenshot can identify the exact demo bundle.

## Recommended new scenarios

### 1. Investment committee: redirect funding from a low-return initiative

**Trmeric fit:** Portfolio intelligence, budget allocation, ROI, and business alignment.
**Flow:** Import a request with annual budget, expected benefit, strategic alignment, technical risk, and dependency cost. Tango recommends approve, defer, redirect, or stop. A portfolio leader verifies the decision after the steering meeting. The dashboard shows budget released, replacement initiative, and evidence used.
**RGI layer:** Learn which factor combinations predict a verified funding decision; gate updates until sufficient verified outcomes exist.

### 2. Resource mobilization: staff a critical transformation wave

**Trmeric fit:** Resource management and mobilization.
**Flow:** A migration wave has a deadline and skill requirements. The demo shows available people, prior experience, capacity, and conflicts. Tango recommends a staffing plan; a delivery leader verifies the assignment or corrects it.
**RGI layer:** Learn from accepted/rejected staffing recommendations while keeping the human approval step explicit.

### 3. Provider renewal: renew, renegotiate, or replace

**Trmeric fit:** Provider ecosystem, partner management, and tech-spend decisions.
**Flow:** Compare three providers on delivery quality, price, security risk, implementation fit, and time to value. Recommend renew, renegotiate, or replace. After the next quarter’s outcome is observed, verify whether the provider decision worked.
**RGI layer:** Entity/provider memory should show what was learned from prior engagements without presenting synthetic history as live customer history.

### 4. Transformation intake: turn a business request into an execution-ready plan

**Trmeric fit:** Business engagement, intake, scope, planning, and roadmap creation.
**Flow:** A business sponsor submits a request. Tango asks clarifying questions, proposes scope, estimates ROI, identifies dependencies, and produces an approval-ready initiative. A PMO lead verifies the resulting scope and action.
**RGI layer:** Learn which intake signals predict a plan that survives approval and reaches execution.

### 5. Benefits realization: prove whether an initiative returned value

**Trmeric fit:** Baseline, realized value, time to value, and board reporting.
**Flow:** Show baseline cost/benefit, expected milestone dates, actual signals, realized benefit, and variance. The system recommends continue, intervene, re-scope, or stop. A benefit owner verifies the measured outcome.
**RGI layer:** Connect verified outcome evidence to future portfolio decisions while clearly separating model accuracy from business ROI.

## Recommended update sequence

1. Fix light-only theme and replay/live labeling.
2. Add one end-to-end spend/provider scenario, because it addresses the largest visible gap between the current artifact and Trmeric’s transformation platform story.
3. Add resource mobilization and intake scenarios using the existing six-factor scoring pattern.
4. Add value-realization evidence and a methodology drawer.
5. Validate the live adapter, then rebuild and run mobile/accessibility checks.

## Diagnostic conclusion

The current demo is a polished synthetic transformation-portfolio decision-learning showcase with useful scoring, verification, factor discovery, dependency propagation, and evidence views. It is not broken as a replay SPA, and its core scenarios are credible for IT transformation governance. Its main risk is positioning: the UI currently suggests a broader Trmeric operating platform while actually demonstrating a narrower portfolio scoring layer. The next update should preserve the strong decision-learning story, add light-only behavior and clearer qualification, then extend into spend, providers, resources, intake, and realized-value workflows that match Trmeric’s public product surface.
