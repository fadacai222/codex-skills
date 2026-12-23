### Purpose

Resolve one stable target, run the applicable assessments, synthesize a design critique and persist a snapshot when permitted. The chat response is the primary deliverable; the persisted snapshot is its archive.

### Hard Invariants

- Both Assessment A (design review) and Assessment B (detector and browser evidence) are required. Native platforms run A alone (see Assessment Orchestration).
- Use two isolated assessors for web when possible. Report any loss of independence.
- Any degraded run MUST open its report with `⚠️ DEGRADED: single-context (<reason>)` on the first line. A silent degraded critique is a failed critique.
- Assessment A must complete before detector findings enter synthesis so deterministic findings never anchor design judgment.
- Skipping `impeccable detect` fails the critique unless the platform is native or the detector is missing or crashes after a real attempt.
- Viewable targets require browser inspection when available. Any local server started only for critique must run in the background, record its stop method, and be stopped before reporting unless the user asks to keep it. Never claim a visible overlay exists unless script injection succeeded and the detector ran in the page.
- Complete the report before asking any unresolved questions about next steps.

### Setup

1. **Resolve the target** to a concrete file path or URL, preferring a source path over a dev-server URL when both refer to the same surface because paths stay stable while ports drift.
2. **Confirm the target slugs cleanly**:
   ```bash
   <impeccable-dir>/scripts/impeccable critique-storage slug '<resolved-path-or-url>'
   ```
   Pass the resolved target directly to later commands and never hand-write a slug; if this exits non-zero, skip persistence and trend for this run and continue the critique.
3. **Read `.impeccable/critique/ignore.md`** if present and silently drop matching findings. It is the only prior-run input the review and its scores consume.

### Assessment Orchestration

**Native platforms** (`ios`, `android`, `adaptive`) use Assessment A alone with the [rubric](critique-rubric.md). This is the complete native method. Skip the web detector and overlay.

**Web** uses two fresh general agents under [Delegation](../guide.md#delegation), one for A and one for B. Send each just its own section, target, working directory, live URL if available, project context, reference paths and return requirements. Only A receives the rubric. Neither sees the other's findings. Run in parallel using separate tabs. For a shared desktop window, seed its state, let A restore it before B starts, and keep the assessments isolated.

**Limited delegation.** If isolation is unavailable or declined, complete A before introducing any detector evidence, then B. Preserve completed assessments if only one agent can run. Use the degraded header with a concise reason whenever the two passes were not independently delegated. Combine findings only after both finish.

**Read-only or delegated runs.** Apply access limits independently of assessment isolation. Without write permission, skip snapshots. Without mutable browser access, inspect the rendered page when possible and use `detect --json` on source and `detect --json <url> --viewport <WxH>` at the relevant sizes (390x844 for phone) where applicable. Skip live-server and injection. Report gaps in Run Notes and return results to the parent on delegated runs.

### Assessment A: Design Review

Read relevant source files and visually inspect the live page when browser automation is available; think like a design director. When the app cannot run and committed visual-regression goldens or screenshot fixtures exist, inspect them and verify their target and freshness against current tokens, CSS, components, or assets.

Evaluate:
- **Design specificity:** Is the composition, interaction, and visual language grounded in this product, or could an unrelated product use it unchanged? Judge this before seeing detector output.
- **Holistic design:** Hierarchy, information architecture, emotional fit, discoverability, composition, typography, color, accessibility, states, copy, and edge cases.
- **Cognitive load:** Consult the Cognitive Load Assessment in [critique-rubric.md](critique-rubric.md) and report checklist failures and decision points with more than four visible options.
- **Emotional journey:** Peak-end rule, emotional valleys, and reassurance at high-stakes moments.
- **Nielsen heuristics:** Consult the Heuristics Scoring Guide in [critique-rubric.md](critique-rubric.md) and score all ten heuristics from 0 to 4, marking any heuristic the mode-applicability rule allows as `n/a` rather than forcing a score.
- **Persona red flags:** Select personas using the table in [critique-rubric.md](critique-rubric.md), plus 1 to 2 project-specific personas from PRODUCT.md's `## Users` when present, and walk each through the primary action.

Pass the path to [critique-rubric.md](critique-rubric.md) when Assessment A runs in a sub-agent so the parent skips loading it; read it directly when A runs inline or on native targets.

Report every defect as its own finding (`F1`, `F2`, and so on) with P0-P3 severity, heuristic, location, what is wrong, and the fix, without capping or bundling so the next run can verify each one. For every heuristic below 4, name the findings whose fixes earn its next point (`F3, F7 -> 3`), P0 and P1 first. Return the design-specificity verdict, heuristic scores with next points, cognitive load, emotional journey, 2 to 3 strengths, every finding, persona red flags, and provocative questions.

### Assessment B: Detector and Browser Evidence

On web targets, B collects mechanical and browser evidence independently. Keep A’s findings separate. Reuse the current detector result for the same build, inputs, rules and viewport. Scan only missing coverage.

CLI scan:
```bash
<impeccable-dir>/scripts/impeccable detect --json '[target]'
```
Pass markup files or directories as `[target]` (never CSS-only files). Use browser visualization for URLs, with the read-only URL scan as fallback. Narrow scope or ask on trees with 500+ scannable files. Exit 0 means no findings and exit 2 means findings; always report what was scanned (files, URLs, and viewports) rather than calling an empty scan clean, because the detector does not judge layout. If the detector is missing or fails to load, report the deterministic scan unavailable and continue with browser and manual review.

Browser visualization is required for viewable targets when browser automation is available (prefer a localhost URL over `file://` unless the browser supports `file://`):
1. Open a fresh tab and navigate, preferring native browser screenshot tools before custom Playwright or Puppeteer scripts.
2. Check the browser’s available actions. Only preflight injection on a supported mutable page. If mutation or console access is unavailable, skip the live server and injection, use the read-only evidence path and report the missing signal.
3. If mutation works, start `<impeccable-dir>/scripts/impeccable live-server --background`, present the browser if supported, label `[Human]`, scroll to the top, inject `http://localhost:PORT/detect.js`, wait 2 to 3 seconds, read `impeccable` console messages, then run `<impeccable-dir>/scripts/impeccable live-server stop --keep-inject` (using `--keep-inject` so a read-only critique never edits the project's entry HTML).
4. If no `[impeccable]` line appears, or only `detector core unavailable` appears, inspect unfiltered console logs: on a CSP violation for `detect.js` or WebAssembly, report `overlay blocked by CSP`, suggest serving without that header without proxying or stripping headers yourself, and skip remaining pages; otherwise report the observed error as the fallback signal.
5. On multi-view targets, inject across 3 to 5 representative pages.

**Desktop apps** (Electron, NW.js, CEF, WebView2): launch with a local-only DevTools port (`--remote-debugging-port=9222`, or `WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS=--remote-debugging-port=9222` on WebView2, bound to 127.0.0.1 with test data), seed the state with the window visible on screen so pixel contrast reads run, scan with `<impeccable-dir>/scripts/impeccable detect --cdp 9222 --target '<URL or title fragment>' --json`, and capture screenshots via CDP (`Page.captureScreenshot`) without a live-server overlay. Run A then B in turns and restore the window state after each. Tauri on macOS (WKWebView) and Linux (WebKitGTK) expose no CDP: run Assessment A and the source scan only and note so in Run Notes.

Return CLI findings and counts, browser console findings, false positives, and skipped or failed browser steps with concrete reasons. Reuse usable CLI findings from Assessment B instead of rerunning `impeccable detect` in the parent.

Codex failure accounting: Final Run Notes must report target slug, ignore list, assessment independence, CLI detector, browser visibility, overlay injection, live-server cleanup, temp-file cleanup, and any fallback signal. Do not run repo status checks or unrelated verification after assembling the report.

### Generate Combined Critique Report

Synthesize both assessments into one cohesive design-director critique rather than concatenating them, calling out agreement, issues only the detector caught, and detector false positives. Present the full structured report in chat rather than a summary and link.

Codex final-answer note: `$ui-ux-engineer critique` produces a full report artifact, so the chat response should exceed concise close-out length. Never title it "Critique Summary" unless asked for a summary.

#### Report header provenance

Declare the method on the first line:
- Dual-agent: `Method: dual-agent (A: <agent-id> · B: <agent-id>)`
- Degraded: `⚠️ DEGRADED: single-context (<reason>)`
- Native: `Method: design review only (detector not applicable, native platform)`

#### Design Health Score
> *Use Assessment A's scores and the rating bands under [Scoring the report](#scoring-the-report).*

| # | Heuristic | Score | Key Issue |
|---|-----------|-------|-----------|
| 1 | Visibility of System Status | ? | [specific finding and next point, or "n/a" if solid] |
| 2 | Match System / Real World | ? | |
| 3 | User Control and Freedom | ? | |
| 4 | Consistency and Standards | ? | |
| 5 | Error Prevention | ? | |
| 6 | Recognition Rather Than Recall | ? | |
| 7 | Flexibility and Efficiency | ? | |
| 8 | Aesthetic and Minimalist Design | ? | |
| 9 | Error Recovery | ? | |
| 10 | Help and Documentation | ? | |
| **Total** | | **??/[applicable max]** | **[Rating band]** |

The applicable maximum is 4 times the number of scored heuristics (never print `/40` over a partial set). Score honestly: a 4 means genuinely excellent, and most real interfaces land between 20 and 32 out of 40. On Persuade and Experience surfaces, heuristics 7, 10, or any genuinely inapplicable heuristic may be marked `n/a` with a one-line reason, renormalizing the total and rating band (for example **24/32**) and recording both `max_score` and `na_heuristics` in the snapshot.

#### Design Specificity Verdict

**Start here.** State whether the work feels authored for this product or category-interchangeable.
- **LLM assessment:** Unanchored evaluation of coherence, structural sameness, category-interchangeable choices, and missed product character.
- **Deterministic scan:** Summarize detector counts, file locations, newly caught issues, and false positives. On native platforms, write `not applicable (native platform)` instead.
- **Visual overlays:** If injection succeeded, note that overlays are visible in the **[Human]** tab and summarize console output; if injection failed, say no reliable overlay is available and give the fallback signal.

#### Overall Impression
A brief gut reaction covering what works, what fails, and the single biggest opportunity.

#### What's Working
Highlight 2 to 3 specific strengths and why they work.

#### Priority Issues
List up to five supported problems in priority order, tagged with **P0-P3 severity**. If none were found, say so.
- **[F? · P?] What:** Name the problem clearly.
- **Why it matters:** How it hurts users or product goals.
- **Fix:** Concrete fix.
- **Suggested command:** From $ui-ux-engineer adapt, $ui-ux-engineer animate, $ui-ux-engineer audit, $ui-ux-engineer bolder, $ui-ux-engineer clarify, $ui-ux-engineer colorize, $ui-ux-engineer critique, $ui-ux-engineer delight, $ui-ux-engineer distill, $ui-ux-engineer document, $ui-ux-engineer harden, $ui-ux-engineer layout, $ui-ux-engineer onboard, $ui-ux-engineer optimize, $ui-ux-engineer overdrive, $ui-ux-engineer polish, $ui-ux-engineer quieter, $ui-ux-engineer shape, $ui-ux-engineer typeset.

#### Persona Red Flags
> *Use Assessment A's selected personas from [critique-rubric.md](critique-rubric.md) plus 1 to 2 project personas from PRODUCT.md `## Users` and `## Brand Commitments` when PRODUCT.md has a `## Users` section.*

Walk each persona through the primary action and name the exact elements and interactions that fail them rather than generic persona traits.

#### Minor Observations
Brief notes on smaller issues worth fixing.

#### Questions to Consider
Provocative questions that could unlock stronger solutions.

#### All Findings
Give the total count in chat (or the full table when no snapshot is saved). List every surviving finding one per row: `| ID | P | H | Where | What | Fix |`.

#### Run Notes
Final chat only (exclude from persisted snapshot body so stale persistence status is never archived). Compactly report each skipped or failed step with the observed reason and fallback used, plus final snapshot write and trend status.

Codex Run Notes also report target slug, ignore list, assessment independence, CLI detector, browser visibility, overlay injection, live server cleanup, and temp-file cleanup.

Be direct, specific, and honest: name exact elements, state user impact, give concrete fixes (never "consider exploring"), prioritize ruthlessly, and never soften criticism.

### Deliver the Report

Deliver the complete report in chat before running any persistence steps, because composing straight into a file without delivering in chat fails the command. Continue after persistence with the trend line and closing questions.

### Since Last Run

Only when an earlier run left a snapshot: open the newest `.impeccable/critique/*.md` whose frontmatter `target_identity` matches this target, unless it says `closed: true`. Open it only after delivering the report, and **never** alter this report's scores or findings. Check each row of its `All Findings` table (or Priority Issues on older snapshots) against current code or what this run's assessments observed, marking each earlier ID `fixed`, `partly fixed`, `still open`, or `unchecked`.

### Persist the Snapshot

When persistence is permitted, save the report to `.impeccable/critique/` so `$ui-ux-engineer polish` can inherit its priority issues. Skip if Setup's slug was null and state: `"Not saved: critique one page, component or file to keep its history."`

1. Write the full delivered report (including Since Last Run and full All Findings, stopping before Ask the User and excluding Run Notes) to a temp file.
2. Write the metadata JSON below to a second temp file with your file tool (with shell only, use a quoted heredoc; never put page text in a shell command), then run the write command:
   ```
   {"target":"<user phrasing>","title":"<page title, or empty>","url":"<http(s) URL you viewed, or empty>","pr":"<PR number checked out, or empty>","heuristics":[{"n":<1-10>,"score":<0-4>}],"total_score":<n>,"max_score":<n>,"na_heuristics":"<comma-separated numbers, or empty>","p0_count":<n>,"p1_count":<n>,"p2_count":<n>,"p3_count":<n>}
   <impeccable-dir>/scripts/impeccable critique-storage write '<resolved target>' <body-file> --meta <meta-file>
   ```
   Use the observed `<title>` or first h1 for `title`, omit N/A heuristics, set `max_score` to the applicable maximum, and count `p*_count` from All Findings. For local files the helper records an exact content fingerprint so polish detects edits. Leave the saved file open on disk (polish closes it). Echo any `Saved to Impeccable: <link>`, `Not saved to Impeccable: <reason>`, or the Pro history line (including detect's `savedTo`) word for word; `REPORTS OFF:` skips trend reading.
3. Delete both temp files regardless of outcome (report `temp-file cleanup failed: <reason>` if deletion fails, without blocking).
4. **Read the trend** for context:
   ```bash
   <impeccable-dir>/scripts/impeccable critique-storage trend '<resolved target>' 5
   ```
   Append one human-readable line before the questions (never dump helper JSON):
   > **Trend for `<slug>` (last 5 runs): 24 → 28 → 32 → 29 → 32 (out of 40)**
   > Wrote `.impeccable/critique/<filename>`.
   When entries have different `max_score` values (missing counts as 40), print each denominator (`24/32 → 30/40`) and note the heuristic sets differed. On the first run, say `"First run for this target, no trend yet."` Persistence errors never block closing the run.

### Ask the User

Use confirmed priorities, scope and constraints. Only if a material next step is undecided, group the relevant finding-grounded questions after the report and trend line. Offer concrete choices on direction, intent or scope. Skip questions on delegated or read-only runs and when the critique itself is the full request.

### Recommended Actions

For requested next steps, list prioritized commands from $ui-ux-engineer adapt, $ui-ux-engineer animate, $ui-ux-engineer audit, $ui-ux-engineer bolder, $ui-ux-engineer clarify, $ui-ux-engineer colorize, $ui-ux-engineer critique, $ui-ux-engineer delight, $ui-ux-engineer distill, $ui-ux-engineer document, $ui-ux-engineer harden, $ui-ux-engineer layout, $ui-ux-engineer onboard, $ui-ux-engineer optimize, $ui-ux-engineer overdrive, $ui-ux-engineer polish, $ui-ux-engineer quieter, $ui-ux-engineer shape, $ui-ux-engineer typeset matching the user's priorities, scope, and off-limits constraints, mapping each Priority Issue with specific focus context, skipping zero-issue commands, and folding relevant polish checks into verification of the changes.

---

## Reference Material

Assessment A scores against [critique-rubric.md](critique-rubric.md).

### Scoring the report

| Score Range (of 40) | Percentage | Rating | What It Means |
|---|---|---|---|
| 36–40 | 90%+ | Excellent | Minor polish only; ship it |
| 28–35 | 70%+ | Good | Address weak areas, solid foundation |
| 20–27 | 50%+ | Acceptable | Significant improvements needed before users are happy |
| 12–19 | 30%+ | Poor | Major UX overhaul required; core experience broken |
| 0–11 | <30% | Critical | Redesign needed; unusable in current state |

When heuristics were scored `n/a`, read the band from the percentage (for example 24/32 is 75%, which is Good).

#### Issue Severity (P0–P3)

- **P0 (Blocking):** Prevents task completion entirely; fix immediately.
- **P1 (Major):** Causes significant difficulty or confusion; fix before release.
- **P2 (Minor):** Annoyance with a workaround; fix in the next pass.
- **P3 (Polish):** Nice to fix with no real user impact; fix if time permits.

Rule of thumb: if a user would contact support about it, it is at least P1.

<!-- Adapted for Codex by fadacai222. Changes to local workflows and agent coordination. -->
