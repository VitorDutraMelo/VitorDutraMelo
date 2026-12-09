<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/brand/hero-light.svg">
  <img alt="Vitor Dutra Melo — Backend Developer, London. An animated request trace flows from a client through an API, authentication and domain services to PostgreSQL and back." src="assets/brand/hero-light.svg" width="100%">
</picture>

I build the parts of software that people rarely see and always depend on: **APIs, data models, business rules and the tests that keep them honest**. I work mainly in **Node.js and TypeScript on PostgreSQL**, with Python and Java where they fit, and I ship real products on top of those foundations.

[LinkedIn](https://www.linkedin.com/in/vitordutramelo) &nbsp;·&nbsp; [Email](mailto:vitordutra1125@gmail.com) &nbsp;·&nbsp; London, United Kingdom

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/divider-dark.svg">
  <img alt="" src="assets/brand/divider-light.svg" width="100%">
</picture>

## Core strengths

**Backend and REST APIs**: Node.js and TypeScript with Express and NestJS, plus Java with Spring Boot. Validation with Zod, JWT authentication, consistent error contracts and OpenAPI documentation.

**Business logic**: Wallet transfers, sales with stock control, idempotent ledgers and rule-heavy domains where correctness costs money or trust.

**Databases**: PostgreSQL with Prisma, migrations and transactions. Also MySQL, SQLite and MongoDB, and IndexedDB for local-first apps.

**Python**: Data-processing and analysis services with a typed domain model, command-line tooling and pytest.

**Automated testing**: Vitest, Jest, Supertest, JUnit and pytest, aimed at the rules that matter rather than at coverage numbers.

**CI/CD and delivery**: GitHub Actions pipelines that test, build and deploy, plus Docker, Cloudflare Pages and GitHub Pages.

**Architecture and system design**: Layered services (routes, controllers, services, repositories), contract-first APIs and written architecture decision records.

## Selected backend work

**[Link Analytics](https://github.com/VitorDutraMelo/link-analystics)**: URL shortener and click-analytics API.<br>
Layered architecture, cryptographically random short codes, ownership-scoped queries, Helmet and rate limiting, a full OpenAPI contract, and Vitest with Supertest.<br>
<sub>TypeScript · Express 5 · PostgreSQL · Prisma · Zod · JWT</sub>

**[Payment & Wallet API](https://github.com/VitorDutraMelo/payment-wallet-api)**: Digital wallets with deposits and transfers.<br>
Both sides of a transfer are written in one database transaction, with balance limits, self-transfer protection and Swagger documentation.<br>
<sub>Node.js · Express · PostgreSQL · Prisma · JWT · Zod</sub>

**[TaskFlow API](https://github.com/VitorDutraMelo/taskflow-api)**: Task management API with email notifications.<br>
CRUD with validation, an integration with Mailgun, OpenAPI documentation and an automated test suite for the full flow.<br>
<sub>TypeScript · Express · Prisma · SQLite · Mailgun · Vitest</sub>

**[Transaction Statistics API](https://github.com/VitorDutraMelo/Desafio_ITAU)**: Real-time statistics over a sliding time window.<br>
Validation rules, a global exception handler, Actuator health and metrics, and unit and controller tests.<br>
<sub>Java 21 · Spring Boot 3 · Gradle · JUnit · OpenAPI</sub>

**[ShiftMark](https://github.com/VitorDutraMelo/shiftmark)**: Product engineering, shipped.<br>
An offline-first app for shift workers covering time clock, schedules, earnings, numbered PDF invoices and encrypted backups. It is tested and deployed by GitHub Actions on every push.<br>
<sub>React · TypeScript · IndexedDB (Dexie) · jsPDF · Vitest · GitHub Actions</sub>

## How I build

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/pipeline-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/brand/pipeline-light.svg">
  <img alt="Six stages, lit one after another: contract, domain, data, tests, CI/CD and product." src="assets/brand/pipeline-light.svg" width="100%">
</picture>

- **Contracts first.** I settle routes, validation, status codes and error formats before writing handlers.
- **Rules live in services.** Controllers stay thin, and the business logic stays testable without HTTP or a database.
- **Tests guard behaviour.** I test balances, ownership, idempotency and saved data first.
- **Decisions are written down.** Changelogs and architecture decision records keep the reasoning next to the code.
- **AI-assisted, human-owned.** I use Claude and ChatGPT to support implementation, architecture exploration, documentation, testing and debugging. The decisions are mine, and I review, test and validate everything that reaches the codebase.

## Currently

- **The Club**: building the backend for a social fitness platform with Express.js, Prisma, JWT and integration tests.
- **BabyTracker** (Escola Nova Era Tech): backend contributor in a cross-functional Backend, Android, iOS and Web team. JWT authentication in Node.js and TypeScript, with four merged pull requests, working in Agile/Scrum.

## Signature product: THE VILAGE

<a href="https://the-vilage.pages.dev"><img src="assets/the-vilage/key-art.jpg" alt="THE VILAGE key art: Change your habits. Build your village. Live your adventure." width="100%"></a>

My own product, designed and engineered end to end. It is a cosy game in which real-life habits become quests that grow a village, and it combines gamification and product thinking with serious engineering underneath.

<sub>TypeScript · React · Phaser · offline-first PWA · IndexedDB with versioned saves · idempotent economy ledger · **1,815 passing tests** · 74 architecture decision records</sub>

[Play in the browser](https://the-vilage.pages.dev) &nbsp;·&nbsp; [Product showcase](https://github.com/VitorDutraMelo/the-vilage-showcase) &nbsp;·&nbsp; [Instagram](https://www.instagram.com/thevilagegame/)

## Activity

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/VitorDutraMelo/VitorDutraMelo/output/snake-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/VitorDutraMelo/VitorDutraMelo/output/snake-light.svg">
  <img alt="My contribution graph being eaten by a snake, regenerated daily by a GitHub Actions workflow in this repository." src="https://raw.githubusercontent.com/VitorDutraMelo/VitorDutraMelo/output/snake-light.svg" width="100%">
</picture>

<sub>Regenerated every day by a GitHub Actions workflow in this repository.</sub>

## Beyond the code

I care about software that is honest with its users: clear rules, no surprises with their data, and features that do what they say. Building my own products keeps me close to the whole journey, from the database schema to the moment someone opens the app.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/divider-dark.svg">
  <img alt="" src="assets/brand/divider-light.svg" width="100%">
</picture>

<p align="center"><sub>Vitor Dutra Melo · Backend Developer · London</sub></p>
