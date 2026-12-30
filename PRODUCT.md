# AE — Product specification

## 1. Purpose and product vision

AE is a personal, AI-powered engineering and professional work workspace. It provides frictionless access to a persistent, project-aware lead who helps the user think, plan, coordinate and deliver work with a team of AI agents.

The primary experience is conversational. The user should not need to write detailed work items, manage terminal sessions, manually coordinate dependencies, repeatedly explain project context, or track every agent by hand. Equally, the user must remain able to understand and control the work, approve important decisions, and intervene whenever useful.

AE combines:

- A continuous project relationship with a lead.
- Reusable, observable workflows.
- Persistent task orchestration and agent oversight.
- Explicit decisions and approvals.
- Structured project knowledge and execution history.
- Intelligent use of available AI resources.
- A dedicated interface accessible on the user's supported devices.

This specification captures the agreed target end state. It is not an implementation plan or a claim about current functionality. Technology selection, detailed architecture, migration sequencing and provider feasibility are for implementation discovery.

## 2. Users, use cases and boundaries

AE is initially designed around one user directing work across multiple independent projects and environments.

### 2.1 Software engineering

Examples include exploring and prototyping a product feature, fixing bugs, reviewing architecture, coordinating changes across multiple developers, validating implementation, managing pull requests and preparing changes for acceptance.

### 2.2 Data engineering, analytical and professional delivery work

Examples include:

- Designing and validating data pipelines, calculations and transformation logic.
- Investigating and reconciling discrepancies, gathering evidence and documenting findings.
- Preparing and reviewing testing deliverables, defect reports and acceptance evidence.
- Managing a personal execution plan around Jira tickets or other external work items.
- Preparing an update meeting agenda, reviewing the week's progress, identifying risks and drafting talking points.
- Researching a question, comparing approaches, reviewing documentation and preparing recommendations.

A project need not involve writing code. A deliverable may be a document, analysis, report, dataset, presentation, meeting brief, issue update, or a software change.

AE is not a general-purpose personal administration assistant. It is centred on project work, professional delivery and engineering, including the tasks that support those activities.

## 3. Primary interface and interaction

### 3.1 Dedicated application

AE owns its own user experience. The target primary interface is a responsive, local-first browser-based application, usable on macOS and Windows and remotely on mobile where enabled.

The CLI remains available for launching AE, automation, agent-facing commands and relevant advanced operations. The user need not interact with a terminal to use the core product.

AE should expose:

- A project home or directory showing recent work, status and items requiring attention.
- Direct access to each project's lead.
- Conversations, including discovery sessions, without loss of history.
- Work items, task dependencies and workflow progress.
- Individual worker activity and controls.
- An independent decision and approval inbox.
- Relevant outputs, evidence, prototypes, changes and deliverables.
- Project settings, AI provider configuration, workflow and skill preferences.

AE should preserve the valuable visibility and control users associate with terminal-based agent tools, but not require deep editor, multiplexer or terminal-screen integrations. Direct provider communication through supported interfaces is the architectural direction. Native CLI attachment is not a product requirement; a user may use an editor or terminal separately.

### 3.2 Frictionless project access

The user should be able to select any configured project and immediately begin or continue a conversation with its lead, without locating repositories, opening a terminal workspace, choosing an agent session or manually supplying a handover.

Target experience: **within five seconds, an available project conversation opens, current saved project context is available, and the user can submit a message.** Actual provider response time is a separate metric. The interface may show the latest recorded project briefing while an agent is initialised; it must distinguish stored status from freshly verified status.

The user should be able to initiate a conversation about what to do next, ask for project progress, or simply start explaining a new idea. The interface must make clear when the execution host or provider is unavailable. It must not falsely imply that an agent is online because a saved conversation is accessible.

### 3.3 Worker visibility and direct intervention

The user can select a worker and inspect its live or historical activity:

- Agent messages, status, current workflow stage and assigned work.
- Tool activity, files read or changed, commands and available command output.
- Diffs, test results and other execution evidence.
- Permission requests, questions, failures and warnings.
- Relevant communication with the lead and other workers.
- Execution attempts, their outcomes, and meaningful elapsed time.

Display information actually exposed by the underlying agent interface. Progress assessments should be based on evidence and distinguish verified progress, agent-reported progress and unknowns. Do not invent arbitrary completion percentages.

The user may also message a worker directly, redirect its work, interrupt an execution, request a safe pause or take over a task. AE should coordinate this intervention with the lead and the relevant task state, preserve existing work, and make the consequences visible. A pause is not a promise that every provider can freeze an arbitrary in-flight tool call; use supported interruption, draining or checkpointing behaviour, and report what could not be stopped safely.

Native CLI fidelity is not required; structured activity and control are.

### 3.4 Conversation-first capabilities

AE is a capable colleague with a workspace, not a collection of narrowly scoped project-management screens with a chatbot attached.

Give the lead the context, authorised tools and reusable skills to carry out project activities through natural conversation. A user can ask to refine a backlog, prepare a sprint, review a deliverable or summarise the week for an update meeting without first selecting a specialist mode or navigating to a dedicated feature.

Introduce dedicated UI where it materially improves recurring visibility, control or interaction friction. The workflow dashboard, worker activity and independent decision inbox are justified by those needs. A separate interface for every management activity is not required.

## 4. Project workspaces and systems of record

A project is a persistent workspace with an identity, objectives, conversations, knowledge, work items, execution history, configuration and relevant assets. It may contain zero, one or multiple repositories and other approved file or data sources.

A project lead's operational state should reflect actual evidence available from its task records, source files, external issues and relevant repository state, rather than relying only on conversation summaries.

AE supports two related but distinct concepts:

- **Business work items:** a feature, defect, initiative, meeting preparation, research request or deliverable, potentially recorded in an external system.
- **Execution tasks:** smaller units of work dispatched by AE as part of a workflow to progress a business work item.

AE can hold its own projects, backlogs and execution state, or use approved integrations to consume and update existing work items. GitHub and Jira may remain the official systems of record. Do not require the user to duplicate an entire backlog in AE. Maintain the relationship between external items and AE execution tasks, and make clear which record is authoritative.

External updates, publication, issue creation, closing or acceptance must respect project policy and the user's authorisation. If an integration is unavailable, report the limitation rather than silently creating conflicting records or changing the configured source of truth.

### 4.1 Backlog refinement as a conversational capability

Backlogs evolve with the project's objectives and design direction. Capturing a work item is not a permanent commitment to deliver it.

The user should be able to ask the lead, for example: "Let's refine the backlog in light of the recent design direction changes." Using current project objectives, recorded decisions, authoritative work items, dependencies and execution evidence, the lead should assess the existing backlog and propose which items to retain, rescope, reprioritise, defer, consolidate or close as completed, duplicate, obsolete or superseded. Explain why each material change is recommended, including any impact on committed work, and identify replacement items or gaps where appropriate.

The lead should support reviewing these recommendations together, making adjustments through conversation, and approving a clearly identified set of changes individually or in a batch. Apply only authorised changes to the authoritative records, preserve the rationale and links to superseding work, and distinguish obsolete or cancelled work from work actually delivered. Reconcile affected execution tasks, dependencies and decisions so stale or superseded work is not dispatched. Handle already-running work safely, without discarding changes or invalidating unrelated work.

The lead may surface potentially stale items when it identifies a change in direction, but a discovery conversation must not silently close tickets or cancel committed work. Backlog maintenance can be expressed as a reusable skill using the existing project context, conversation, work-item tools and approval mechanisms; no dedicated backlog-review screen or new orchestration subsystem is required.

## 5. Project lead: continuity, judgement and autonomy

### 5.1 One lead identity per project

Every project has a continuous lead relationship. Its title, responsibilities, instructions and relevant skills can be adapted to the project. The lead may act as a software engineering lead, technical delivery lead or analytical project lead.

The user experiences continuity of identity and responsibility, not necessarily continuity of a single model context or process. The lead's underlying sessions may be reused, refreshed or resumed without making the user reconstruct the project.

### 5.2 Persistent knowledge, not an immortal conversation

Maintain project knowledge outside transient model context:

- Project purpose, objectives, requirements, constraints and architecture.
- User preferences, agreed workflow conventions and project-specific policies.
- Operational work state, dependencies, priorities, worker assignments, blockers and outstanding decisions.
- Decision history: what was agreed, why, when and by whom.
- Conversations, discovery threads, handovers, outputs and evidence relevant to work.

A new or resumed lead session should receive a concise and current briefing, with access to relevant detail and original transcripts when needed. Recorded historical claims are not a substitute for checking live task or repository state before consequential decisions.

Avoid repeatedly injecting the entirety of a long transcript, every tool output and every worker report. The exact context assembly, session lifetime, cache strategy, summarisation and retrieval approach are implementation decisions. Cache expiry affects efficiency; durable project continuity must not rely on provider prompt caches.

### 5.3 Interactive collaboration and operational oversight

The lead has two logical responsibilities:

1. **Interactive collaboration:** focused user conversations, ideas, discovery, project planning, status questions, decision discussions and user-directed changes.
2. **Operational oversight:** asynchronous assessment of worker reports, dependency management, prioritisation, scope drift, complex failures, routing and meaningful exceptions.

These are responsibilities of the same logical project lead and share authoritative project state. They do not imply that two model processes must run permanently or that every event needs a fresh lead model invocation.

The user conversation must not become an asynchronous event bus. Worker outcomes are recorded as activity or operational events. Routine events can be processed mechanically; relevant exceptions reach the lead. Related non-urgent events may be consolidated; blocking or consequential issues must be handled promptly.

Avoid conflicting decisions from simultaneous interactive and operational invocations. The orchestration mechanism must enforce consistent, current state and make changes attributable.

### 5.4 Bounded autonomy

Once the user authorises a body of work, the lead is responsible for:

- Decomposing work into actionable tasks.
- Assessing dependencies, sequencing tasks, identifying overlapping or conflicting changes, and prioritising work.
- Choosing appropriate workflows, workers, skills and models within configured constraints.
- Monitoring progress from meaningful evidence and examining reports when useful.
- Redirecting, safely pausing or replanning work when a worker is stuck or strays from the agreed scope.
- Handling routine corrective work and technical choices within approved boundaries.
- Escalating significant changes in scope, product decisions, material architecture changes, risks, permissions and blocked work.

Do not replace that judgement with a rigid scheduler or require the user to make every routine implementation decision.

The lead may propose changes to workflow structure or exceptions to agreed requirements. Material deviations require explicit authorisation. It must not quietly bypass policy, mandatory review steps or safety checks.

The user may ask at any time how a worker is progressing, how close a task is to completion, whether a worker is going down a rabbit hole, or why work has been paused. The lead should be able to investigate available activity, work changes, results and worker reports, recommend an intervention and coordinate a controlled response.

## 6. Decision inbox, approvals and asynchronous collaboration

A dedicated decision inbox is a core requirement, distinct from conversations and the activity feed.

### 6.1 Independent decision records

A question requiring user input should be represented as a durable request with its own identity and lifecycle. Include, as appropriate:

- Project and affected work item(s), execution task(s) and workflow stage.
- The exact question or proposed action requiring authorisation.
- Why it matters, dependencies blocked, priority and any urgency.
- Relevant evidence, available alternatives, trade-offs and the lead's recommendation.
- Who requested the decision, when, and current resolution state.
- The user's exact answer or approval, who resolved it, and any constraints.
- The resulting plan change or task transition, where applicable.

A decision cannot be inferred from the next user message in an unrelated conversation. Responses must resolve the specific request they address. Approval for one action does not authorise another.

### 6.2 Stable user interaction

Workers may report simultaneously without interrupting a focused conversation with the lead or replacing the question the user is currently answering. Keep a user's selected decision and in-progress draft stable as other updates arrive.

The user may view an inbox across projects within the same environment, address urgent items first, resolve a decision directly, or open a focused discussion with the lead about it. The lead should consolidate related requests when appropriate, without losing traceability.

### 6.3 Separate communication surfaces

- **Lead conversations:** long-form, focused interactive collaboration.
- **Decision inbox:** independently actionable approvals, questions and scope interventions.
- **Activity feed:** asynchronous events, milestones, worker reports, operational interventions and status updates.

A notification can alert the user without inserting a distracting series of unsolicited messages into the lead conversation.

Block only work that depends on an unresolved decision. Unrelated eligible tasks may continue. Handle duplicate, superseded or stale requests explicitly and show why a decision is no longer applicable.

### 6.4 Human authority

For material work, merges, publication, security-sensitive changes and approval-requiring tool actions, apply the relevant user-authorised scope and project policy. Preserve the existing product principle that another agent cannot approve on the user's behalf. Explicit authorisation and provider or organisational permissions are separate: a user approving a plan does not bypass the underlying tool's permission requirements.

Routine review findings and technical corrections within agreed scope can be managed by the lead. Significant scope expansion and reserved decisions remain human decisions. Safe defaults and configurable policies must be understandable and auditable.

## 7. Discovery, ideas and commitment to execution

The user should be able to think out loud without accidentally committing work.

Adaptive discovery is the default. The user does not need to select a mode or write a specification before starting a conversation. The lead tailors the depth of discovery, specification and approval to complexity, ambiguity, risk and user-defined workflows.

### 7.1 Types of engagement

- **Quick task:** a clearly requested small piece of work, handled with proportionate clarification and validation. A direct, explicit instruction may authorise execution within the applicable policy.
- **Defined work item:** a task or feature requiring requirements, acceptance criteria, dependencies and appropriate execution stages.
- **Exploratory initiative:** a conversation about possible future work, alternatives, prototypes, or a direction that may not yet be ready for execution.

Support conversations about future ideas independently of active work. The user can park, revisit, refine, merge or abandon ideas without disturbing current execution.

### 7.2 Lifecycle

The target engagement lifecycle for substantial work is:

**Explore → Shape → Propose → Commit → Execute → Accept**

- **Explore:** understand the user's intent, context and trade-offs.
- **Shape:** clarify the outcome, record agreed decisions and define constraints.
- **Propose:** prepare scope, acceptance criteria, workflow and proposed work items as appropriate.
- **Commit:** obtain explicit authorisation to begin substantial work.
- **Execute:** coordinate and observe work through the agreed workflow.
- **Accept:** review evidence and deliverables, resolve outstanding decisions, and complete work under its acceptance policy.

The lead may capture ideas and prepare a proposed specification or backlog during discovery without automatically starting implementation. Distinguish proposed work from committed execution. Authorisation can be granted at the appropriate initiative, work item or plan level rather than repeatedly requested for every non-material subtask.

AE should capture and preserve the useful outcomes of its own product discovery conversations and make them available for future planning.

### 7.3 Design collaboration

For design-oriented work, support the user's preferred collaborative workflow: understand intent, use relevant skills, present meaningful visual alternatives and interactive prototypes where appropriate, obtain selection or approval, then implement against that agreed direction. Validation should compare the resulting implementation with the approved design.

Maintain proposed and approved artifacts, rationale, versions and acceptance evidence. Do not conflate free-form exploratory conversation with implementation approval.

## 8. Skills, roles and reusable workflows

### 8.1 First-class user preferences

AE distinguishes:

| Concept | Meaning |
|---|---|
| Skill | How an agent carries out a specific activity or applies a reusable body of instructions. |
| Role | The responsibilities and boundaries of an agent within a workflow or project. |
| Workflow | The reusable structure of stages, transitions, responsibilities, evidence and approval requirements. |
| Work item | The outcome or deliverable being pursued. |
| Execution task | A specific, tracked unit of work necessary to progress a work item. |
| Attempt | A particular execution of a task, with its own result and history. |

Provide built-in, opinionated default workflows and support user-defined or customised workflows. The user can express preferred engineering, analytical and delivery practices once, rather than reiterating them in each conversation.

A workflow can define:

- Stages and their ordering, dependencies, eligibility and transitions.
- Roles, required skills and default provider/model preferences.
- Review and validation requirements, required evidence and completion criteria.
- Human approval gates, permitted conditional skips, exception rules and retry/review limits.
- Scope and risk-appropriate handling of errors or deviations.

The lead selects appropriate workflows and proposes deviations where warranted; it does not silently ignore them.

### 8.2 Standard development workflow

An example default development workflow is:

**Build → First review → Fix findings → Second review → Final fixes → Done**

This is an observable, reasonably fixed process. Each stage has an explicit state and outcome. Reviews should be independent of the original implementation where configured. A permitted stage skip, such as no fixes required, is explicitly recorded with its reason; mandatory stages cannot simply disappear.

Each ticket has a level, everyday or risky, which the user can see and change. Work gets one review. The second is a bounded quality gate for risky work alone: it happens only if the first finds a way to lose work or data, expose secrets, or merge or delete the wrong thing, and it checks only that fix. Otherwise it's left out, with the reason recorded. If significant problems remain, surface an exception for lead-led reassessment and user approval where necessary rather than entering an indefinite review loop. Final fixes still require the applicable verification and completion evidence.

For Git-based delivery, distinguish implementation completion, review/validation outcomes, readiness for acceptance, merge or other integration approval, and cleanup. Do not represent a task as merged, accepted or safely cleaned up unless those actions are verified. Preserve worktree isolation, safe changes, and the user's control over consequential Git operations.

### 8.3 Examples of additional workflow types

These illustrate the range of the product, not an exhaustive initial release commitment:

- Frontend design: discover, present alternatives, select, implement, visually validate.
- Bug investigation: reproduce, diagnose, fix, verify, review.
- Data validation: define checks, inspect inputs, execute validation, reconcile, review findings.
- Research: investigate, compare, review evidence, synthesise and recommend.
- Meeting preparation: gather relevant records, summarise progress and risks, draft an agenda and talking points, review.

### 8.4 Workflow visibility

The user should be able to inspect the progress of every task through its stages, both individually and across the project (for example, a stage checklist or a compact matrix with a row per task).

Distinguish pending, ready, running, awaiting input, succeeded, failed, skipped and other relevant states. Provide stage-specific evidence and findings, task dependencies, blockers, attempts and completion outcomes. A tick means a stage actually satisfied its completion conditions, not simply that an agent stopped speaking.

## 9. Task orchestration and worker oversight

AE is a lightweight orchestration layer for agentic work, inspired by data pipeline concepts where useful. It is not intended to be a general-purpose data pipeline scheduler or a replacement for the lead's engineering judgement.

### 9.1 Separation of responsibility

- **Lead:** establishes the plan, dependencies, scope, priorities, worker allocation and engineering decisions.
- **Orchestration layer:** persistently records and enforces eligible transitions, dependencies, concurrency and approval constraints, dispatches work, and tracks outcomes.
- **Workers:** execute scoped work, report discoveries and results, and supply evidence.

The lead must be able to add, change, reorder, reprioritise, block or cancel tasks within its authority. In particular, it decides what must wait for other work due to shared files, merge conflicts, integration dependencies or other technical relationships. The execution layer must respect those decisions.

### 9.2 Persistent execution state

Task and workflow state must exist independently of transient agent context. Preserve assignments, attempts, dependencies, status, progress, outstanding messages, results, approvals and related evidence.

A worker ending a turn does not necessarily mean a task or stage is complete. Use workflow completion conditions and verified outcomes.

Support safe handling of interrupted or failed executions, delayed or duplicate events, uncertain outcomes, and attempts that modified files before interruption. Do not blindly rerun potentially non-idempotent work or discard an unfinished worktree.

### 9.3 Scheduling and event-driven oversight

Routine transitions can be handled mechanically once prerequisites, scope and policy are satisfied (for example, starting an approved review after implementation). Invoke the lead for meaningful judgement: architecture discoveries, scope drift, conflicting work, unusual failures, repeated problems and reprioritisation.

No requirement to continuously poll every worker with an expensive model, keep every lead actively generating, or create a model session for each routine notification. Use appropriate event routing, batching and refresh strategies while preserving prompt attention to consequential blockers.

The scheduling layer must be able to prevent new dispatches, drain or safely interrupt active work when requested, and resume or reconcile execution appropriately. The user should understand what is still running and what will happen next.

## 10. AI provider, model and subscription-aware allocation

AE should understand which AI providers and accounts are available within the current environment, their supported capabilities, user preferences and configured constraints.

### 10.1 Provider independence

A workflow defines what is needed, not an assumption that every stage must use one specific provider. Support approved integrations with the user's available coding agents, including Claude, Codex and GitHub Copilot, subject to their actual supported authentication, billing, permission and execution interfaces.

Do not require a custom model harness or recreate provider capabilities unnecessarily. Use supported programmatic interfaces where feasible. Make missing or unsupported functionality explicit and evaluate the implications before substituting an integration.

### 10.2 Configurable defaults and intelligent routing

Support default provider, model and reasoning effort per environment, project, workflow, role or stage as appropriate.

Within authorised limits, the lead can choose or recommend a more suitable model based on complexity, quality, risk, speed, available capacity and usage. Retain the ability to enforce a specific model or provider when the user requires it.

The objective is effective use of all relevant paid or approved capacity, not simply choosing the lowest possible cost or consuming the preferred provider by default. A user may prefer one provider for interactive planning while making meaningful use of another subscription for implementation, review or independent validation.

Use examples with fictional account and allowance details in shared specifications. Real subscription limits and credentials belong in the user's approved private configuration.

### 10.3 Resource and budget protection

Where supported, surface available subscription or metered usage, rate limits, resets, cost and remaining capacity. Distinguish verified provider information from configured limits or estimates. Never invent remaining allowances or claim exact billing when the information is unavailable.

Support limits such as background concurrency and budget constraints, and protect capacity for high-value interactive lead work. Explain provider selection, substitutions or escalations when useful, and request approval for actions outside configured authorisations.

Do not conflate subscription access with permission to use a programmatic SDK or assume equal billing across interfaces. Make authentication, entitlements, metered charges and organisation restrictions explicit. Never pool accounts, credentials, data or budgets across unauthorised environments.

## 11. Local-first environments, privacy and eventual infrastructure

### 11.1 Independent local operation

AE should support an independent installation on macOS and Windows, with a consistent core workflow and UI. It must not require administrator access, a container platform, mandatory external AE hosting, home networking or remote devices for basic use.

Support approved executable locations and clear installation prerequisites. Respect platform and organisational software policies. If a needed provider, installation or integration is blocked, report the limitation rather than attempting to bypass controls.

Separate platform-specific behaviour and dependencies from core project, orchestration and UI logic. Preserve cross-platform safety and compatibility while avoiding unproductive duplication of tests and integration work.

### 11.2 Personal and professional isolation

Personal and client or employer environments must have distinct project data, files, conversations, provider credentials, configuration, integrations, task information and execution histories.

Professional execution and data stay within approved environments and tool policies. Personal remote access, home infrastructure and personal subscriptions must not implicitly receive professional information, credentials or workloads. Do not sync or publish confidential material to external systems without appropriate authorisation. The public AE repository contains only safe, invented examples and no confidential records or personal configuration.

The product can present similar capabilities in both environments without requiring a single central installation or shared project database.

### 11.3 Optional remote access and always-on availability

The eventual personal experience includes authenticated remote access to project leads and an inbox at any time, including from a phone, with support for continued coordination and work when an execution device becomes unavailable.

A locally running application cannot promise access to live agents while its only host is asleep or offline. The product should explicitly report availability and, where an authorised always-on Coordinator is present, allow work and messages to be held durably until a suitable worker is available.

Later, an optional always-on coordinator and multiple execution nodes could separate lightweight persistent services and computational work. A home server may host coordination while a more capable laptop runs demanding development workloads. Do not impose this topology, a particular hardware purchase, or distributed infrastructure on the initial local product.

Remote access must be authenticated, authorised and appropriate for its environment. It must not become an implicit public endpoint.

### 11.4 Laptop operating modes (follow-on)

The user's everyday computer remains a personal laptop, not permanently dedicated compute. Support the following intended operating modes when device-aware scheduling is introduced:

- **Personal:** explicitly selected. Stop dispatching work to this device, safely drain or interrupt as appropriate, stop unnecessary development environments and restore normal sleep behaviour. Existing task and session state remain recoverable.
- **Development:** the user is actively working, at a desk or away from the dock. Interactive work takes priority; background execution is permitted within configurable resource limits.
- **Server:** automatically enabled by a configured, recognised dock/connection and closed-lid condition, subject to the user's chosen policy. Unattended jobs may use more available capacity, with supported keep-awake and resource controls.

Undocking does not imply personal mode: the user may continue active development elsewhere. An explicit personal override should take precedence over automatic activation until the user allows it again. Dock detection should be based on the configured docking condition, not merely AC power.

The exact trigger, supported sleep prevention method, device integration and resource policy need validation. No assumptions about closed-lid behaviour or permanently awake workloads should compromise safe portable use.

A global pause of discretionary work is distinct from pausing a single execution device. Always-on home or other essential services should not depend on laptop availability or be interrupted by AE.

## 12. Product acceptance and non-functional outcomes

The target product should be evaluated against these user-visible outcomes, rather than just whether services or integrations exist:

| Outcome | What success looks like |
|---|---|
| Frictionless entry | Select a configured project and open a contextual, message-ready lead conversation within five seconds when the service is available. |
| Conversation continuity | Return after hours or days and discuss work without manually reconstructing state or requiring the original model session to survive. |
| Non-interrupting collaboration | Multiple workers can report at once; the user's current chat, selected question and draft remain stable. |
| Bounded autonomy | Lead independently routes and sequences approved work, preserving dependencies and escalating consequential changes. |
| Workflow visibility | Inspect real stage outcomes, evidence and blockers for every active and completed worker task. |
| Direct control | Message, redirect or safely stop a worker with its work and task history preserved, and understand the actual result. |
| Discovery without execution | Discuss or park ideas without inadvertently committing substantial work. |
| Conversational backlog refinement | Ask the lead to reassess the backlog against an agreed direction, review evidence-based recommendations, and apply only authorised changes to work items and affected execution state without a specialist screen. |
| Proportionate rigor | Handle quick requests lightly, and substantial changes with appropriate scope, approvals and verification. |
| Multi-provider allocation | Configure permitted providers/model defaults and use available capacity across them without invented usage claims, unapproved charges or policy violations. |
| Professional versatility | Support both software development and analytical/delivery work, including projects without a code repository. |
| Local independence | Core AE works on supported approved Mac and Windows environments without mandatory external infrastructure. |
| Safe evolution | Preserve existing work, valid approvals, privacy and important safety behaviour during migration and upgrades. |

Reliability, performance, permission handling, provider compatibility, installation behaviour, workspace isolation and recovery should be tested with appropriate contracts and real-environment checks. Avoid broad test-matrix reduction that removes meaningful coverage; improve execution and test boundaries pragmatically based on measured behaviour.

## 13. Scope priorities and planning handoff

The target experience is intentionally broader than the next implementation increment.

Prioritise the smallest useful, end-to-end experience that proves the new direction: opening a project lead conversation quickly, communicating with a supported agent, creating or progressing work through a visible workflow, recording state and independently resolving a decision. Preserve useful existing capabilities rather than rewriting them wholesale.

The following are target capabilities but may be delivered progressively:

- Additional provider integrations and advanced allocation.
- Richer workflow authoring, cross-project inbox views and knowledge retrieval.
- External business-system integrations.
- Remote mobile access and optional always-on coordination.
- Distributed execution, host registration and laptop operating modes.

No requirement to add a distributed scheduler, vector database, home rack, new physical machine, hypervisor, hosted backend or full general-purpose terminal emulator just to demonstrate the local workflow.

Before choosing implementation details, the lead should evaluate the current codebase, supported provider interfaces, approval/permission semantics, authentication and billing, managed-device requirements, project-state migration and test strategy. Identify the smallest meaningful product slices, preserve safety-critical behaviour and record remaining decisions or assumptions.

The product direction is agreed; the implementation is not preselected.


## 14. Brand and look

The details are in [DESIGN.md](DESIGN.md).

- **Name:** ae, in small letters. There is no logo or app icon yet: the name stands by itself, set in Inter semibold.
- **The feeling:** a lot is spinning around me, and I am in control of it.
- **In the first five seconds:** what waits for me, how far each outcome is, and what landed since I was here.
- **Character:** calm, plain and quick. It shows the work instead of reporting on it, and only what needs the owner is loud.
- **Its own picture:** one block for each ticket in a stream, one thin line for each ticket in flight, and six parts for its six steps in its builder's chat.
- **Quality bar:** the craft of Linear's app on a laptop and a phone. The feel, not the brand.
- **It is wrong if:** everything shouts alike, it asks what it could decide, or the owner finds out late that work went another way.
