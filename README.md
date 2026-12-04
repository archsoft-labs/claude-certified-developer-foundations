<div align="center">

# 📘 Claude Certified Developer — Foundations Prep Course

**Study notes and structured content for the [Claude Certified Developer — Foundations](https://anthropic-partners.skilljar.com/path/claude-certified-developer-foundations) certification path.**

[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](../../pulls)

**English** | [🇧🇷 Versão em Português](https://github.com/archsoft-labs/claude-certified-developer-foundations-ptbr)

[About](#-about) •
[Learning path](#-learning-path) •
[Contributing](#-contributing)

</div>

---

## 📖 About

This repository contains study material for the **Claude Certified Developer — Foundations** certification: a curated, Markdown-based version of the course content covering how to build production-grade applications, agents, and workflows on Claude.

Most developers start by using Claude in a chat window or sending a few API calls; that works until the code must survive production. A prompt that looked solid can fail on an untested input, a tool call can break halfway, a stream can get interrupted, an agent can run past its budget. This course builds the engineering judgment that turns a working prototype into a system that is reliable, affordable, and controllable once deployed.

> **Source:** [Claude Certified Developer — Foundations](https://anthropic-partners.skilljar.com/path/claude-certified-developer-foundations) (Anthropic partner training, Skilljar)

## 🎯 Learning objectives

By the end of this course, you'll be able to:

- Explain how Claude works at the level that affects engineering decisions: tokens, the context window as a fixed budget, sampling and non-determinism, model tiers, and SDK versus REST access patterns
- Write production-ready prompts using system prompts, XML, few-shot, and constraints — and diagnose why a prompt underperforms
- Define and implement tool schemas, construct the tool-use loop, and manage extended thinking across multi-turn work
- Build a production agent with the right orchestration, memory scope, and human-in-the-loop checkpoints for irreversible actions
- Run Claude Code under a permission model, give it durable project context, package workflows as Skills and plugins, and connect Claude to enterprise systems through MCP without leaking credentials
- Build eval suites that define "done," create test and tracing layers that catch regressions, and keep a system inside its cost, latency, and reliability budget
- Secure an integration against prompt injection, untrusted input, and exposed secrets
- Package a working build into a reusable accelerator and contribute assets back into shared infrastructure

## 🗺️ Learning path

| # | Course | Duration | Status |
|---|--------|----------|--------|
| 00 | [Course overview](00-index/index.md) | — | ✅ |
| 01 | [**MSO Foundations** — model fundamentals and technical foundations](01-mso-foundations/module-01_00-index.md) | 57 min | ✅ |
| 02 | [**Production-Grade Prompting, Agents & Tool Use**](02-prod-prompt-agents-tools/module-02_00-index.md) | 209 min | ✅ |
| 03 | **Claude Code, MCP & Integration** | 142 min | 🚧 |
| 04 | **Production Engineering, Evals & Security** | 211 min | 🚧 |
| 05 | **Accelerators & IP Contribution** | 155 min | 🚧 |

## 📋 Prerequisites

Before starting this course, we recommend completing:

- Claude 101
- Claude Code 101
- Claude Platform 101
- Claude Code in Action
- AI Fluency: Framework & Foundations
- Building with the Claude API
- Introduction to Model Context Protocol
- Model Context Protocol: Advanced Topics
- AI Capabilities and Limitations

## 👤 Who this is for

This course is for the hands-on builder who writes production code, builds agents, runs evals, and decides whether a customer's code makes it to production.

For the Portuguese (pt-BR) edition of this content, see the companion repository: [claude-certified-developer-foundations-ptbr](https://github.com/archsoft-labs/claude-certified-developer-foundations-ptbr).

## 🤝 Contributing

Contributions are welcome! Feel free to:

1. Fork the project
2. Create a feature branch (`git checkout -b feature/my-improvement`)
3. Commit your changes (`git commit -m 'Add my improvement'`)
4. Push to the branch (`git push origin feature/my-improvement`)
5. Open a Pull Request

Found a typo or outdated content? [Open an issue](../../issues/new).

## ⚠️ Disclaimer

This is an **unofficial study companion**. Course names, curricula, and trademarks belong to Anthropic. The official course is hosted at [anthropic-partners.skilljar.com](https://anthropic-partners.skilljar.com/path/claude-certified-developer-foundations). This repository is not affiliated with or endorsed by Anthropic.
