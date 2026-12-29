# AE — Agentic Workflows

**A personal agentic workspace for getting professional work done.**

AE gives its user an on-demand relationship with a project lead who understands their work, helps them think through ideas, plans and coordinates delivery, and manages a team of AI agents. It combines conversational collaboration with predictable workflows, persistent task state, transparent execution and meaningful human control.

Software engineering is a central use case, but AE also supports data engineering, testing and validation, analytical work, research, documentation, meeting preparation and professional task management.

The product specification is in [PRODUCT.md](PRODUCT.md). These documents describe the agreed target product, not a claim that every capability is implemented today.

To install, upgrade and use AE as it is today, see [Using ae](docs/using-ae.md). To update it, close the app first, then run `./update.sh` in the folder with AE's code (on Windows, in PowerShell: `powershell -ExecutionPolicy RemoteSigned -File .\update.ps1`). If an update turns out broken, close the app and run `./update.sh --back` there to go back (on Windows: `powershell -ExecutionPolicy RemoteSigned -File .\update.ps1 -Back`).

## The experience

Open AE, choose a project and start talking to its lead within five seconds.

- Explore an idea without needing to write a specification first or accidentally initiate development.
- Ask where a project stands, what is blocked, or what should happen next.
- Approve a direction and let the lead decompose, prioritise, sequence and delegate the work.
- Observe agents working through clearly defined workflow stages, with access to their activity, changes, tests and outputs.
- Intervene directly in a worker's task or ask the lead to investigate, redirect or safely pause work that is going off course.
- Resolve outstanding questions and approvals in a dedicated inbox, without interrupting a separate conversation with the lead.
- Review evidence and completed deliverables, with decisions and task history preserved for later.

The lead is a continuous project relationship, not one indefinitely growing model conversation. It retains its role, preferences and project context even as underlying sessions are resumed, replaced or compacted.

## Product direction

### AE owns the experience

AE is a dedicated, local-first application with a responsive browser-based interface for macOS, Windows and, when remote access is enabled, mobile use. The CLI remains valuable for launching AE, automation and agent-facing commands.

AE's direction is to move away from deep cmux and VS Code integrations as requirements for agent orchestration. Instead of making a terminal responsible for opening, messaging, monitoring and closing agents, AE should manage agent sessions through supported programmatic interfaces and expose their activity directly.

Users may still open their code in an editor or use a terminal independently. Native agent CLI attachment is not a required feature. Live agent activity, direct intervention, permission handling and execution logs must remain visible in AE itself.

This is a change in the product's integration boundary, not a mandate to discard existing capabilities or rebuild everything at once.

### The lead makes engineering decisions; AE makes execution reliable

The lead owns the plan and uses judgement to establish dependencies, identify conflicting work, prioritise and route tasks, assess progress, investigate exceptions and adapt within the agreed scope.

AE owns persistent task state, workflow transitions, execution attempts, scheduling constraints, decisions, events and delivery of messages. Routine, eligible transitions should not require a new AI decision; unexpected findings and meaningful trade-offs should reach the lead.

### Workflows are reusable and observable

AE provides opinionated default workflows and allows users to create their own. A workflow defines stages, roles, skills, preferred models, dependencies, approvals, required evidence, completion criteria and exception handling.

For example, a standard development workflow follows:

**Build → Review → Fix findings → Second review → Final fixes → Done**

Work gets one review. The second review and the final fixes are only for risky work, when the first review finds a way to lose work or data, expose secrets, or merge or delete the wrong thing.

Individual stages are tracked, findings and evidence are retained, and any permitted skips or approved deviations are explicit. A frontend design workflow may instead include discovery, working visual alternatives, user selection, implementation and visual validation.

### AI resources are shared intelligently

AE supports multiple available AI providers and accounts within a configured environment. It should use preferred models for appropriate work, balance capacity across subscriptions and allowances, protect interactive lead availability, and allow intelligent escalation within user-defined limits.

Users can prescribe providers or models when needed. AE must not assume access to a subscription, fabricate remaining allowance, exceed an approved budget, or silently substitute credentials or billing arrangements.

### Local-first; remote when appropriate

AE should be usable on a single approved Mac or Windows machine without mandatory external AE infrastructure, administrator access or containers. Personal environments may later support authenticated remote access, always-on coordination and additional compute workers.

Professional workspaces, credentials, data and execution histories remain within their approved environments. No personal or employer-specific project data, credentials, internal records or proprietary material should be committed to AE's public repository.

### AE works alongside existing systems

A project is a workspace, not necessarily a Git repository. It may contain repositories, documents, data, reports and external work items.

AE can manage its own work and execute against existing systems such as GitHub or Jira without duplicating their entire backlogs. External systems may remain the authoritative business record; AE owns the detailed execution of the work it coordinates.

## What AE is not

- A terminal multiplexer, editor, or native CLI replacement for every AI provider.
- A new general-purpose calendar, household or personal administration assistant.
- A replacement for existing agent harnesses, GitHub, Jira, or other established systems of record.
- An unbounded autonomous agent that treats exploratory conversation as authorisation to implement.
- A platform that assumes cloud hosting, remote access, distributed execution or any specific homelab is necessary to get started.

## Building AE

Prioritise a compelling end-to-end product experience on one machine: project-aware lead conversations, manageable agent execution, durable workflows and task state, independent decisions, and visibility into ongoing work.

Preserve the reliable capabilities that already exist, including worktree isolation, safe Git operations, human approvals, permissions, privacy boundaries and provider integration contracts. Move towards the target incrementally, validating a small working product slice before committing to broader architectural changes.

Cross-platform support remains a requirement. Keep platform-specific behaviour isolated, use supported provider interfaces, validate actual managed-device constraints, and avoid multiplying implementation and test effort unnecessarily.

Remote access, compute routing across devices, device operating modes and always-on home infrastructure are part of the target direction, but are follow-on work once the core local experience is useful.

Implementation choices, migration sequencing, compatibility, authentication and billing constraints are to be investigated and planned by the lead. See [PRODUCT.md](PRODUCT.md) for the agreed product requirements and scope boundaries.
