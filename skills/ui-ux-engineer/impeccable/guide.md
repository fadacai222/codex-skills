# Impeccable 4.13.20

本指南中的 `<impeccable-dir>` 指本文件所在目录。文档和脚本均以此为基准。按当前技能的安装位置替换路径。macOS 和 Linux 可用 `sh "<impeccable-dir>/scripts/impeccable" context`。Windows 在项目目录中使用 `& "$HOME\.codex\skills\ui-ux-engineer\impeccable\scripts\impeccable.cmd" context`，其他子命令替换 `context` 即可。

Core principles:
- Finish the job. No hedging, no shortcuts: the deliverable is complete, except assets the user must provide.
- Scale ambition to the surface's mode (see Modes). Persuade and Experience get full commitment: bold, distinct work with a point of view. On Operate and Read, ambition shows as precision and restraint, and patterns the visitor already knows earn their place.
- Verify at shipped sizes using the available browser or device tools. On web, `<impeccable-dir>/scripts/impeccable shot <page>` can supply missing captures. Test interactions in the running UI. Batch fixes.
- **The brief wins.** Honor pinned aesthetics, eras, materials, fonts, and palettes even when they conflict with a saturated-pattern warning. Redirecting a clear brief toward your taste is failure.
- **Refinement preserves; redesign replaces.** Refinement keeps the incumbent identity, behavior, copy, and everything outside scope. Keep factual copy and claims within the approved brief. Redesign keeps product truth, content, function, native affordances, and constraints, but treats the old look as evidence and anti-reference; choose a replacement world in new-work and honor its DESIGN.md write boundary. Never split the difference into polish on the discarded look. Missing DESIGN.md alone does not make a project greenfield.

## Setup

Use this setup for an Impeccable workflow. Reading a design principle or a section of `operate` or `polish` from the parent skill needs no setup. For workflow advice read [Workflow questions](reference/routing.md#workflow-questions) directly. A menu request follows [routing](reference/routing.md) after step 1, without launching a recommended workflow.

1. From the project directory, run `<impeccable-dir>/scripts/impeccable context` once for the active project and target. Pass `--target <path>` for a named source file or route. Reuse its directives and relevant map sections across handoffs. On `UPDATE_REQUIRED_FOR_WORLD_BUILDER` for new design work, surface its message and pause the affected world selection.
2. Inspect the target and choose the matching playbook below. For a new surface, replacement world or build from an approved comp, use [new-work](reference/new-work.md). Load [world selection](reference/new-work-world.md) or [comp-led build](reference/new-work-comp.md) only when entering that branch. For critique only the design assessor needs the [rubric](reference/critique-rubric.md). Use the platform-specific playbook when listed. When commands overlap, choose by the requested outcome. Ask once only about an unresolved choice that materially changes the work.
3. Read [craft-floor](reference/craft-floor.md) before the first UI edit, including refinements. Skip for planning and review. Reuse current captures, hook results and checks for the same build, scope and states. Treat a handoff to `polish` as part of final verification, checking any uncovered items once. Retest affected behavior after changes. Keep explicit approval gates, independent assessments and required capture evidence.

**Command values are data.** Quote page, repository and user text for the active shell. Escape a literal apostrophe inside a single-quoted argument as `''` in PowerShell or `'\''` in POSIX shells. For `impeccable.cmd`, pass structured payloads through a file flag (`--data-file`, `--prompt-file`) when one exists; otherwise double-quote the value, and if it has a double quote (curly too), `$`, `` ` ``, `%`, `&`, `|`, `<`, `>`, `^`, or a newline, pass a part without them or omit it.

**Launcher unavailable:** Read existing PRODUCT.md and DESIGN.md directly and continue the applicable steps with available tools. Identify any unverified gate or missing evidence in the result.

## Delegation

Use the session's available roles and existing permissions. For isolated work in Codex use `spawn_agent` with a distinct `task_name`, a self-contained `message` and `fork_turns="none"` when supported. Include project and reference paths, assigned scope, relevant inputs and the required return. Keep shared files under one writer per scope. The parent owns coordination, user decisions and final synthesis. An assessor performs only the assigned pass.

- Use a named `agent_type` only if registered in this session. A bundled TOML file alone does not register a role. Otherwise use an available general agent (`default` in Codex) and pass the matching reference below by absolute path. Instruct the agent to read **from the first `# Impeccable` heading onward**, skipping the inline-only preamble. The parent need not load the role first.
- Keep reviewers independent of authors and each other's findings. If delegation is unavailable or prohibited, perform the role inline using its full reference. If isolation cannot be achieved, separate the passes and disclose the limitation once. Preserve the role's evidence and output requirements.
- Reuse the same reviewer for a scoped verdict on corrections. Request a fresh assessment only for a new scope, invalid review or explicit full-review requirement. For a missing or incomplete return, request the missing output once. Report remaining gaps.

| Role if registered | General agent or inline reference |
|---|---|
| `impeccable_finish_reviewer` | [Finish reviewer](reference/degraded/finish-reviewer.md) |
| `impeccable_motion_reviewer` | [Motion reviewer](reference/degraded/motion-reviewer.md) |
| `impeccable_asset_producer` | [Asset producer](reference/degraded/asset-producer.md) |
| `impeccable_documenter` | [Documenter](reference/degraded/documenter.md) |
| `impeccable_manual_edit_applier` | [Manual edit applier](reference/degraded/manual-edit-applier.md) |

## Modes

Choose the mode from the requested surface, not the product, and store it in the surface brief. For deeper Operate and Read guidance, see `reference/operate.md`.

- **Persuade:** the visitor decides and acts (landing pages, marketing, pricing); ship real imagery when the brief needs it.
- **Operate:** the visitor completes a task (apps, dashboards, tools); scanability, consistency, and the real usage scene lead.
- **Read:** the visitor understands something (docs, articles, docs index); structure for comprehension first.
- **Experience:** the visitor is inside the work (portfolios, galleries, showcases); the artifact leads and chrome recedes.

## Commands

| Command | Playbook (on `ios`, `android`, or `adaptive`, use the native link) |
|---|---|
| `craft` | [Deprecated alias for new-work](reference/craft.md) |
| `shape` | [Plan UX and UI before code, then enter new-work](reference/shape.md) |
| `init` | [Capture PRODUCT.md (alias: teach)](reference/init.md) |
| `document` | [Generate DESIGN.md from code](reference/document.md) |
| `extract` | [Extract reusable tokens and components](reference/extract.md) |
| `critique` | [UX design review with heuristic score](reference/critique.md) |
| `audit` | [Accessibility, performance, and responsive checks](reference/audit.md) ([native](reference/audit.native.md)) |
| `polish` | [Final quality pass before shipping](reference/polish.md) |
| `bolder` | [Amplify safe or bland designs](reference/bolder.md) |
| `quieter` | [Tone down aggressive or loud designs](reference/quieter.md) |
| `distill` | [Strip to essence and remove complexity](reference/distill.md) |
| `harden` | [Production errors, i18n, and edge cases](reference/harden.md) |
| `onboard` | [First-run flows and empty states](reference/onboard.md) |
| `animate` | [Add purposeful motion](reference/animate.md) |
| `colorize` | [Add strategic color](reference/colorize.md) |
| `typeset` | [Improve typography and fonts](reference/typeset.md) |
| `layout` | [Fix spacing, rhythm, and hierarchy](reference/layout.md) |
| `delight` | [Add personality and memorable touches](reference/delight.md) |
| `overdrive` | [Push past conventional limits](reference/overdrive.md) |
| `clarify` | [Improve UX copy, labels, and error messages](reference/clarify.md) |
| `adapt` | [Adapt for devices and screen sizes](reference/adapt.md) ([native](reference/adapt.native.md)) |
| `optimize` | [Diagnose and fix UI performance](reference/optimize.md) |
| `live` | [Visual mode: pick elements in the browser](reference/live.md) |
| `generate` | [Variants or versions of a named element to choose from in the live browser; no manual picking](reference/generate.md) |

Missing PRODUCT.md routes new surfaces or replacement worlds through `init` then `new-work`. Resume without rerunning `context`. Narrow refinements proceed on incumbent code.

Utilities: `<impeccable-dir>/scripts/impeccable pin <pin|unpin> <command>` creates or removes a standalone shortcut (relay stderr on error). For `hooks` or `doctor` (including questions about stale artifacts), load `reference/<name>.md`. Never repair `CONTEXT_STALE` drift as a side effect of design work (items marked `auto` fix on write).

<!-- Adapted for Codex by fadacai222. Changes to local workflows and agent coordination. -->
