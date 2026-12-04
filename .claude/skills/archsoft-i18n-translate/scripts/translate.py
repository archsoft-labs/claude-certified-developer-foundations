#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
translate.py - Generic content translator (model-agnostic)

Translates content from various formats (HTML, Markdown, JSON, plain text, code)
to any target language while preserving structure and non-translatable elements.

Model-agnostic design: uses configurable AI backend via environment variables.
Default: outputs text with [LANG] markers for the calling agent to translate.
"""

import sys
import io

# Force UTF-8 output on Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

import argparse
import json
import os
import re
import subprocess
import shutil
from pathlib import Path
from typing import Optional, Tuple
from urllib.parse import urlparse


# Language code mappings
LANGUAGE_MAP = {
    # Locale codes
    'pt-br': 'pt-br', 'pt': 'pt-br', 'ptbr': 'pt-br',
    'zh-cn': 'zh-CN', 'zh': 'zh-CN', 'zhcn': 'zh-CN', 'chinese': 'zh-CN',
    'fr': 'fr', 'french': 'fr', 'français': 'fr', 'francais': 'fr',
    'ja': 'ja', 'japanese': 'ja', '日本語': 'ja',
    'de': 'de', 'german': 'de', 'deutsch': 'de',
    'es': 'es', 'spanish': 'es', 'español': 'es', 'espanol': 'es',
    'es-mx': 'es-MX', 'spanish-mexico': 'es-MX',
    'en': 'en', 'english': 'en', 'inglês': 'en', 'ingles': 'en',
    'it': 'it', 'italian': 'it', 'italiano': 'it',
    'ko': 'ko', 'korean': 'ko', '한국어': 'ko',
    'ru': 'ru', 'russian': 'ru', 'русский': 'ru',
    # Native names
    'português': 'pt-br', 'portugues': 'pt-br',
}

# Language display names
LANGUAGE_NAMES = {
    'pt-br': 'Brazilian Portuguese',
    'zh-CN': 'Simplified Chinese',
    'fr': 'French',
    'ja': 'Japanese',
    'de': 'German',
    'es': 'Spanish',
    'es-MX': 'Mexican Spanish',
    'en': 'English',
    'it': 'Italian',
    'ko': 'Korean',
    'ru': 'Russian',
}


def get_ai_backend() -> str:
    """Get configured AI backend from environment."""
    return os.environ.get('ARCHSOFT_TRANSLATE_BACKEND', 'marker').lower()


def get_ai_command() -> Optional[str]:
    """Get custom AI command from environment."""
    return os.environ.get('ARCHSOFT_TRANSLATE_COMMAND')


def check_command_available(cmd: str) -> bool:
    """Check if a command is available in PATH."""
    return shutil.which(cmd) is not None


def normalize_language(lang: str) -> str:
    """Normalize language input to standard locale code."""
    lang_lower = lang.lower().strip()
    return LANGUAGE_MAP.get(lang_lower, lang_lower)


def detect_format(content: str, filename: Optional[str] = None) -> str:
    """Detect content format from content or filename."""
    if filename:
        ext = Path(filename).suffix.lower()
        format_map = {
            '.html': 'html', '.htm': 'html',
            '.md': 'markdown', '.markdown': 'markdown',
            '.json': 'json',
            '.yaml': 'yaml', '.yml': 'yaml',
            '.py': 'python', '.js': 'javascript', '.ts': 'typescript',
            '.java': 'java', '.c': 'c', '.cpp': 'cpp', '.go': 'go',
            '.rs': 'rust', '.rb': 'ruby', '.php': 'php',
            '.txt': 'text', '.text': 'text',
        }
        if ext in format_map:
            return format_map[ext]

    # Content-based detection
    content_stripped = content.strip()

    # HTML detection
    if re.match(r'^\s*<\s*(html|!doctype|head|body|div|p|span)', content_stripped, re.I):
        return 'html'

    # JSON detection
    if content_stripped.startswith('{') or content_stripped.startswith('['):
        try:
            json.loads(content_stripped)
            return 'json'
        except json.JSONDecodeError:
            pass

    # Markdown detection
    if re.search(r'^#{1,6}\s+\S', content_stripped, re.M) or \
       re.search(r'\[.+\]\(.+\)', content_stripped) or \
       re.search(r'^```\w*$', content_stripped, re.M):
        return 'markdown'

    # Code detection (has common code patterns)
    if re.search(r'(def|function|class|import|from|const|let|var)\s+\w+', content_stripped):
        return 'code'

    return 'text'


def is_url(text: str) -> bool:
    """Check if text is a URL."""
    try:
        result = urlparse(text)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def is_email(text: str) -> bool:
    """Check if text is an email address."""
    return bool(re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', text.strip()))


def is_placeholder(text: str) -> bool:
    """Check if text is a placeholder pattern."""
    patterns = [
        r'^\{[^}]+\}$',           # {name}, {value}
        r'^%[sdif]$',             # %s, %d, %i, %f
        r'^\$\{[^}]+\}$',         # ${var}
        r'^%\([^)]+\)[sdif]$',    # %(name)s
        r'^:[a-zA-Z_][a-zA-Z0-9_]*$',  # :param
    ]
    return any(re.match(p, text.strip()) for p in patterns)


def should_preserve(text: str) -> bool:
    """Determine if text should be preserved (not translated)."""
    text = text.strip()

    if not text:
        return True

    # URLs
    if is_url(text):
        return True

    # Emails
    if is_email(text):
        return True

    # Placeholders
    if is_placeholder(text):
        return True

    # File paths (common patterns)
    if re.match(r'^[~./\\]?[\w\-./\\]+\.\w+$', text):
        return True

    # UUIDs, hashes, API keys
    if re.match(r'^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$', text, re.I):
        return True
    if re.match(r'^[a-f0-9]{32,}$', text, re.I):  # MD5, SHA, etc.
        return True
    if re.match(r'^[A-Za-z0-9_\-]{20,}$', text):  # API keys, tokens
        return True

    # Pure numbers or technical values
    if re.match(r'^[\d\s.,:;+%-]+$', text):
        return True

    return False


def translate_with_command(text: str, target_lang: str, context: str, command: str) -> str:
    """
    Translate using custom command from environment variable.

    Command should accept prompt via stdin and return translation via stdout.
    Placeholders: {text}, {lang}, {lang_name}, {context}
    """
    lang_name = LANGUAGE_NAMES.get(target_lang, target_lang)

    prompt = f"""Translate to {lang_name}.

Context: {context if context else 'General content'}

Rules:
- Preserve all formatting, placeholders, URLs, code, and technical terms
- Use natural, fluent {lang_name} as written by a native speaker
- Maintain the original tone and register
- Return ONLY the translated text, no explanations or notes

Text:
{text}"""

    # Replace placeholders in command
    cmd = command.replace('{text}', text)
    cmd = cmd.replace('{lang}', target_lang)
    cmd = cmd.replace('{lang_name}', lang_name)
    cmd = cmd.replace('{context}', context)

    try:
        result = subprocess.run(
            cmd,
            input=prompt,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            shell=True,
            timeout=120
        )

        if result.returncode != 0:
            print(f"Warning: Command error: {result.stderr}", file=sys.stderr)
            return f"[{target_lang}] {text}"

        translated = result.stdout.strip()

        # Remove markdown code blocks if present
        if translated.startswith('```') and translated.endswith('```'):
            lines = translated.split('\n')
            translated = '\n'.join(lines[1:-1])

        return translated

    except subprocess.TimeoutExpired:
        print(f"Warning: Translation timeout", file=sys.stderr)
        return f"[{target_lang}] {text}"
    except Exception as e:
        print(f"Warning: Translation error: {e}", file=sys.stderr)
        return f"[{target_lang}] {text}"


def translate_with_cli_tool(text: str, target_lang: str, context: str, tool: str) -> str:
    """
    Translate using known CLI tools (claude, ollama, llm, etc.).
    """
    lang_name = LANGUAGE_NAMES.get(target_lang, target_lang)

    prompt = f"""Translate to {lang_name}.

Context: {context if context else 'General content'}

Rules:
- Preserve all formatting, placeholders, URLs, code, and technical terms
- Use natural, fluent {lang_name} as written by a native speaker
- Maintain the original tone and register
- Return ONLY the translated text, no explanations or notes

Text:
{text}"""

    try:
        if tool == 'claude':
            cmd = ['claude', '--print', prompt]
        elif tool == 'ollama':
            model = os.environ.get('ARCHSOFT_TRANSLATE_MODEL', 'llama3.2')
            cmd = ['ollama', 'run', model, prompt]
        elif tool == 'llm':
            model = os.environ.get('ARCHSOFT_TRANSLATE_MODEL', 'gpt-4')
            cmd = ['llm', '-m', model, prompt]
        else:
            return f"[{target_lang}] {text}"

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            timeout=120
        )

        if result.returncode != 0:
            print(f"Warning: {tool} error: {result.stderr}", file=sys.stderr)
            return f"[{target_lang}] {text}"

        translated = result.stdout.strip()

        # Clean up response
        if translated.startswith('```') and translated.endswith('```'):
            lines = translated.split('\n')
            translated = '\n'.join(lines[1:-1])

        return translated

    except FileNotFoundError:
        print(f"Warning: {tool} not found in PATH", file=sys.stderr)
        return f"[{target_lang}] {text}"
    except subprocess.TimeoutExpired:
        print(f"Warning: Translation timeout", file=sys.stderr)
        return f"[{target_lang}] {text}"
    except Exception as e:
        print(f"Warning: Translation error: {e}", file=sys.stderr)
        return f"[{target_lang}] {text}"


def translate_text(text: str, target_lang: str, context: str = "") -> str:
    """
    Main translation function - model-agnostic.

    Backend priority:
    1. Custom command (ARCHSOFT_TRANSLATE_COMMAND)
    2. Specific tool (ARCHSOFT_TRANSLATE_BACKEND: claude, ollama, llm)
    3. Default: marker mode (outputs [LANG] prefix for agent translation)
    """
    if should_preserve(text):
        return text

    backend = get_ai_backend()
    custom_cmd = get_ai_command()

    # Custom command takes precedence
    if custom_cmd:
        return translate_with_command(text, target_lang, context, custom_cmd)

    # Known CLI tools
    if backend in ['claude', 'ollama', 'llm']:
        return translate_with_cli_tool(text, target_lang, context, backend)

    # Default: marker mode - agent translates these markers
    return f"[{target_lang}] {text}"


def translate_html(content: str, target_lang: str) -> str:
    """Translate HTML content preserving structure."""
    try:
        from bs4 import BeautifulSoup, NavigableString
    except ImportError:
        print("Error: beautifulsoup4 required for HTML. Install: pip install beautifulsoup4")
        sys.exit(1)

    soup = BeautifulSoup(content, 'html.parser')

    # Attributes to translate
    translate_attrs = {'alt', 'title', 'aria-label', 'aria-description', 'placeholder'}

    for element in soup.find_all(string=True):
        if isinstance(element, NavigableString):
            parent = element.parent
            if parent and parent.name not in ['script', 'style', 'code', 'pre']:
                text = str(element).strip()
                if text and not should_preserve(text):
                    translated = translate_text(text, target_lang, context=f"HTML <{parent.name}>")
                    element.replace_with(element.replace(text, translated))

    # Translate attributes
    for tag in soup.find_all(True):
        for attr in translate_attrs:
            if tag.get(attr):
                original = tag[attr]
                if not should_preserve(original):
                    tag[attr] = translate_text(original, target_lang, context=f"HTML @{attr}")

    return str(soup)


def translate_markdown(content: str, target_lang: str) -> str:
    """Translate Markdown content preserving structure."""
    lines = content.split('\n')
    result = []
    in_code_block = False
    in_frontmatter = False
    frontmatter_delimiter_count = 0

    for line in lines:
        # Track frontmatter
        if line.strip() == '---':
            frontmatter_delimiter_count += 1
            if frontmatter_delimiter_count <= 2:
                in_frontmatter = not in_frontmatter if frontmatter_delimiter_count < 2 else False
                result.append(line)
                continue

        # Skip frontmatter content (except title/description which could be translated)
        if in_frontmatter:
            # Translate only specific frontmatter fields
            if ':' in line:
                key, value = line.split(':', 1)
                if key.strip() in ['title', 'description', 'summary', 'excerpt']:
                    translated_value = translate_text(value.strip(), target_lang, context="Markdown frontmatter")
                    result.append(f"{key}: {translated_value}")
                else:
                    result.append(line)
            else:
                result.append(line)
            continue

        # Track code blocks
        if line.strip().startswith('```'):
            in_code_block = not in_code_block
            result.append(line)
            continue

        if in_code_block:
            result.append(line)
            continue

        # Preserve image/link references, translate alt text
        # ![alt](url) or [text](url)
        def translate_md_link(match):
            text = match.group(1)
            url = match.group(2)
            if match.group(0).startswith('!'):  # Image
                translated_alt = translate_text(text, target_lang, context="Markdown image alt")
                return f"![{translated_alt}]({url})"
            else:  # Link
                translated_text = translate_text(text, target_lang, context="Markdown link")
                return f"[{translated_text}]({url})"

        line = re.sub(r'!?\[([^\]]*)\]\(([^)]+)\)', translate_md_link, line)

        # Translate plain text lines (not URLs, not code)
        if line.strip() and not is_url(line.strip()) and not line.strip().startswith('|'):
            # Preserve markdown formatting markers
            stripped = line.lstrip()
            prefix = line[:len(line) - len(stripped)]

            # Don't translate if it's just formatting
            if stripped and not re.match(r'^[\s\*\-\+#\d\.>\[\]\(\)`]+$', stripped):
                translated = translate_text(stripped, target_lang, context="Markdown")
                result.append(prefix + translated)
            else:
                result.append(line)
        else:
            result.append(line)

    return '\n'.join(result)


def translate_json(content: str, target_lang: str) -> str:
    """Translate JSON content preserving keys and structure."""
    try:
        data = json.loads(content)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON - {e}")
        sys.exit(1)

    def translate_value(obj, path=""):
        if isinstance(obj, dict):
            return {k: translate_value(v, f"{path}.{k}" if path else k) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [translate_value(item, f"{path}[{i}]") for i, item in enumerate(obj)]
        elif isinstance(obj, str):
            # Only translate user-facing strings, not IDs/keys/paths
            if should_preserve(obj):
                return obj
            # Skip if looks like a key/reference
            if re.match(r'^[a-z_][a-z0-9_]*$', obj, re.I) and len(obj) < 50:
                return obj
            return translate_text(obj, target_lang, context=f"JSON {path}")
        else:
            return obj

    translated = translate_value(data)
    return json.dumps(translated, ensure_ascii=False, indent=2)


def translate_code(content: str, target_lang: str) -> str:
    """Translate code comments and docstrings only."""
    lines = content.split('\n')
    result = []
    in_multiline_comment = False
    multiline_start = None

    i = 0
    while i < len(lines):
        line = lines[i]

        # Python/Ruby style comments
        if '#' in line and not in_multiline_comment:
            code_part, comment_part = line.split('#', 1)
            if comment_part.strip():
                translated_comment = translate_text(comment_part.strip(), target_lang, context="Code comment")
                result.append(f"{code_part}# {translated_comment}")
            else:
                result.append(line)

        # JavaScript/Java/C++ style single-line comments
        elif '//' in line and not in_multiline_comment:
            code_part, comment_part = line.split('//', 1)
            if comment_part.strip():
                translated_comment = translate_text(comment_part.strip(), target_lang, context="Code comment")
                result.append(f"{code_part}// {translated_comment}")
            else:
                result.append(line)

        # Multi-line comment start (/* or """ or ''')
        elif re.search(r'/\*|"""|\'\'\'', line) and not in_multiline_comment:
            in_multiline_comment = True
            multiline_start = i
            result.append(line)

        # Multi-line comment end
        elif in_multiline_comment and re.search(r'\*/|"""|\'\'\'', line):
            in_multiline_comment = False
            # Process the collected multiline comment
            comment_lines = lines[multiline_start:i+1]
            # For simplicity, translate each line individually
            for j, comment_line in enumerate(comment_lines):
                if j == 0 or j == len(comment_lines) - 1:
                    result.append(comment_line)  # Keep delimiters
                else:
                    stripped = comment_line.strip()
                    if stripped and stripped not in ['*', '/**', '*/']:
                        translated = translate_text(stripped.lstrip('* '), target_lang, context="Docstring")
                        result.append(comment_line.replace(stripped, f" * {translated}"))
                    else:
                        result.append(comment_line)
            multiline_start = None

        elif in_multiline_comment:
            result.append(line)  # Will be handled when block closes

        else:
            result.append(line)

        i += 1

    return '\n'.join(result)


def translate_plain_text(content: str, target_lang: str) -> str:
    """Translate plain text preserving line breaks."""
    lines = content.split('\n')
    result = []

    for line in lines:
        stripped = line.strip()
        if stripped and not should_preserve(stripped):
            translated = translate_text(stripped, target_lang, context="Plain text")
            # Preserve leading whitespace
            prefix = line[:len(line) - len(line.lstrip())]
            result.append(prefix + translated)
        else:
            result.append(line)

    return '\n'.join(result)


def generate_output_name(input_name: Optional[str], content: str, target_lang: str,
                         format_type: str, user_path: Optional[str] = None) -> Path:
    """Generate output filename."""

    # Extension mapping
    ext_map = {
        'html': '.html',
        'markdown': '.md',
        'json': '.json',
        'yaml': '.yaml',
        'python': '.py',
        'javascript': '.js',
        'typescript': '.ts',
        'text': '.txt',
        'code': '.txt',
    }

    if input_name:
        # From file: preserve original name
        original = Path(input_name)
        stem = original.stem
        ext = original.suffix or ext_map.get(format_type, '.txt')

        # Remove existing language suffix if present
        stem = re.sub(r'-[a-z]{2}(-[A-Z]{2})?$', '', stem)

        new_name = f"{stem}-{target_lang}{ext}"
        output_path = original.parent / new_name

    else:
        # From direct input: suggest name
        # Try to extract meaningful name from content
        first_line = content.strip().split('\n')[0][:50]
        # Clean up for filename
        suggested = re.sub(r'[^\w\s-]', '', first_line)
        suggested = re.sub(r'[-\s]+', '-', suggested).strip('-').lower()

        if not suggested or len(suggested) < 3:
            suggested = f"translated-{format_type}"

        ext = ext_map.get(format_type, '.txt')
        new_name = f"{suggested}-{target_lang}{ext}"

        # Use user path or current directory
        if user_path:
            base_path = Path(user_path)
        else:
            base_path = Path.cwd()

        output_path = base_path / new_name

    return output_path


def suggest_name_and_confirm(content: str, target_lang: str, format_type: str) -> Tuple[str, Path]:
    """Suggest a name and ask user for confirmation and location."""

    # Generate suggestion
    first_line = content.strip().split('\n')[0][:50]
    suggested = re.sub(r'[^\w\s-]', '', first_line)
    suggested = re.sub(r'[-\s]+', '-', suggested).strip('-').lower()

    if not suggested or len(suggested) < 3:
        suggested = f"translated-{format_type}"

    ext_map = {
        'html': '.html', 'markdown': '.md', 'json': '.json',
        'yaml': '.yaml', 'text': '.txt', 'code': '.txt',
    }
    ext = ext_map.get(format_type, '.txt')

    suggested_name = f"{suggested}-{target_lang}{ext}"

    print(f"\n{'='*60}")
    print(f"Sugestão de nome: {suggested_name}")
    print(f"{'='*60}")
    print("\nOpções:")
    print(f"  1. Salvar na pasta atual como: {suggested_name}")
    print(f"  2. Especificar outro nome")
    print(f"  3. Especificar outro caminho completo")
    print()

    choice = input("Escolha (1/2/3) ou pressione Enter para opção 1: ").strip()

    if choice == '2':
        custom_name = input("Digite o nome do arquivo: ").strip()
        if not custom_name.endswith(ext):
            custom_name += ext
        return custom_name, Path.cwd() / custom_name
    elif choice == '3':
        custom_path = input("Digite o caminho completo: ").strip()
        path = Path(custom_path)
        if path.is_dir():
            return suggested_name, path / suggested_name
        else:
            return path.name, path
    else:
        return suggested_name, Path.cwd() / suggested_name


def translate_content(content: str, target_lang: str, format_type: Optional[str] = None,
                     filename: Optional[str] = None) -> Tuple[str, str]:
    """
    Main translation function.

    Returns: (translated_content, detected_format)
    """
    if format_type is None:
        format_type = detect_format(content, filename)

    print(f"Detectado formato: {format_type}")

    translators = {
        'html': translate_html,
        'markdown': translate_markdown,
        'json': translate_json,
        'yaml': translate_json,  # YAML similar to JSON for our purposes
        'text': translate_plain_text,
        'code': translate_code,
        'python': translate_code,
        'javascript': translate_code,
        'typescript': translate_code,
        'java': translate_code,
        'c': translate_code,
        'cpp': translate_code,
        'go': translate_code,
        'rust': translate_code,
        'ruby': translate_code,
        'php': translate_code,
    }

    translator = translators.get(format_type, translate_plain_text)
    translated = translator(content, target_lang)

    return translated, format_type


def print_backend_info():
    """Print information about available backends."""
    backend = get_ai_backend()
    custom_cmd = get_ai_command()

    print("\n" + "="*60)
    print("ARCHSOFT-I18N-TRANSLATE - Backend Configuration")
    print("="*60)

    if custom_cmd:
        print(f"Mode: Custom command")
        print(f"Command: {custom_cmd[:50]}...")
    elif backend == 'marker':
        print("Mode: Marker (default)")
        print("Output: Text prefixed with [LANG] for agent translation")
        print("\nTo enable automatic translation, set:")
        print("  ARCHSOFT_TRANSLATE_BACKEND=claude|ollama|llm")
        print("  or")
        print("  ARCHSOFT_TRANSLATE_COMMAND='your-ai-command {text}'")
    else:
        print(f"Mode: {backend}")
        model = os.environ.get('ARCHSOFT_TRANSLATE_MODEL', 'default')
        print(f"Model: {model}")

    print("="*60 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description='Translate content to any language (model-agnostic)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s file.html --lang pt-br
  %(prog)s file1.md file2.md --lang fr
  %(prog)s --text "Hello world" --lang ja --output ./translations/

Backends (set via environment):
  marker    - Default. Outputs [LANG] markers for agent translation
  claude    - Uses 'claude' CLI
  ollama    - Uses 'ollama run <model>'
  llm       - Uses 'llm' CLI (simonw)

Custom command:
  ARCHSOFT_TRANSLATE_COMMAND='my-ai --translate {lang} "{text}"'

Environment variables:
  ARCHSOFT_TRANSLATE_BACKEND   - Backend mode (default: marker)
  ARCHSOFT_TRANSLATE_COMMAND   - Custom AI command
  ARCHSOFT_TRANSLATE_MODEL     - Model name for ollama/llm
        """
    )

    parser.add_argument('files', nargs='*', help='Files to translate')
    parser.add_argument('--lang', '-l', help='Target language (e.g., pt-br, french, 日本語)')
    parser.add_argument('--text', '-t', help='Direct text input instead of file')
    parser.add_argument('--output', '-o', help='Output directory (for direct text input)')
    parser.add_argument('--format', '-f', help='Force format (html, markdown, json, text, code)')
    parser.add_argument('--name', '-n', help='Output filename (for direct text input)')
    parser.add_argument('--info', action='store_true', help='Show backend configuration')

    args = parser.parse_args()

    # Show backend info and exit
    if args.info:
        print_backend_info()
        return

    # Require --lang for translation
    if not args.lang:
        parser.error("--lang is required for translation")

    # Normalize language
    target_lang = normalize_language(args.lang)
    print(f"Idioma de destino: {target_lang}")

    # Show backend mode
    backend = get_ai_backend()
    if backend == 'marker':
        print("Modo: Marcador (tradução pelo agente chamador)")
    else:
        print(f"Modo: {backend}")

    # Handle direct text input
    if args.text:
        content = args.text
        format_type = args.format or detect_format(content)

        if args.name:
            # User provided name
            output_path = Path(args.output or '.') / args.name
            if not output_path.suffix:
                ext_map = {'html': '.html', 'markdown': '.md', 'json': '.json', 'text': '.txt'}
                output_path = output_path.with_suffix(ext_map.get(format_type, '.txt'))
        else:
            # Suggest and confirm
            suggested_name, output_path = suggest_name_and_confirm(content, target_lang, format_type)

        # Translate
        translated, detected_format = translate_content(content, target_lang, format_type)

        # Ensure directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Write output
        output_path.write_text(translated, encoding='utf-8')
        print(f"\n✓ Traduzido: {output_path}")

        return

    # Handle file input
    if not args.files:
        parser.error("No input files or --text provided")

    for file_path in args.files:
        path = Path(file_path)

        if not path.exists():
            print(f"Error: File not found: {file_path}")
            continue

        # Read content
        try:
            content = path.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            print(f"Error: Cannot read {file_path} as text (binary file?)")
            continue

        # Translate
        translated, detected_format = translate_content(
            content, target_lang, args.format, str(path)
        )

        # Generate output path
        output_path = generate_output_name(str(path), content, target_lang, detected_format)

        # Write output
        output_path.write_text(translated, encoding='utf-8')
        print(f"✓ {path} → {output_path}")


if __name__ == '__main__':
    main()
