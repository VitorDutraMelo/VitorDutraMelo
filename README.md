<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/brand/banner-light.svg">
  <img alt="Vitor Dutra Melo — Backend Engineer. Reliable systems underneath. Thoughtful products on top." src="assets/brand/banner-light.svg" width="100%">
</picture>

I'm a **backend developer based in London**. I design and build the parts of software that people rarely see but always depend on: APIs, data models, authentication and the tests that keep them honest. I work mostly with **Node.js, TypeScript and PostgreSQL**.

Alongside that, I build my own products end to end. The largest is **THE VILAGE**, an independent game in active development.

[LinkedIn](https://www.linkedin.com/in/vitordutramelo) · [Email](mailto:vitordutra1125@gmail.com) · [THE VILAGE](https://the-vilage.pages.dev)

<br>

## Now

- **The Club** — developing the backend for a social fitness platform: Express.js, Prisma, JWT and integration tests.
- **BabyTracker** — backend contributor in a cross-functional team (Backend, Android, iOS, Web) at Escola Nova Era Tech. JWT authentication in Node.js and TypeScript, with four merged pull requests, working in Agile/Scrum.
- **THE VILAGE** — designing and engineering my own game, below.

<br>

## THE VILAGE

<a href="https://the-vilage.pages.dev"><img src="assets/the-vilage/key-art.jpg" alt="THE VILAGE key art: a pixel-art medieval village at dusk. Change your habits. Build your village. Live your adventure." width="100%"></a>

**_Your Real-Life Journey. Your Fantasy World._**<br>
A cosy medieval pixel-art game in which the habits you keep in real life become quests, and every quest you complete helps a small village grow.

#### The game

- A village that grows through real construction work, placeable cottages, paths and decorations
- Progression driven by real habits, scheduled by day of the week
- Farming, and animal husbandry in a stable (chickens, sheep, cows)
- An economy of gold, silver and XP with daily anti-abuse limits
- Resource gathering, a warehouse, crafting and an inventory with weight
- Villagers, families, a guild of workers and a guiding Elder
- A world map with six regions to explore, and real-time PvE combat
- Weekly village defence tied to your habit goal
- Seasons and monthly festivals on the British calendar

#### The engineering

- TypeScript, React and Phaser, built with Vite
- Installable, offline-first PWA for desktop and mobile
- Local-first persistence in IndexedDB with a versioned save schema, JSON backup and restore
- Idempotent economy ledger, so nothing is paid twice
- **1,815 automated tests** across 149 files, all passing (Vitest and Testing Library)
- 74 architecture decision records
- Interface in British English and Brazilian Portuguese
- Deployed on Cloudflare Pages

<table>
<tr>
<td width="68%"><img src="assets/the-vilage/village-desktop.jpg" alt="THE VILAGE on desktop: the central village with a timber house, a watchtower, a farm plot, villagers and the Elder around a campfire" width="100%"></td>
<td width="32%"><img src="assets/the-vilage/village-mobile.jpg" alt="THE VILAGE on a phone: the same village in portrait layout with the bottom navigation bar" width="100%"></td>
</tr>
<tr>
<td align="center"><sub>Desktop</sub></td>
<td align="center"><sub>Mobile</sub></td>
</tr>
</table>

**[Play in your browser](https://the-vilage.pages.dev)** · [Instagram](https://www.instagram.com/thevilagegame/) · <sub>The source code is private. Screenshots are from the game in development.</sub>

<br>

## Selected engineering work

Each project was chosen to show a different side of how I work.

**[Link Analytics](https://github.com/VitorDutraMelo/link-analystics)**<br>
URL shortener and click-analytics API: layered architecture, ownership-scoped queries, rate limiting, full OpenAPI contract.<br>
<sub>TypeScript · Express 5 · PostgreSQL · Prisma · Zod · Vitest</sub>

**[Payment & Wallet API](https://github.com/VitorDutraMelo/payment-wallet-api)**<br>
Wallets, deposits and transfers, with both sides of a transfer written in one database transaction and balance limits enforced.<br>
<sub>Node.js · Express · PostgreSQL · Prisma · JWT · Swagger</sub>

**[Transaction Statistics API](https://github.com/VitorDutraMelo/Desafio_ITAU)**<br>
Real-time statistics over a sliding time window, validation rules and unit and controller tests.<br>
<sub>Java 21 · Spring Boot 3 · Gradle · JUnit · OpenAPI</sub>

**[ShiftMark](https://github.com/VitorDutraMelo/shiftmark)**<br>
Offline-first PWA for shift workers: clock-in, schedules, earnings, PDF invoices, encrypted backups; tested and deployed by CI.<br>
<sub>React · TypeScript · IndexedDB (Dexie) · jsPDF · GitHub Actions</sub>

**[Nova Era Tech Backend Challenges](https://github.com/VitorDutraMelo/Desafios-Nova.Era.Tech)**<br>
Fifteen backend challenges, from SQL and MongoDB modelling to NestJS, Docker Compose, mocking and multi-service architecture.<br>
<sub>Node.js · NestJS · MySQL · MongoDB · Docker · Jest</sub>

<br>

## Toolbox

**Backend** — Node.js, TypeScript, Express, NestJS, Java with Spring Boot<br>
**Data** — PostgreSQL, MySQL, SQLite, MongoDB, Prisma, IndexedDB<br>
**Quality** — Vitest, Jest, Supertest, JUnit, Testing Library, ESLint<br>
**Delivery** — Git, Docker, GitHub Actions, Cloudflare Pages, GitHub Pages<br>
**Product** — React, Vite, Progressive Web Apps, Phaser

<br>

## How I work

- **Contracts first.** I decide on validation, error formats and status codes before I write the handlers.
- **Tests that guard behaviour.** I test the rules that would cost money or trust if they broke, such as balances, ownership and save data.
- **Decisions written down.** I keep architecture decision records and changelogs so the reasoning lasts longer than the code.
- **AI-assisted, human-owned.** I use Claude and ChatGPT to support implementation, architecture exploration, documentation, testing and debugging. The product and technical decisions are mine, and I review, test and validate everything that reaches the codebase.

<br>

<p align="center"><sub>Vitor Dutra Melo · London, United Kingdom</sub></p>
