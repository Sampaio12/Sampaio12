![VOID — broken ring symbol](void-banner.png)

# VOID

**Software Engineering | AI Systems | Cybersecurity**

*Build. Secure. Evolve.*

---

## About

I build defensive security tools, local AI systems and automation in Python — tested, documented and designed to fail closed. My engineering rule is simple: **a system may propose, analyse and prepare, but it never takes a sensitive action on its own.** Human approval, audit trails and least privilege are built in, not bolted on.

Background, stated plainly:

- **Practice:** five years of hands-on IT work — network services, security and programming — plus production systems built and maintained in public, below.
- **Study:** an associate degree (*Tecnólogo*) in Cybersecurity (Anhanguera, 2026) and the completed certifications and courses listed in this profile. Nothing planned is presented as completed.
- **Direction:** remote work in cybersecurity, AI systems and automation, and a small portfolio of real products through **NEXUS DIGITAL SYSTEMS**.

In December 2026 this portfolio was audited end to end: **29 repositories reviewed, 589 automated tests passing** across the suites that collect tests, and **zero exposed secrets** found. Every public project below can be cloned, installed and run — each repository documents how.

Languages: Portuguese (native) · English (intermediate). Based in Brazil, working remotely.

## Areas of work and interest

- Artificial intelligence engineering and agentic systems with human oversight
- Cybersecurity engineering — defensive only
- Secure software architecture
- Advanced automation and integrations
- Backend and platform engineering
- Database architecture
- Infrastructure and DevSecOps
- Linux and systems engineering
- Applied AI research
- Open-source engineering

## Programming languages

- **Python** — primary language; standard-library first, for auditability
- **JavaScript** — web interfaces and product front ends
- **SQL** — relational data, SQLite today, PostgreSQL as the planned production target
- **HTML/CSS** — interfaces for the products below

## Frameworks and tools

Deliberately framework-light: most systems here are built on the Python standard library so behaviour stays inspectable end to end.

- Git & GitHub · GitHub Actions · Docker · Linux (including WSL)
- SQLite · REST APIs · Supabase · n8n (workflow automation)
- Design and media, used in project work: Adobe Photoshop, Adobe Illustrator, video editing

## AI and automation

- Local model inference (Ollama) and hybrid local/cloud routing
- Multi-agent orchestration with task planning and layered memory
- Retrieval with citations over local knowledge bases
- Human-in-the-loop authorization: single-use tokens, parameter fingerprinting, HMAC-chained audit
- Fail-closed design — when integrity cannot be verified, the system refuses to act
- Business automation: WhatsApp service flows, reservations and integrations (n8n + APIs)

## Cybersecurity and systems engineering

- SOC alert triage and log analysis
- Vulnerability analysis and defensive OSINT
- Prompt-injection / jailbreak detection for local AI assistants
- Incident response fundamentals
- Network security (Fortinet and Cisco training, below)
- All security work is defensive. I test only on my own systems and networks, or with explicit authorization.

## Selected projects

### Security & AI

**NOX NEXT** — *private project; no public repository, by design.*
A local, modular AI assistant built around one rule: protected operations require individual human authorization. Implemented and tested today: a persistent authorization store (single-use tokens, parameter fingerprinting), an HMAC-chained tamper-evident audit log, and a transactional outbox. A central authorization gate for the execution engines is designed and under static analysis. **221 automated tests passing.** Maturity: Beta (private).

[**ARES**](https://github.com/Sampaio12/ares) — Defensive security platform, local-first and fail-closed. AI agents propose actions, a human approves them, and every step is written to an HMAC-chained audit log. **68 automated tests passing.**

[**soc-alert-triage**](https://github.com/Sampaio12/soc-alert-triage) — Local SOC alert triage engine: deduplication, transparent scoring, MITRE ATT&CK mapping and an HMAC-chained decision ledger. **55 automated tests passing.**

[**backup-vault**](https://github.com/Sampaio12/backup-vault) — Incremental, content-addressable local backups (SHA-256) with verified restore. Pure Python, zero dependencies. **14 automated tests passing.**

[**repo-doctor**](https://github.com/Sampaio12/repo-doctor) — Audits the health of any local Git repository and scores it 0–100 across hygiene, security and documentation. Read-only: it never modifies your files. **32 automated tests passing.**

[**jailbreak-guard**](https://github.com/Sampaio12/jailbreak-guard) — Offline detector of jailbreak and prompt-injection attempts against local AI assistants — no model, no network, no API key. **16 automated tests passing.**

### Applied engineering — NEXUS DIGITAL SYSTEMS

[**SaborOS**](https://github.com/Sampaio12/saboros) — Complete restaurant management system: menu, tables and tabs, kitchen, cashier, stock, finance and reports. Pure Python + SQLite; runs offline on modest hardware. **21 automated tests passing.**

[**ServeJá**](https://github.com/Sampaio12/serveja) — Offline-first waiter app, companion to SaborOS: orders are never lost or duplicated when the connection drops mid-service. **12 automated tests passing.**

[**whatsapp-atendimento-reservas**](https://github.com/Sampaio12/whatsapp-atendimento-reservas) — WhatsApp assistant for restaurants and local businesses: menu, opening hours and structured reservations, with handoff to a human attendant (n8n + Supabase). **9 automated tests passing.**

## Education and completed training

**Formal education**

- Associate degree (*Tecnólogo*) in Cybersecurity — Anhanguera (2026)

**Completed certifications and courses** — only items actually finished:

- **Fortinet NSE 3** — Cybersecurity certification (2026), including the FortiGate 7.6 Operator badge
- **Fortinet NSE 2** — Introduction to Next Generation Firewall (2026)
- **Fortinet NSE 1** — Cybersecurity certification (2026)
- **Cisco Endpoint Security** — Cisco Networking Academy (final exam: 97/100)
- **Cisco Network Defense** — Cisco Networking Academy (final exam: 77/100)
- **Cisco Introduction to Cybersecurity** — Cisco Networking Academy
- **Hackers do Bem** — Cybersecurity, Basic level, 64 hours (certificate, 2026)
- **AI-900 – Fundamentos de IA no Azure** — Fundação Bradesco Escola Virtual (course completion certificate, 90%, 16h — *a completed course, not a Microsoft certification*)
- **AWS Educate — Introduction to Cloud 101** — course completed and passed (93.33%); *digital badge pending acceptance*
- **Microsoft Learn — SC-900 learning path** — free study path completed (*not a certification; the official exam is planned, below*)

## In progress

- **Cisco Networking Basics** — course content completed; the end-of-course survey and the final exam remain.
- **Cisco Python Essentials 1** — content studied; the module exams and the final exam remain.
- **IBM SkillsBuild — Cybersecurity Fundamentals** — enrollment in progress.

## Learning roadmap

| Area | Direction |
|---|---|
| Python & software development | Python Essentials 1 → PCEP; deeper testing and packaging practice |
| Software engineering | Architecture decision records and CI quality gates across the portfolio |
| Git & GitHub | Pull-request workflow, protected branches, releases and changelogs |
| Linux & systems administration | LPI Linux Essentials |
| Networking | Networking Basics → Cisco CCST Cybersecurity |
| Cybersecurity | CompTIA Security+ (planned); continued blue-team practice |
| Defensive security & vulnerability analysis | eJPT and BTL1 (planned); defensive tooling built in the open |
| Web development & APIs | Applied in the NEXUS products: APIs, n8n and messaging integrations |
| SQL & databases | PostgreSQL as the planned production target for NOX; SQLite remains the operational source of truth until every migration gate passes |
| Docker & infrastructure | Containerised demos and reproducible environments |
| Cloud computing | AWS Educate badges; Microsoft SC-900 exam (planned) |
| AI, ML & autonomous agents | NOX NEXT evolution; evaluation and guardrails for local models |

## Planned certifications

Planned — **none of these has been taken yet**:

- Microsoft SC-900 (official exam; study path already completed)
- Cisco CCST Cybersecurity
- PCEP — Certified Entry-Level Python Programmer
- LPI Linux Essentials
- CompTIA Security+ (priority paid certification)
- Google Cybersecurity Certificate
- eJPT (INE Security)
- BTL1 (Security Blue Team)

Planned course: English for IT 1 (Cisco Networking Academy).

## GitHub goals

- Consistent, real work in public: pull-request-based workflow on my own repositories, documented releases, and genuine contributions to third-party open source — security tooling first.
- **GitHub Achievements are a goal in progress**, pursued only through real contributions, collaboration and consistency — no bots, no spam, no farming. Current focus: Quickdraw, YOLO and Pull Shark (the PR workflow), Galaxy Brain (accepted answers in repository Discussions) and Starstruck (a repository reaching 16 stars). Nothing is claimed here before it is earned.

## Contact

- **GitHub:** [@Sampaio12](https://github.com/Sampaio12)
- **LinkedIn:** [marcelo-sampaio-58621537a](https://www.linkedin.com/in/marcelo-sampaio-58621537a)

---

*The best way to evaluate my work is to run one of my projects — each repository ships with examples and documentation.*
