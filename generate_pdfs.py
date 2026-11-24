"""
Convert RESEARCH_PAPER.md and BASE_PAPER_ANALYSIS.md to high-quality academic PDFs
using Chrome headless print-to-pdf.
"""

import os
import re
import html
import subprocess

BASE_DIR = r"C:\Users\nu488\.gemini\antigravity\scratch\wifi_ids"
CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
TEMP_PROFILE = r"C:\Users\nu488\.gemini\antigravity\scratch\chrome_tmp"


def parse_markdown_to_html(md_text, doc_title="Document"):
    lines = md_text.splitlines()
    html_out = []
    in_code_block = False
    code_block_lang = ""
    code_lines = []
    in_table = False
    table_rows = []
    in_list = False
    list_type = None  # 'ul' or 'ol'
    in_blockquote = False
    blockquote_lines = []

    def close_list():
        nonlocal in_list, list_type
        if in_list:
            html_out.append(f"</{list_type}>")
            in_list = False
            list_type = None

    def close_table():
        nonlocal in_table, table_rows
        if in_table and table_rows:
            html_out.append("<div class='table-container'><table>")
            # Header
            header_row = table_rows[0]
            html_out.append("<thead><tr>")
            for cell in header_row:
                html_out.append(f"<th>{cell}</th>")
            html_out.append("</tr></thead>")
            # Body
            html_out.append("<tbody>")
            for row in table_rows[1:]:
                html_out.append("<tr>")
                for cell in row:
                    html_out.append(f"<td>{cell}</td>")
                html_out.append("</tr>")
            html_out.append("</tbody></table></div>")
            in_table = False
            table_rows = []

    def close_blockquote():
        nonlocal in_blockquote, blockquote_lines
        if in_blockquote:
            content = " ".join(blockquote_lines)
            html_out.append(f"<blockquote>{inline_formatting(content)}</blockquote>")
            in_blockquote = False
            blockquote_lines = []

    def format_math(text):
        # Format block math $$...$$
        def replace_block_math(match):
            eq = match.group(1).strip()
            # Clean up latex commands into clean readable HTML math
            eq_html = html.escape(eq)
            return f"<div class='math-block'><code>{eq_html}</code></div>"
        text = re.sub(r'\$\$(.*?)\$\$', replace_block_math, text, flags=re.DOTALL)

        # Format inline math $...$
        def replace_inline_math(match):
            eq = match.group(1).strip()
            eq_html = html.escape(eq)
            return f"<span class='math-inline'>{eq_html}</span>"
        text = re.sub(r'\$(.*?)\$', replace_inline_math, text)
        return text

    def inline_formatting(text):
        # Math first
        text = format_math(text)
        # Bold + Italic
        text = re.sub(r'\*\*\*(.*?)\*\*\*', r'<strong><em>\1</em></strong>', text)
        # Bold
        text = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', text)
        # Italic
        text = re.sub(r'(?<!\*)\*(?!\*)(.*?)(?<!\*)\*(?!\*)', r'<em>\1</em>', text)
        # Inline code
        text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
        return text

    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Handle code blocks
        if stripped.startswith("```"):
            if in_code_block:
                code_content = "\n".join(code_lines)
                html_out.append(f"<pre class='code-block {code_block_lang}'><code>{html.escape(code_content)}</code></pre>")
                in_code_block = False
                code_lines = []
            else:
                close_list()
                close_table()
                close_blockquote()
                in_code_block = True
                code_block_lang = stripped[3:].strip()
                code_lines = []
            i += 1
            continue

        if in_code_block:
            code_lines.append(line)
            i += 1
            continue

        # Handle block math ($$ on single or multi lines)
        if stripped.startswith("$$"):
            close_list()
            close_table()
            close_blockquote()
            if stripped.endswith("$$") and len(stripped) > 2:
                eq = stripped[2:-2].strip()
                html_out.append(f"<div class='math-block'><code>{html.escape(eq)}</code></div>")
            else:
                eq_lines = []
                if len(stripped) > 2:
                    eq_lines.append(stripped[2:])
                i += 1
                while i < len(lines) and not lines[i].strip().endswith("$$"):
                    eq_lines.append(lines[i])
                    i += 1
                if i < len(lines) and lines[i].strip().endswith("$$"):
                    last = lines[i].strip()[:-2].strip()
                    if last:
                        eq_lines.append(last)
                eq_full = "\n".join(eq_lines)
                html_out.append(f"<div class='math-block'><code>{html.escape(eq_full)}</code></div>")
            i += 1
            continue

        # Blank line
        if not stripped:
            close_list()
            close_table()
            close_blockquote()
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            close_list()
            close_table()
            in_blockquote = True
            blockquote_lines.append(stripped[1:].strip())
            i += 1
            continue
        elif in_blockquote:
            close_blockquote()

        # Horizontal Rule
        if stripped in ["---", "***", "___"]:
            close_list()
            close_table()
            html_out.append("<hr/>")
            i += 1
            continue

        # Table rows
        if stripped.startswith("|") and stripped.endswith("|"):
            close_list()
            cells = [c.strip() for c in stripped[1:-1].split("|")]
            # Check if separator row
            if all(re.match(r'^:?-+:?$', c) for c in cells):
                # Separator, ignore
                pass
            else:
                if not in_table:
                    in_table = True
                    table_rows = []
                table_rows.append([inline_formatting(c) for c in cells])
            i += 1
            continue
        else:
            if in_table:
                close_table()

        # Headings
        if stripped.startswith("#"):
            close_list()
            close_table()
            level = len(stripped) - len(stripped.lstrip('#'))
            title_text = inline_formatting(stripped.lstrip('#').strip())
            if level == 1:
                html_out.append(f"<h1 class='paper-title'>{title_text}</h1>")
            elif level == 2:
                html_out.append(f"<h2 class='section-heading'>{title_text}</h2>")
            elif level == 3:
                html_out.append(f"<h3 class='subsection-heading'>{title_text}</h3>")
            else:
                html_out.append(f"<h4 class='sub-subsection-heading'>{title_text}</h4>")
            i += 1
            continue

        # Unordered list items (* or -)
        ul_match = re.match(r'^[\*\-]\s+(.+)$', stripped)
        if ul_match:
            close_table()
            if not in_list or list_type != 'ul':
                close_list()
                in_list = True
                list_type = 'ul'
                html_out.append("<ul class='paper-list'>")
            item_content = inline_formatting(ul_match.group(1))
            html_out.append(f"<li>{item_content}</li>")
            i += 1
            continue

        # Ordered list items (1. 2.)
        ol_match = re.match(r'^\d+\.\s+(.+)$', stripped)
        if ol_match:
            close_table()
            if not in_list or list_type != 'ol':
                close_list()
                in_list = True
                list_type = 'ol'
                html_out.append("<ol class='paper-list'>")
            item_content = inline_formatting(ol_match.group(1))
            html_out.append(f"<li>{item_content}</li>")
            i += 1
            continue

        # Standard paragraph
        close_list()
        close_table()
        para_text = inline_formatting(stripped)
        html_out.append(f"<p>{para_text}</p>")
        i += 1

    close_list()
    close_table()
    close_blockquote()

    body_html = "\n".join(html_out)

    template = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{html.escape(doc_title)}</title>
<style>
  @page {{
    size: A4;
    margin: 20mm 18mm 20mm 18mm;
    @bottom-center {{
      content: counter(page);
      font-size: 9pt;
      font-family: 'Times New Roman', serif;
      color: #555;
    }}
  }}

  body {{
    font-family: 'Times New Roman', Times, 'Nimbus Roman No9 L', serif;
    font-size: 10.5pt;
    line-height: 1.5;
    color: #1a1a1a;
    background: #fff;
    margin: 0;
    padding: 0;
  }}

  /* Paper Title */
  h1.paper-title {{
    font-size: 18pt;
    font-weight: bold;
    text-align: center;
    margin-top: 0;
    margin-bottom: 12px;
    line-height: 1.25;
    color: #000;
  }}

  /* Author & Affiliation Meta */
  p:has(strong):first-of-type, .meta-authors {{
    text-align: center;
    font-size: 10pt;
    margin-bottom: 20px;
    color: #333;
  }}

  /* Section Headings */
  h2.section-heading {{
    font-size: 13pt;
    font-weight: bold;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    border-bottom: 1px solid #1a1a1a;
    padding-bottom: 3px;
    margin-top: 24px;
    margin-bottom: 10px;
    page-break-after: avoid;
    color: #000;
  }}

  h3.subsection-heading {{
    font-size: 11pt;
    font-weight: bold;
    margin-top: 18px;
    margin-bottom: 6px;
    page-break-after: avoid;
    color: #1a1a1a;
  }}

  h4.sub-subsection-heading {{
    font-size: 10.5pt;
    font-weight: bold;
    font-style: italic;
    margin-top: 14px;
    margin-bottom: 4px;
    page-break-after: avoid;
  }}

  p {{
    margin-top: 0;
    margin-bottom: 10px;
    text-align: justify;
    text-justify: inter-word;
  }}

  /* Lists */
  ul.paper-list, ol.paper-list {{
    margin-top: 0;
    margin-bottom: 12px;
    padding-left: 24px;
  }}

  li {{
    margin-bottom: 4px;
    text-align: justify;
  }}

  /* Blockquote / Abstract styling */
  blockquote {{
    border-left: 3px solid #2b5797;
    background-color: #f8f9fa;
    margin: 14px 0;
    padding: 10px 16px;
    font-size: 10pt;
    color: #222;
    page-break-inside: avoid;
  }}

  /* Tables */
  .table-container {{
    margin: 14px 0;
    page-break-inside: avoid;
    width: 100%;
    overflow-x: auto;
  }}

  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 9pt;
    line-height: 1.35;
    margin: 0 auto;
    border-top: 2px solid #000;
    border-bottom: 2px solid #000;
  }}

  th {{
    background-color: #f2f4f7;
    font-weight: bold;
    text-align: left;
    padding: 6px 8px;
    border-bottom: 1.5px solid #000;
  }}

  td {{
    padding: 5px 8px;
    border-bottom: 1px solid #e0e0e0;
    vertical-align: top;
  }}

  tr:nth-child(even) td {{
    background-color: #fafbfc;
  }}

  /* Code & ASCII Diagrams */
  pre.code-block {{
    background: #f4f5f7;
    border: 1px solid #dcdfe4;
    border-radius: 4px;
    padding: 10px 14px;
    font-family: 'Consolas', 'Courier New', Courier, monospace;
    font-size: 8.5pt;
    line-height: 1.35;
    overflow-x: auto;
    page-break-inside: avoid;
    margin: 14px 0;
  }}

  code {{
    font-family: 'Consolas', 'Courier New', Courier, monospace;
    font-size: 9pt;
    background-color: #f2f3f5;
    padding: 1px 4px;
    border-radius: 3px;
    color: #901111;
  }}

  pre.code-block code {{
    background: transparent;
    padding: 0;
    color: #1a1a1a;
  }}

  /* Math Blocks */
  .math-block {{
    background: #fdfdfd;
    border-left: 3px solid #0066cc;
    padding: 8px 14px;
    margin: 12px 0;
    font-family: 'Cambria Math', 'Latin Modern Math', 'Times New Roman', serif;
    font-size: 10pt;
    page-break-inside: avoid;
  }}

  .math-inline {{
    font-family: 'Cambria Math', 'Latin Modern Math', 'Times New Roman', serif;
    font-style: italic;
    color: #0b3c5d;
  }}

  hr {{
    border: 0;
    border-top: 1px solid #ccc;
    margin: 18px 0;
  }}
</style>
</head>
<body>
{body_html}
</body>
</html>
"""
    return template


def generate_pdf_for_file(md_path, html_path, pdf_path, title):
    print(f"[*] Reading {os.path.basename(md_path)}...")
    with open(md_path, "r", encoding="utf-8") as f:
        md_text = f.read()

    print(f"[*] Parsing to HTML: {os.path.basename(html_path)}...")
    html_content = parse_markdown_to_html(md_text, doc_title=title)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"[*] Invoking Chrome Headless PDF Engine...")
    cmd = [
        CHROME_PATH,
        "--headless=new",
        "--no-sandbox",
        "--disable-gpu",
        f"--user-data-dir={TEMP_PROFILE}",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 0:
        size_kb = os.path.getsize(pdf_path) / 1024
        print(f"[✓] Successfully generated {pdf_path} ({size_kb:.1f} KB)")
        return True
    else:
        print(f"[✗] Failed to generate {pdf_path}: {res.stderr}")
        return False


def main():
    os.makedirs(TEMP_PROFILE, exist_ok=True)

    files_to_convert = [
        (
            os.path.join(BASE_DIR, "RESEARCH_PAPER.md"),
            os.path.join(BASE_DIR, "RESEARCH_PAPER.html"),
            os.path.join(BASE_DIR, "RESEARCH_PAPER.pdf"),
            "A Real-Time Hybrid ML Framework for Wireless Intrusion Detection"
        ),
        (
            os.path.join(BASE_DIR, "BASE_PAPER_ANALYSIS.md"),
            os.path.join(BASE_DIR, "BASE_PAPER_ANALYSIS.html"),
            os.path.join(BASE_DIR, "BASE_PAPER_ANALYSIS.pdf"),
            "Base Paper Critical Review & Comparative Baseline Analysis"
        ),
    ]

    for md_p, html_p, pdf_p, title in files_to_convert:
        if os.path.exists(md_p):
            generate_pdf_for_file(md_p, html_p, pdf_p, title)
        else:
            print(f"[!] File not found: {md_p}")

    print("\nAll PDF generations finished.")


if __name__ == "__main__":
    main()
