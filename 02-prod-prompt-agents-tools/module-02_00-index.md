# Module 2 · Production-Grade Prompting, Agents & Tool-use

**DEVELOPER path · 29 screens · 10 sections · 209 minutes · 9 checkpoints**

> Writing code that uses Claude is different from using Claude to write code. This module addresses everything beyond basic interactive use, including tool schemas, context management, and agent loops, so you can programmatically integrate Claude, ensure reliable output handling, and deploy a robust production solution.

## Table of Contents

| # | Section | Screens | File |
|---|---------|---------|------|
| 00 | Index (this file) | — | `module-02_00-index.md` |
| 01 | Orientation | 1 | [module-02_01-orientation.md](module-02_01-orientation.md) |
| 02 | Prompting Craft | 3 | [module-02_02-prompting-craft.md](module-02_02-prompting-craft.md) |
| 03 | Extended Thinking | 2 | [module-02_03-extended-thinking.md](module-02_03-extended-thinking.md) |
| 04 | Tool-use and Schema Design | 3 | [module-02_04-tool-use-and-schema-design.md](module-02_04-tool-use-and-schema-design.md) |
| 05 | Streaming Responses | 3 | [module-02_05-streaming-responses.md](module-02_05-streaming-responses.md) |
| 06 | Context Engineering | 3 | [module-02_06-context-engineering.md](module-02_06-context-engineering.md) |
| 07 | Agent Construction | 3 | [module-02_07-agent-construction.md](module-02_07-agent-construction.md) |
| 08 | Agent Memory | 3 | [module-02_08-agent-memory.md](module-02_08-agent-memory.md) |
| 09 | Cumulative Debug Task | 2 | [module-02_09-cumulative-debug-task.md](module-02_09-cumulative-debug-task.md) |
| 10 | Multimodal and Batch Ingestion | 3 | [module-02_10-multimodal-and-batch-ingestion.md](module-02_10-multimodal-and-batch-ingestion.md) |
| 11 | Module Wrap-up | 3 | [module-02_11-module-wrap-up.md](module-02_11-module-wrap-up.md) |

## What you will be able to do by the end

By the end of this module, you will be able to:

1. **Write production-ready prompts** using system prompts, XML tags, few-shot examples, and output constraints, and diagnose why a prompt underperforms when first-pass results miss the mark.
2. **Decide when to enable extended thinking**, calibrate its effort setting, and handle thinking blocks correctly across tool-use turns.
3. **Define and implement a tool schema** that Claude selects correctly, construct the tool-use loop, handle multi-turn message blocks, and distinguish when to use a single tool call versus multiple parallel calls.
4. **Consume a streamed response**, assemble streamed events into complete content blocks, and recover cleanly when a stream is interrupted partway through.
5. **Apply context engineering techniques** including managing the context window, compacting, clearing history between tasks, and subagent handoffs, to keep multi-turn agent sessions within budget without losing task continuity.
6. **Build a production agent** by choosing between workflow and agent patterns, wiring tools and context into a working loop, selecting a wiring path that fits your deployment constraints, and adding Human-in-the-loop (HITL) checkpoints where actions are irreversible.
7. **Manage agent memory across sessions** using persistent storage patterns and choosing the right memory scope so that agent state survives across turns without inflating context cost.
8. **Send images and PDFs to Claude** using the correct message block structure, apply the Files API for reusable assets, and submit high-volume workloads using the Message Batches API so they complete asynchronously.

## Source

URL: <https://anthropic-partners.skilljar.com/path/claude-certified-developer-foundations/production-grade-prompting-agents-tool-use/486743/scorm/3k33sihfb1tww>

Extracted from the Skilljar SCORM lesson "Production-Grade Prompting, Agents & Tool-use" (Developer path, Module 2).
