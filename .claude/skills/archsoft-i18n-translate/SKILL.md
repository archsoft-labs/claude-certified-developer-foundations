---
name: archsoft-i18n-translate
description: >
  Translates content from any source (HTML, Markdown, plain text, JSON, code
  comments, etc.) to any target language while preserving structure, formatting,
  and non-translatable elements. Produces natural, fluent translations that read
  as if written by a native speaker. Model-agnostic design works with any AI
  backend (Claude, Ollama, LLM CLI, or custom command). Output is saved as a
  file with the original name plus language suffix (e.g., document-pt-br.html).
  Use when the user wants to translate content to another language.
  Trigger phrases: "translate to X", "translate this", "translate to french",
  "translate to portuguese", "traduzir para X", "traduzir para inglês",
  "translate to pt-br", "translate to zh-CN", "traduza isso".
  DO NOT trigger for: summarization, content extraction, or renaming files.
author: Ricardo de Luna Galdino
version: 1.3.1
updated: 2026-12-04
license: MIT
repository: https://github.com/archsoft/skills
allowed-tools: Bash, Read, Write, Glob, AskUserQuestion
---

# archsoft-i18n-translate

Professional-grade content translation for multiple formats with structure preservation.

## Overview

| Aspect | Description |
|--------|-------------|
| **Purpose** | Translate content while preserving format integrity |
| **Input** | HTML, Markdown, JSON, YAML, source code, plain text |
| **Output** | `[original-name]-[locale].[ext]` |
| **Backend** | Model-agnostic (Claude, Ollama, LLM CLI, custom) |

## How It Works

The skill operates in two modes:

### Marker Mode (Default)

Without configuration, outputs text with `[LANG]` markers. The calling AI agent translates these markers in a second pass:

```
[pt-br] Hello, welcome to our platform.
```

### Direct Translation Mode

With an AI backend configured, translates directly via CLI:

```bash
# Using Claude CLI
export ARCHSOFT_TRANSLATE_BACKEND=claude
python translate.py file.md --lang pt-br

# Using Ollama
export ARCHSOFT_TRANSLATE_BACKEND=ollama
export ARCHSOFT_TRANSLATE_MODEL=llama3.2
python translate.py file.md --lang pt-br

# Using custom command
export ARCHSOFT_TRANSLATE_COMMAND='my-ai --to {lang} "{text}"'
python translate.py file.md --lang pt-br
```

## Quick Start

```bash
# File input
python <skill-path>/scripts/translate.py document.md --lang pt-br

# Multiple files
python <skill-path>/scripts/translate.py *.html --lang fr

# Direct text (interactive naming)
python <skill-path>/scripts/translate.py --text "Hello world" --lang ja
```

## Language Support

Specify target language by locale code, full name, or native name:

| Type | Examples |
|------|----------|
| Locale | `pt-br`, `zh-CN`, `fr`, `ja`, `de`, `es-MX`, `ko`, `ru` |
| English name | `portuguese`, `french`, `japanese`, `german`, `spanish` |
| Native name | `português`, `français`, `日本語`, `deutsch`, `español` |

## Input Sources

### File-Based Translation

```bash
python <skill-path>/scripts/translate.py path/to/file.html --lang pt-br
```

**Behavior:**
- Output: Same directory as source
- Naming: `[original-name]-[language].[ext]`
- Auto-detects format from extension and content

**Examples:**

| Input | Output |
|-------|--------|
| `article.html` | `article-pt-br.html` |
| `readme.md` | `readme-fr.md` |
| `config.json` | `config-zh-CN.json` |
| `app.py` | `app-de.py` |

### Direct Input Translation

For pasted content without a file source:

```bash
python <skill-path>/scripts/translate.py --text "Your content here" --lang es
```

**Interactive flow:**

1. **Name suggestion** — Derived from content analysis or user prompt
2. **Location prompt** — Current directory or custom path
3. **Confirmation** — Before writing output

```
$ python translate.py --text "Hello, welcome to our platform." --lang pt-br

============================================================
Sugestão de nome: hello-welcome-to-our-platform-pt-br.txt
============================================================

Opções:
  1. Salvar na pasta atual como: hello-welcome-to-our-platform-pt-br.txt
  2. Especificar outro nome
  3. Especificar outro caminho completo

Escolha (1/2/3) ou pressione Enter para opção 1: 2
Digite o nome do arquivo: welcome-message
Digite o caminho completo: ./translations/

✓ Traduzido: ./translations/welcome-message-pt-br.txt
```

## Translation Rules

### Preserved Elements (Never Translated)

| Category | Examples |
|----------|----------|
| URLs | `https://example.com`, `http://api.service.io/v1` |
| Email addresses | `user@domain.com`, `contact@company.org` |
| File paths | `./images/photo.png`, `/usr/local/bin`, `C:\Program Files` |
| Code blocks | ```` ```python ... ``` ````, `inline code` |
| HTML/XML tags | `<div class="container">`, `<img src="...">` |
| JSON/YAML keys | `"userName":`, `apiEndpoint:`, `config.settings` |
| Identifiers | Variable names, function names, class names |
| Technical IDs | UUIDs, SHA hashes, API keys, tokens |
| Placeholders | `{name}`, `%s`, `${var}`, `%(key)s`, `:param` |
| Image/media refs | `![alt](path)`, `<img src="...">`, `src="..."` |

### Kept-but-Marked Elements (Foreign Terms in Italic)

Some technical terms are **kept in the source language** (not translated) because they have no established equivalent in the target language — but they are **foreign words** to the reader and must be marked typographically. Use *italic* for these terms; never quotation marks.

**Applies to:** Markdown and plain text output. In HTML, wrap the term in `<em>`.

**Which terms qualify — pure foreignisms only:**

| Mark with italic | Leave as plain text |
|------------------|---------------------|
| Terms with no established target-language equivalent, used as-is from the source language | Loanwords already naturalized in the target language |
| *temperature*, *zero-shot*, *one-shot*, *multi-shot*, *few-shot*, *extended thinking*, *streaming*, *polling*, *multi-turn*, *top_p*, *top_k*, *workflow*, *handoff*, *checkpoint*, *carry-back*, *downstream*, *runtime* | prompt, token, pipeline (already naturalized in pt-BR technical writing) |

**When unsure whether a term is naturalized:** if a native technical writer would use the word without explaining it, it is naturalized — leave it plain. If they would explain or gloss it on first use, it is a foreignism — italicize it.

**Where to apply:**

| Position | Rule |
|----------|------|
| Body text (running prose: paragraphs, table cells, callout/blockquote bodies) | Italicize **every occurrence**, not just the first |
| Terms already inside **bold** | Combine: `***Zero-shot***` renders bold+italic |
| Headings (`#`, `##`, …) | **No italic** — keep terms plain |
| Subtitle/taglines and list-of-topics blocks | **No italic** — keep terms plain |
| Link text (e.g., a table of contents) | **No italic** — avoid mixed styling in navigation |
| Code blocks, inline code, URLs, identifiers | Never (already preserved untouched) |

**Recommended application (default rule):** italicize foreign terms (*few-shot*, *extended thinking*, *streaming*, *workflow*, *handoff*, etc.) **only in running body text/paragraphs**, keeping them plain in headings, list-of-topics blocks and link text. When reviewing an existing translation, apply this default unless the user asks for a different scope (e.g., italic everywhere, or no italic at all).

**Why italic and not quotes:** quotation marks add visual noise at every occurrence and read as scare quotes; italic is the standard typographic convention for foreign words and stays readable even for terms repeated many times.

**Example (pt-BR):**

```markdown
<!-- Input -->
Run the task at temperature 0, then switch from zero-shot to multi-shot.

<!-- ✅ Correct output -->
Execute a tarefa com *temperature* 0 e depois passe de *zero-shot* para *multi-shot*.

<!-- ❌ Avoid quotes -->
Execute a tarefa com "temperature" 0 e depois passe de "zero-shot" para "multi-shot".
```

### Translated Elements

| Category | Examples |
|----------|----------|
| Natural language | Paragraphs, headings, list items, table cells |
| Code comments | `# This function...`, `// Initialize the...` |
| Docstrings | `"""Process user input..."""` |
| Accessibility attrs | `alt`, `title`, `aria-label`, `aria-description` |
| User-facing strings | JSON values, configuration labels |
| Markdown content | Text, link text, image alt text |

## Naturalness Guidelines (Anti-Calque Rules)

**Never translate English idioms and constructions literally.** A literal rendering that is grammatically valid in the target language can still read as unnatural or ambiguous to a native speaker. Prefer the construction a native speaker would actually use, even if it diverges from the source wording.

### Common English → Portuguese (pt-BR) Calques to Avoid

| English construction | ❌ Literal (avoid) | ✅ Natural pt-BR |
|----------------------|--------------------|--------------------|
| "it helps to know..." | "ajuda saber..." | "é importante entender...", "vale a pena saber...", "convém conhecer..." |
| "it makes sense to..." | "faz sentido..." (as opener) | "vale a pena...", "o recomendado é...", "é razoável..." |
| "you want to..." (impersonal) | "você quer..." (overuse) | "o ideal é...", "busque...", "procure..." |
| "this is why..." | "é por isso que..." (repeated) | "por isso...", "essa é a razão pela qual...", vary or omit |
| "the X of Y" (long chains) | "o X do Y do Z..." | restructure: "Y Z: X" or split into shorter phrases |
| "whether X" | "se X" (ambiguous) | "se X ocorre" / "quando X" / restructure to avoid the dangling "se" |
| "allows you to..." | "permite você..." | "permite que você...", "possibilita..." |

### General Principles

1. **Read the sentence aloud in the target language.** If a native speaker would pause, re-read, or find it odd, rewrite it.
2. **Restructure freely.** English favors compact noun chains and impersonal constructions; Portuguese favors explicit subjects, verbs, and connectors. Splitting or restructuring sentences is expected, not a fidelity loss.
3. **Implicit subjects must surface.** English drops subjects ("helps to know"); Portuguese needs them explicit ("é importante entender", "convém saber").
4. **Vary connectors.** English reuses "this is why", "so", "which" heavily; repeating the literal equivalent ("é por isso que", "então", "o que") reads mechanical in Portuguese.
5. **When in doubt, simplify.** A shorter, direct sentence in the target language beats a faithful but convoluted one.

### Other Languages

The same principle applies to every target language: identify the idioms of the source language that do not map directly, and always choose the target-language-native construction. When translating from Portuguese to English, watch for the reverse calques ("é importante entender" → avoid stilted "it is important to understand" overuse; prefer "understanding X matters" or direct imperatives).

## Format-Specific Behavior

### HTML / XML

```html
<!-- Input -->
<p>Welcome to our <a href="https://example.com">platform</a>.</p>
<img src="./logo.png" alt="Company logo">

<!-- Output (pt-br) -->
<p>Bem-vindo à nossa <a href="https://example.com">plataforma</a>.</p>
<img src="./logo.png" alt="Logo da empresa">
```

**Preserves:** All tags, attributes, `src`, `href`, `class`, `id`, `style`
**Translates:** Text nodes, `alt`, `title`, `aria-*` attributes

### Markdown

```markdown
<!-- Input -->
# Getting Started

Read the [documentation](https://docs.example.com) for details.

![Architecture diagram](./arch.png)

<!-- Output (fr) -->
# Premiers pas

Lisez la [documentation](https://docs.example.com) pour plus de détails.

![Diagramme d'architecture](./arch.png)
```

**Preserves:** Code blocks, URLs, file paths, frontmatter keys
**Translates:** Headings, paragraphs, link text, image alt text, specific frontmatter fields (`title`, `description`, `summary`, `excerpt`)

### JSON / YAML

```json
// Input
{
  "appName": "My Application",
  "version": "1.0.0",
  "description": "A tool for productivity",
  "settings": {
    "theme": "dark",
    "language": "en"
  }
}

// Output (ja) — keys preserved, values translated
{
  "appName": "My Application",
  "version": "1.0.0",
  "description": "生産性向上のためのツール",
  "settings": {
    "theme": "dark",
    "language": "en"
  }
}
```

**Preserves:** All keys, structure, non-string values, technical values
**Translates:** User-facing string values only

### Source Code

```python
# Input
def calculate_total(items):
    # Sum all item prices
    return sum(item.price for item in items)

# Output (es) — code preserved, comment translated
def calculate_total(items):
    # Suma todos los precios de los artículos
    return sum(item.price for item in items)
```

**Preserves:** All syntax, identifiers, strings in code, logic
**Translates:** Comments, docstrings

### Plain Text

Line-by-line translation with preserved line breaks and formatting.

## Output Specification

| Property | Value |
|----------|-------|
| **Location** | Source file directory (file input) or user-specified path (direct input) |
| **Filename** | `[original-name]-[language].[ext]` |
| **Encoding** | UTF-8 |
| **Structure** | Identical to source |

## Translation Quality Standards

- **Fluency:** Natural, native-speaker phrasing
- **Cohesion:** Logical flow between sentences and paragraphs
- **Accessibility:** Clear vocabulary for non-specialists
- **Fidelity:** Preserved tone, register, and technical accuracy
- **Consistency:** Uniform terminology throughout document

## Command Reference

```
usage: translate.py [-h] --lang LANG [--text TEXT] [--output OUTPUT]
                    [--format FORMAT] [--name NAME] [files ...]

positional arguments:
  files                 Files to translate

options:
  -h, --help            show this help message and exit
  --lang LANG, -l LANG  Target language (required)
  --text TEXT, -t TEXT  Direct text input instead of file
  --output OUTPUT, -o OUTPUT
                        Output directory (for direct text input)
  --format FORMAT, -f FORMAT
                        Force format: html, markdown, json, yaml, text, code
  --name NAME, -n NAME  Output filename (for direct text input)
```

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| Python | 3.8+ | Runtime |
| beautifulsoup4 | 4.9+ | HTML parsing |
| markdown-it-py | 2.0+ | Markdown parsing (optional) |

```bash
pip install beautifulsoup4 markdown-it-py
```

**AI Backend (optional):** Any CLI tool that accepts prompts and returns translations.

## Backend Configuration

### Marker Mode (Default)

No configuration needed. Outputs `[LANG]` markers for the calling agent to translate.

### Claude CLI

```bash
export ARCHSOFT_TRANSLATE_BACKEND=claude
```

Requires: `claude` CLI installed from https://claude.ai/code

### Ollama

```bash
export ARCHSOFT_TRANSLATE_BACKEND=ollama
export ARCHSOFT_TRANSLATE_MODEL=llama3.2  # or any Ollama model
```

Requires: `ollama` CLI installed from https://ollama.ai

### LLM CLI (simonw)

```bash
export ARCHSOFT_TRANSLATE_BACKEND=llm
export ARCHSOFT_TRANSLATE_MODEL=gpt-4  # or any LLM model
```

Requires: `llm` CLI installed via `pip install llm`

### Custom Command

```bash
export ARCHSOFT_TRANSLATE_COMMAND='your-command --lang {lang} "{text}"'
```

Placeholders available: `{text}`, `{lang}`, `{lang_name}`, `{context}`

## Integration

### For AI Agents

When using this skill, agents should:

1. **Marker mode**: Run the script, then translate all `[LANG]` markers in the output
2. **Direct mode**: Configure backend before running

### Example: Claude Code

```bash
# Agent runs the script
python .claude/skills/archsoft-i18n-translate/scripts/translate.py file.md --lang pt-br

# Agent then translates all [pt-br] markers in the output file
```

## Examples

### Batch Translation

```bash
# Translate all Markdown files to Spanish
python translate.py docs/*.md --lang es

# Translate entire course to Portuguese
python translate.py course/*.md --lang pt-br --output translated/
```

### Pipeline Integration

```bash
# Extract, translate, and archive
python extract.py source.html | \
  python translate.py --stdin --lang fr | \
  python archive.py --output dist/
```

## Notes

- Image references (`<img src="...">`, `![alt](path)`) are preserved unchanged
- Code blocks are never translated
- JSON/YAML keys remain in original language (only values translated)
- For batch operations, each file is processed independently
- Always confirm output path when input is not from a file

## Changelog

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2025-01-15 | Initial release |
| 1.3.0 | 2026-12-03 | Added "Kept-but-Marked Elements" rule: untranslated foreign technical terms are italicized in body text (never quoted), plain in headings/subtitles/link text |
| 1.3.1 | 2026-12-04 | Made the recommended italic scope explicit: foreign terms italicized only in running body text/paragraphs (incl. table cells and callout bodies), plain in headings, list-of-topics blocks and link text; expanded example term list (*workflow*, *handoff*, *checkpoint*, *carry-back*, *downstream*, *runtime*) |

---

**Author:** Ricardo de Luna Galdino
**License:** MIT
**Repository:** https://github.com/archsoft/skills
