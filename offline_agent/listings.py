"""Turn a printed code listing, such as a scanned PDF of code, back into the source files it shows. No model is used.

Editors print code with a header naming each file ("File - pricing.py"), a line number before each source line, and
long lines wrapped onto unnumbered lines. The text CodeHaven reads from such a document (see documents.py) keeps
that shape, so the files are rebuilt by plain code: a header starts a file, a numbered line starts a source line,
an unnumbered line continues the line before it, and the line numbers put the lines in order and join a file's
pages. Usual reading slips are mended by rule: a dotted import read with spaces, curly quotes, a triple quote read
as letters, and indentation by Python's block rules. Reading scanned text is never perfect, so each Python file is
parsed and the answer names the first line to check in any file that does not parse. No model is used: guessing
at a misread line could change what the code does.
"""
import ast
import re
from pathlib import PurePosixPath

# "Turn this into .py files", "split the PDF into Python files", "extract the code files", "save it as several files".
REQUEST = re.compile(r"\b(?:turn|convert|split|extract|save|make|create|write|generate|export|break|rebuild|recreate)\b"
                     r".{0,80}?\b(?:\.?py|python|code|source|separate|several|multiple|individual)?\s*files?\b", re.I | re.S)
HEADER = re.compile(r"^\s*(?:File\s*[-–—:]\s*|#\s*File:\s*|Filename:\s*)([\w./\\-]+\.\w{1,5})\s*$", re.I)
NUMBERED = re.compile(r"^(\s*)(\d{1,5})(?:\s(.*))?$")
NOISE = re.compile(r"^\s*(?:=====\s*Page\s+\d+\s*=====|Page\s+\d+\s+of\s+\d+)\s*$", re.I)
# Scanned text puts a space after a dot inside dotted names: "langgraph. graph. state" for "langgraph.graph.state".
DOTTED = re.compile(r"(?<=[A-Za-z0-9_])\. (?=[A-Za-z_])")
LINE_FILE_LIMIT = 40  # The most files rebuilt from one document.


def requested(task):
    """True when a task asks for the open document to be turned into source files."""
    return REQUEST.search(task) is not None and not re.search(r"\b(?:explain|what|why|how\s+does)\b", task[:30], re.I)


def safe_name(name):
    """A relative file path without .. or a leading slash, or None when nothing usable is left."""
    parts = [part for part in PurePosixPath(name.replace("\\", "/")).parts if part not in ("", ".", "..", "/")]
    return "/".join(parts) or None


def joined(previous, more):
    """A wrapped line put back together: no space after a dot, underscore, or opening bracket, else one space."""
    more = more.strip()
    if not more:
        return previous
    return previous + more if previous.endswith((".", "_", "(", "[", "{")) else previous + " " + more


# Three double quotes on a line of their own, as scanned text often reads them ("naa", "non", curly quotes).
TRIPLE = re.compile(r'^(?!(?:del|try|for|not|and|nil|out|ret)$)(?:[a-z]{3}|["\u201c\u201d]{2,3}|[\u2018\u2019\']{3}|"""|\'\'\')$')
CLOSER = re.compile(r'(?:^|(?<=[.:!?]) )(?:[a-z]{2,3}|["\'\u201c\u201d]{1,3})$')
QUOTES = str.maketrans({"\u201c": '"', "\u201d": '"', "\u2018": "'", "\u2019": "'"})


def code_line(text, python):
    """One source line with the usual scanning slips mended."""
    if not python:
        return text.rstrip()
    text = text.translate(QUOTES)  # Code is written with straight quotes; scanned text reads some as curly ones.
    if TRIPLE.match(text.strip()):
        return '"""'
    if re.match(r"\s*(?:from|import)\s", text):
        text = DOTTED.sub(".", text)
    return text.rstrip()


def python_blocks(lines):
    """[(indent, text)] with the block rules of Python mended: the line after one ending in ":" is indented further,
    and the lines of a docstring are not to the left of where it opened."""
    mended, opened, previous = [], None, None
    for indent, text in lines:
        if not text:
            mended.append((indent, text))
            continue
        if opened is not None:
            indent = max(indent, opened)
        elif previous is not None and previous[1].rstrip().endswith(":") and not previous[1].lstrip().startswith("#") \
                and indent <= previous[0]:
            indent = previous[0] + 4
        if opened is not None and CLOSER.search(text):
            # Inside a docstring, a short odd word on its own or after a full stop is its closing quotes, misread.
            text = CLOSER.sub('"""', text)
        if text.count('"""') % 2:  # A docstring opens or closes on this line.
            opened = indent if opened is None else None
        mended.append((indent, text))
        previous = (indent, text)
    return mended


def rebuild(numbered, python):
    """The file's text from {line number: (indent column, text)}: lines in order, with indentation measured from the
    leftmost column that several lines share. Scanned text puts a few lines a column off, so Python indentation is
    rounded to steps of 4, the way it is written."""
    columns = [column for column, text in numbered.values() if text.strip()]
    if not columns:
        return ""
    # Python's imports are nearly always at the top level, so their commonest column is the left edge. Otherwise,
    # the leftmost column that several lines share: a single line read a column or two left of its place is ignored.
    imports = [column for column, text in numbered.values() if python and re.match(r"(?:from|import)\s", text)]
    shared = sorted(column for column in set(columns) if columns.count(column) >= max(2, len(columns) // 50))
    base = (max(set(imports), key=lambda column: (imports.count(column), -column)) if imports
            else shared[0] if shared else min(columns))
    lines = []
    for number in range(1, max(numbered) + 1):
        column, text = numbered.get(number, (base, ""))
        if not text.strip():
            lines.append((0, ""))
            continue
        indent = max(0, column - base)
        if python:
            indent = 4 * round(indent / 4)
        lines.append((indent, code_line(text, python)))
    if python:
        lines = python_blocks(lines)
    return "\n".join(" " * indent + text if text else "" for indent, text in lines).rstrip() + "\n"


def extract(text):
    """[{"name", "text", "lines", "syntax"}] for each file the listing shows, in the order they first appear."""
    files, order, current, last = {}, [], None, None
    for raw in text.splitlines():
        if NOISE.match(raw):
            continue
        header = HEADER.match(raw)
        if header:
            name = safe_name(header.group(1))
            if name and (name in files or len(files) < LINE_FILE_LIMIT):
                current, last = name, None
                if name not in files:
                    files[name] = {}
                    order.append(name)
            continue
        if current is None:
            continue
        match = NUMBERED.match(raw)
        if match:
            number = int(match.group(2))
            body = match.group(3) or ""
            # The code starts after the number and one separating space; any further spaces are its indentation.
            column = len(match.group(1)) + len(match.group(2)) + 1 + (len(body) - len(body.lstrip(" ")))
            files[current][number] = (column, body.strip())
            last = number
        elif raw.strip() and last is not None:
            column, previous = files[current][last]
            files[current][last] = (column, joined(previous, raw))
    found = []
    for name in order:
        python = name.endswith(".py")
        body = rebuild(files[name], python)
        if not body.strip():
            continue
        found.append({"name": name, "text": body, "lines": len(body.splitlines()), "syntax": syntax(body) if python else None})
    return found


def syntax(text):
    """The first syntax error in Python text as "line N: message", or None when it parses."""
    try:
        ast.parse(text)
    except SyntaxError as exc:
        return f"line {exc.lineno}: {exc.msg}"
    return None


def answer(workspace, path):
    """{"text", "evidence", "made_files"} for "turn this document into files": the files rebuilt from the open document."""
    try:
        text = workspace.read(path)
    except (ValueError, OSError, UnicodeError) as exc:
        return {"text": f"{path} could not be read: {exc}", "evidence": [], "made_files": []}
    found = extract(text)
    if not found:
        return {"text": (f"No source files were found in {path}. CodeHaven rebuilds files from a printed listing: a line "
                         "naming each file (such as \"File - pricing.py\") and a line number before each line of code."),
                "evidence": [], "made_files": []}
    lines = [f"Rebuilt {len(found)} file{'s' if len(found) != 1 else ''} from {path}, from the file names and line numbers "
             "in the listing. Scanned text can misread a character, so check each file before using it."]
    for item in found:
        if item["syntax"]:
            note = f"check {item['syntax'].split(':')[0]}, which was misread ({item['syntax']})"
        else:
            note = "parses as Python" if item["name"].endswith(".py") else ""
        lines.append(f"- {item['name']}: {item['lines']} lines" + (f", {note}" if note else ""))
    lines.append("")
    for item in found:
        language = "python" if item["name"].endswith(".py") else ""
        lines.append(f"{item['name']}:\n```{language}\n{item['text']}```")
    return {"text": "\n".join(lines), "evidence": [],
            "made_files": [{"name": item["name"], "text": item["text"]} for item in found]}
