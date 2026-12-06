# CodeHaven

**Ask your codebase anything. Nothing leaves your machine.**

*Your code. Your machine. No API fees.*

![CodeHaven: working locally, with offline coding, privacy, and no API fees.](https://raw.githubusercontent.com/Walid-Ahmed/codehaven/main/docs/assets/codehaven-working-preview.png)

CodeHaven is a read-only assistant for understanding code. Point it at a project, ask a question in plain English, and get an answer that cites the exact lines it relies on. One click shows you those lines. It runs on a local [Ollama](https://ollama.com/) model (`qwen2.5-coder:7b` by default), so there is no cloud service, no account, and no bill.

| | |
|---|---|
| **Private** | Your code is sent only to Ollama on `127.0.0.1`. No cloud inference, no telemetry, no tracing. |
| **Read-only** | It never changes, creates, or deletes your files. Ask for a fix and it explains what to change and where. |
| **Checked** | Line numbers are looked up in the real file, never taken from the model. An answer it cannot back up is marked **Unverified**. |
| **Free** | It runs on a model you download once. After that it works with the network unplugged. |

![The CodeHaven page: a repository and model chosen in the sidebar, and an answer that explains how to fix Store.low_stock, citing inventory/store.py:27-29.](https://raw.githubusercontent.com/Walid-Ahmed/codehaven/main/docs/assets/codehaven-gui.png)

Watch the [narrated demo video on YouTube](https://youtu.be/d18wHCz8LFs) (or the [video file](https://github.com/Walid-Ahmed/codehaven/blob/main/docs/assets/codehaven-demo.mp4) in this repository), or read on.

## What you can ask

| You ask | You get |
|---|---|
| "Explain this project" | An overview with citations to the code behind each point |
| "Which function calls `checkout_total`?" | Every caller, with the function each one is in |
| "Fix `Store.low_stock` so items at the threshold are included" | The lines to change and the new code. Your file is left untouched |
| "Explain my uncommitted changes" | [Your Git diff, explained](#explain-your-git-changes) with citations to the changed lines |
| "Review `inventory/store.py`" | [Likely bugs](#review-a-file), one function at a time, most serious first |
| "Which functions have no tests?" | [A list of test gaps](#test-gaps-and-a-project-tour), instantly, with no model |
| "Give me a project tour" | An ordered reading list of up to 8 files |
| "Write a project report" | One Markdown report: reading order, a Mermaid diagram of the imports, libraries, untested functions, and a security scan |
| "Which libraries does this project use?" | What the manifests declare and what the code imports, with what no manifest declares |
| "Scan for secrets" | Hard-coded keys and passwords (masked), eval, shell and SQL built from strings, each cited |
| "What breaks if I change `apply_discount`?" | Its callers, the files that import it, and the tests that mention it |
| "Why is `pricing.py:2` here?" | The commits that last changed the lines, from git blame, and what their messages say |
| "Review my changes" | Only the functions your diff touched, reviewed one at a time |
| A pasted stack trace | Its frames matched to your files, innermost first, and the likely cause |
| "Write a commit message for my changes" | A message (or a PR description) to copy; nothing is committed |
| "I'm new to this project" | An onboarding guide: how to run and test it, what it uses, and what to read first |
| "Trace `checkout_total`" | [The calls below it](#trace-a-function), step by step, and who calls it |
| "اشرح الدالة `checkout_total`" | [The answer in Arabic](#ask-in-arabic), with the same checked citations |

In the browser page you can also draw a **structure map** of your files, make **flashcards** to study them, chat about a [notebook or PDF](#notebooks-and-pdfs), and turn a [screenshot of code](#read-code-from-a-picture) into a file. CodeHaven [remembers checked answers](#long-term-memory) and [your chats](#saved-chats) between sessions, on your computer only.

## Contents

- [Get started](#get-started)
- [How it is built](#how-it-is-built)
- [Chat in your browser](#chat-in-your-browser)
- [Use it from the terminal](#use-it-from-the-terminal)
- Features: [Git changes](#explain-your-git-changes) · [File review](#review-a-file) · [Test gaps and project tour](#test-gaps-and-a-project-tour) · [Call trace](#trace-a-function) · [Notebooks and PDFs](#notebooks-and-pdfs) · [Pictures of code](#read-code-from-a-picture) · [Long-term memory](#long-term-memory) · [Saved chats](#saved-chats) · [Search by meaning](#search-by-meaning) · [Arabic](#ask-in-arabic) · [VS Code](#use-it-from-vs-code)
- Reference: [Choosing a model](#choosing-a-model) · [Ollama and offline use](#ollama-and-offline-use) · [What v0.14 does](#what-v014-does) · [File exclusions](#file-exclusions) · [RAG](#local-reference-knowledge-base-rag) · [Speed](#local-inference-speed) · [Search](#search-file-contents) · [Isolated tests](#run-isolated-project-tests) · [Limits](#current-limits)
- [Development](#development)
- [Technical report](https://github.com/Walid-Ahmed/codehaven/blob/main/docs/TECHNICAL_REPORT.md)

## Get started

You need Python 3.10+ and [Ollama](https://ollama.com/). While you are online, do this once, in any folder:

```sh
# 1. Install CodeHaven in a virtual environment
python3 -m venv ~/.codehaven-venv
source ~/.codehaven-venv/bin/activate     # Windows PowerShell: ~\.codehaven-venv\Scripts\Activate.ps1
python -m pip install codehaven

# 2. Start Ollama if needed, pick a model for this computer's memory, and download it (asks first)
codehaven --setup
```

`codehaven --setup` starts Ollama if it is not running, suggests a model for this computer's memory (`qwen2.5-coder:3b` under 12 GB, the tested `qwen2.5-coder:7b` up to 32 GB, `qwen2.5:14b` above), and downloads it with `ollama pull` only if you answer `y`. That download is the only time CodeHaven uses the internet. With [pipx](https://pipx.pypa.io/), `pipx install codehaven` replaces step 1 and puts the `codehaven` command on your path without a virtual environment.

After that, everything works offline. Each time, activate the environment and open the browser page:

```sh
source ~/.codehaven-venv/bin/activate
codehaven --gui --start-ollama
```

`--start-ollama` starts Ollama for this run if it is not already running, on `127.0.0.1` with its cloud features off, and stops it when CodeHaven exits. If Ollama is already running, for example the desktop app, CodeHaven uses it as it is. If something is missing, `codehaven --doctor` says what and prints the command that fixes it: Ollama itself, the model, and the optional tools for pictures, PDFs, isolated tests, and Git changes.

**Optional extras**, each only if you want the feature. None of them needs a particular folder. Run the `pip` line with CodeHaven's environment activated, so `pypdf` goes where CodeHaven can use it; `brew`, `apt`, and `ollama` install for the whole computer.

```sh
# Read code from pictures and scanned PDFs: Tesseract, a separate local program (not an Ollama model)
brew install tesseract           # Ubuntu or Debian: sudo apt install tesseract-ocr

# Search by meaning: a local embedding model
ollama pull nomic-embed-text

# Chat about PDFs: a PDF reader
python -m pip install pypdf      # with the environment activated; or: brew install poppler
# Scanned PDFs need both Poppler and Tesseract: brew install poppler tesseract
```

Tesseract is needed only for [pictures of code](#read-code-from-a-picture). On Windows, use an installer from the [Tesseract installation page](https://tesseract-ocr.github.io/tessdoc/Installation.html) and make sure `tesseract --version` works in a new terminal.

**From a clone of this repository**, for working on CodeHaven itself, run these from the repository's own folder, because the paths are relative to it:

```sh
git clone https://github.com/Walid-Ahmed/codehaven.git
cd codehaven
python3 scripts/start_ollama.py   # leave this terminal open; Ctrl+C stops the server
# in another terminal, in the same folder:
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
ollama pull qwen2.5-coder:7b
```

## How it is built

![CodeHaven architecture: the browser page and terminal feed a request router, which sends a request to a purpose-built helper or to the LangGraph agent loop with its five actions; local knowledge supplies passages; answer checks run before the cited answer is shown.](https://raw.githubusercontent.com/Walid-Ahmed/codehaven/main/docs/assets/codehaven-architecture.svg)

CodeHaven is one agent, five tools, and a set of purpose-built helpers. The [technical report](https://github.com/Walid-Ahmed/codehaven/blob/main/docs/TECHNICAL_REPORT.md) covers each part in depth.

### The workflow

1. **You ask**, in the browser page or the terminal.
2. **A router picks the path.** This is plain code, not a model. A request with a known shape, such as "explain my last commit", goes to a helper built for it. Every other question goes to the agent.
3. **Plain code gathers context first.** It retrieves relevant passages, preloads files the question names, and searches for the code names, quoted settings, and dotted names (`express.static`) it mentions. A small model often skips these steps when left alone.
4. **The agent loops.** The local model picks one action per step. The tool runs, and its result goes back to the model, until the model returns `finish`.
5. **The answer is checked.** Line numbers are looked up in the real file, and every citation must match code that was actually read.
6. **You get a cited answer.** Checked answers are saved for later sessions.

### The agent

There is one agent, not several. It is a [LangGraph](https://docs.langchain.com/oss/python/langgraph/graph-api) loop around a single local model. A small model that plans, delegates, and merges results spends its steps on coordination, so CodeHaven keeps the model's job narrow: pick the next action, then explain what the evidence shows.

### The tools

| Tool | What it does |
|---|---|
| `read` | Reads a project file, in pages for long files |
| `search` | Finds exact text and names the function each match is in |
| `retrieve` | Fetches ranked passages from the local index |
| `run_tests` | Runs unittest or pytest in a Docker container with networking off, after you approve |
| `run_python` | Off unless you start with `--allow-python`. Runs a short Python snippet the model writes, after you approve the code it shows you, in the same Docker sandbox as `run_tests` |
| `finish` | Returns the answer and the code parts it relies on |

No tool writes files. `edit` and `write` do not exist, and the model is corrected if it asks for them.

### The helpers

| Helper | Uses the model | How it works |
|---|---|---|
| Git changes | Yes | Reads the diff with read-only git commands, then explains it |
| File review | Yes | One function per model call, because a small model shown a whole file says "looks fine" |
| Project tour | Yes | The order comes from the import graph; the model adds one sentence per file |
| Call trace | Yes | The calls and callers come from parsed code; the model adds one sentence per function |
| Flashcards | Yes | The model writes the cards; the lines each answer is about are looked up |
| Test gaps | No | Lists public functions that no test file mentions |
| Structure map | No | Draws calls and imports from parsed code |
| Picture to code | No | Tesseract reads the picture and indentation is rebuilt |

### Local knowledge

Passages reach the model four ways: keyword ranking (BM25), definition lookup for names in the question, import following across Python, JavaScript, TypeScript, Go, Java, Rust, C, C++, C#, Ruby, PHP, Kotlin, and Swift, and optional [search by meaning](#search-by-meaning) with a local embedding model.

### The agent loop in detail

![How CodeHaven works: your task and local RAG passages build the prompt; the local model picks one tool per step (retrieve, search, read, run_tests) and each result loops back until it finishes with a checked answer, all on your machine. CodeHaven is read-only and never changes files.](https://raw.githubusercontent.com/Walid-Ahmed/codehaven/main/docs/assets/how-codehaven-works.svg)

A high-resolution [PNG version](https://github.com/Walid-Ahmed/codehaven/blob/main/docs/assets/how-codehaven-works.png) is available for slides.

```text
START -> model -> read, search, retrieve, or run_tests -> model
             |-> invalid reply -> correction message -> model (once)
             \-> finish -> END
                    tool at action limit -> limit -> END
```

The graph holds conversation messages, the current action, the action count, and the exit code in memory. It uses conditional edges to dispatch actions. There is no node that writes files. The action limit counts model responses, not internal graph nodes. Graph recursion has a separate guard sized to that limit. This version does not add persistent checkpoints.

If the model returns invalid JSON, an unknown action (including `edit` or `write`, which do not exist), missing fields, or a reply cut off at the token limit, no tool runs. The model gets one correction message explaining what was wrong, and the retry counts as a step. A second invalid reply in a row stops the task with exit code 1. Failures to reach Ollama are never retried.

Small models at temperature 0 sometimes repeat the same sentences until they hit the token limit. Replies are always streamed from Ollama, so a final answer that keeps repeating a phrase is stopped as soon as the loop is detected. The text before the repetition is kept as the answer, marked with a note. An answer that reaches its length limit ends at its last complete sentence, also with a note.

Identical actions are caught anywhere in a task, not only back to back, so alternating lookups stop early instead of using every step. An action may be repeated after compaction has removed its earlier result.

Implementation follows the [LangGraph graph API](https://docs.langchain.com/oss/python/langgraph/graph-api). Remote tracing is not supported. Every run is wrapped in [`tracing_context(enabled=False)`](https://docs.langchain.com/langsmith/trace-without-env-vars), so `LANGSMITH_TRACING`, `LANGCHAIN_TRACING_V2`, or an API key in your environment cannot turn uploads on. No tracing client is ever created. For timing and token details, use the local `Ollama metrics:` line printed after each model call.

## Chat in your browser

`codehaven --gui` opens a page in your browser:

1. **Pick a repository.** Type its path or click **Browse…** (Git repositories are marked), then click **Index**. Indexing a typical project takes a few seconds, and the page shows how many files it indexed. While it runs, **Index** becomes **Stop**: click it to end indexing, and the project that was open before stays open. Recent repositories are listed for one-click reopening.
   **Or upload a single file.** No folder needed for a quick question: click **Upload a file…** or drop a file anywhere on the page. Any UTF-8 text file up to 64 KB works, and every question is about that file, so "What does this file do?" works without naming it. The file is sent only to the local server, which reads a copy kept in a private temporary folder and deletes it when you open something else or stop the server; your original file is never touched. Hidden files such as `.env`, and names matched by `--exclude`, are refused. The paperclip button beside the question box and pasting a copied file do the same, and the conversation is kept when a file is opened this way.
   **Or download a GitHub repository (opt-in).** Start with `codehaven --gui --allow-clone` and the sidebar shows a box for an address such as `github.com/owner/repository`. This is the only time CodeHaven uses the internet, and only when you click **Download and index**: git on your computer downloads the latest snapshot (no history, tags, submodules, or Git LFS files; stopped after 3 minutes or 500 MB) into `~/CodeHaven/repos/owner/repository` (change it with `--clone-dir`). Nothing of yours is uploaded. The copy stays on your computer, so later it opens offline from **Recent**, and asking for the same address again opens it without downloading. Without `--allow-clone` the box is hidden, the server refuses to clone, and CodeHaven stays fully offline.
   **Private repositories.** CodeHaven never asks for, sees, or stores a GitHub password or token, and refuses addresses that contain one. A private repository downloads only if git on this computer is already signed in to an account that can read it: a credential helper (for example after `gh auth login`), or an SSH key with a `git@github.com:owner/repository.git` address. git is not allowed to prompt for a password or passphrase. Otherwise, clone it yourself with your usual tools and index the folder.
   **Or upload a notebook or a PDF.** The same button and drop area take a Jupyter notebook (`.ipynb`) or a PDF, up to 200 MB. See [Notebooks and PDFs](#notebooks-and-pdfs).
   **Or upload a picture of code.** The same button and drop area take a screenshot or photo of code, which CodeHaven turns into a file you can chat about and save. See [Read code from a picture](#read-code-from-a-picture).
2. **Pick a model.** **Settings** in the sidebar lists the chat models installed in Ollama on this computer, with `qwen2.5-coder:7b` selected when it is installed. That default is the model all of CodeHaven's tests were tuned and measured on; other models may answer differently, and the first answer after switching is slower while the model loads. Cloud-backed and embedding-only models are never offered.
3. **Ask questions.** Answers stream in as they are written. While one is being written, the **Ask** button becomes **Stop**: click it to end the answer at once, even while the model is still loading. The text written so far stays on the page, and a stopped question is not remembered by follow-ups or saved. **Make flashcards** turns into **Stop** the same way, and keeps the cards already made. Follow-up questions see your earlier questions and answers, and **New chat** starts over. Try "Explain this project", "Which function calls `checkout_total`?", or "Explain `src/app.py`".
   **Save a chat.** **Save chat…** in the sidebar saves the questions and answers on the page as a Markdown file, through your browser. Nothing is sent anywhere.
4. **Check the code.** Click a citation such as `inventory/store.py:27-29` to open those lines, highlighted, beside the chat. **Open in VS Code** above the code opens the same file at that line in VS Code, if it is installed; it is a link to a program on this computer, and nothing is sent anywhere.
5. **See how it got there.** Each answer can show the steps CodeHaven took. If a citation could not be checked against what was actually read, a yellow **Unverified** box says so.
6. **Study one file or a group of files.** The tabs above the chat add two study aids. Click **Choose files…** to tick the files they are about; with an uploaded file, that file is used.
   - **Map** draws the structure. For one file it shows its functions, classes, and methods as boxes, with an arrow from each caller to what it calls; for several files it shows which file imports which, with files you did not choose as dashed boxes, and clicking a file opens its inside view. Click a box to see its code. The map comes from parsing the code (never running it) and uses no model, so it appears at once. Imports are followed for Python, JavaScript, TypeScript, Go, Java, Rust, C, C++, C#, Ruby, PHP, Kotlin, and Swift; up to 40 files per map. Functions, methods, and types in Go, Java, Rust, C, C++, C#, Ruby, PHP, Kotlin, and Swift are found with the same kind of parser as JavaScript; their imports are read with line patterns (Swift files of one module need no imports, so none are drawn), so unusual import layouts and macros can be missed.
   - **Flashcards** asks the local model for question-and-answer cards, 3 to 6 per file for up to 8 files, one file at a time. Click a card or press Space to turn it over, use the arrow keys to move, and **Shuffle** or **Copy all as text** when you want. **Save for Anki…** saves the cards as a text file with one card per line, which Anki and most flashcard apps import. Each answer links to the lines it is about; those line numbers are looked up in the file from the name the model gave, so they are never invented. A card whose named part cannot be found says so.

7. **Come back to a chat.** Chats about a repository are saved on this computer and listed under **Saved chats** in the sidebar. Click one to reopen it: the page shows it again and follow-up questions remember it. See [Saved chats](#saved-chats).

Tips for good answers: name files and functions exactly (`Store.low_stock`, not "the stock function"), and ask one thing at a time.

**How follow-up memory works.** Each new question is sent with a short record of the conversation, not the whole chat, so the model keeps room for the code itself. The last two answers are kept nearly whole (up to 1,000 characters each), because follow-ups such as "and what does *it* return?" refer to them. Up to six older questions are kept as the question plus the first sentence of its answer. The whole record stays under about 3 KB, a quarter of the default prompt budget; the oldest questions are dropped first. The file paths and line ranges found so far are also carried forward, so follow-ups can cite them without searching again. Detailed tool output, such as file text read for an earlier question, is not carried over; the model reads it again if needed. The sidebar shows how many earlier questions are remembered. **New chat**, or reloading the page, starts with an empty memory; start one whenever you change topic, because an old topic can steer a new answer.

**Private and offline by design.** The page is served from `127.0.0.1` only and loads nothing from the internet: its Content-Security-Policy blocks any outside script, style, or font. Requests must carry a secret token from the link printed in the terminal and name this machine in their Host header, so other websites open in your browser cannot use the server to read your files. Only with `--allow-clone`, and only when you ask, does the server reach the internet, to download a GitHub repository. The page never runs tests. Only the list of recent repositories is kept, in your browser's local storage.

Options: `--workspace /path/to/repo` indexes a repository at startup, `--model NAME` picks the starting model, `--port 8737` sets a fixed port, `--no-browser` prints the link instead of opening it, and `--allow-clone` (with optional `--clone-dir FOLDER`) turns on downloading GitHub repositories. Ctrl+C in the terminal stops the server.

If every answer takes a minute or more, another program is probably using a different Ollama model at the same time; see [Local inference speed](#local-inference-speed).

## Explain your Git changes

Ask about your own work and CodeHaven reads the diff with git, then explains it with citations to the changed lines:

```sh
codehaven --workspace ~/dev/project 'Explain my uncommitted changes'
codehaven --workspace ~/dev/project 'What changed in my last commit?'
codehaven --workspace ~/dev/project 'Explain commit 8ec6e4f'
codehaven --workspace ~/dev/project 'Explain the staged changes'
```

In the browser page, a Git repository gets **My changes** and **Last commit** buttons on the empty chat.

- **Read-only.** Only `git diff`, `git log`, `git rev-parse`, and `git ls-files` are run. Nothing is staged, committed, checked out, or fetched, git is told not to refresh its index, and nothing uses the network.
- **Hidden files stay hidden.** Changes to files the workspace rules hide, such as `.env` or `--exclude` patterns, are counted but never shown to the model.
- **Large diffs.** The diff must fit in half the prompt budget. Files the question names come first, then the smallest changes; the answer says which files were not fully shown, and you can ask about one by name ("Explain the changes to `store.py` in my last commit").
- **No changes, no model.** "There are no uncommitted changes" is answered at once from git.
- **Not remembered.** "My last commit" means something else tomorrow, so these answers are never saved to long-term memory.
- **Line numbers** are those of the file after the change. For an older commit the file may have changed since, and a citation that no longer matches is marked **Unverified**.

## Review a file

```sh
codehaven --workspace ~/dev/project 'Review inventory/store.py'
```

CodeHaven checks the file one function at a time, up to 12 functions with one model call each, and lists likely bugs, missing checks, and unclear names, most serious first. Each finding cites the lines of the function it is about; those lines come from parsing the file, not from the model. With an uploaded file, the **Review** button does the same.

Shown a whole file, a small model tends to answer "looks fine". Shown one function and asked to state what it promises and what it really does, it notices when the two differ, such as a docstring that says "at or below" above code that uses `<`. A review is still a list of leads to verify, not proof: the model can miss a bug or flag correct code, and it sees one function at a time. Under that function it is shown the first lines (the signature and the docstring's first line) of the functions it calls in the same file, so it can notice a call with the wrong arguments; it does not see their bodies, or functions in other files. Nothing is changed; fixes are described, never applied.

## Test gaps and a project tour

Two answers come from parsing the whole project rather than from searching it:

- **Test gaps.** "Which functions have no tests?" lists every public function and method whose name appears in no test file, grouped so the files with the most gaps come first. No model is used, so it is instant. It is a name check, not coverage measurement: a function reached only through another function is still listed.
- **Project tour.** "Give me a project tour" returns an ordered reading list of up to 8 files: the README, then the entry point (the file that reaches the most of the project through its imports), then what it imports, most widely used first. The order and the reason for each step come from the import graph; the local model adds one sentence per file. Tests are left out. Imports are followed for Python, JavaScript, TypeScript, Go, Java, Rust, C, C++, C#, Ruby, PHP, Kotlin, and Swift.

Both have buttons on the empty chat in the browser page, and neither is saved to long-term memory, because a saved copy would not notice a new test or file.

## Trace a function

```sh
codehaven --workspace ~/dev/project 'Trace checkout_total'
codehaven --workspace ~/dev/project 'What happens when Store.add is called?'
```

CodeHaven lists the functions the named one calls, the functions those call, and where it is called from:

```text
Call path of checkout_total: 3 functions, up to 3 calls deep, found by parsing the code.
1. inventory/pricing.py:15-18 checkout_total: Applies the discount to the subtotal and returns it with tax.
  2. inventory/pricing.py:5-8 apply_discount (called by checkout_total): ...
  3. inventory/pricing.py:11-12 with_tax (called by checkout_total): ...
Called from: app/main.py:21 in checkout
```

- **The path is parsed, not guessed.** The order, the line ranges, and the callers come from the parsed code. The local model writes only the one sentence after each function, from that function alone.
- **Limits.** Up to 3 calls deep and 8 functions; the answer says how many calls were left out, and you can trace one of them by name.
- **What is followed.** A call to a function in the same file, in a file it imports, or to the only function of that name in the project. `self.add()` means the same class. A call on another object, such as `file.flush()`, is not followed, and neither are calls through a variable, a decorator, or inheritance. A name inside a string or a comment is not a call.
- **Same name twice.** Name the method with its class (`Store.add`); otherwise the first match is traced and the others are listed.
- Works for Python, JavaScript, TypeScript, Go, Java, Rust, C, C++, C#, Ruby, PHP, Kotlin, and Swift. A question with a condition, such as "what happens when `add` is called with a negative price?", is answered by the normal workflow instead.

## Notebooks and PDFs

Upload, drop, attach, or paste a Jupyter notebook (`.ipynb`) or a PDF, up to 200 MB, and chat about it like any single file. It is read into a text file on this computer, which you can view and save from the page; your original is never changed.

- **Notebook.** Code and Markdown cells become one file (`analysis.ipynb` becomes `analysis.py` for a Python notebook). Each cell starts with a `# %% Cell 3` line, Markdown becomes comments, and `%magic` and `!shell` lines are commented out so the file stays valid Python. Outputs and pictures are left out.
- **PDF.** The text of each page is kept under a `===== Page 3 =====` line, with indentation preserved where the PDF allows. This needs either the `pypdf` package or the `pdftotext` program (Poppler) on this computer; if neither is there, CodeHaven says how to install one and everything else keeps working. Columns and tables can lose their layout. A scanned PDF holds pictures, not text, so CodeHaven reads its pages itself: each page is drawn as a picture by Poppler's `pdftoppm` and read by Tesseract, several pages at once, on this computer. A 29-page, 23 MB scan takes about 20 seconds. This needs Poppler and Tesseract (`brew install poppler tesseract`; Ubuntu or Debian: `sudo apt install poppler-utils tesseract-ocr`); without them, CodeHaven says how to get them.
- **Code printed to PDF, back into files.** Ask "turn this PDF into .py files" and CodeHaven rebuilds each file a printed listing shows, from its `File - name.py` header and the line number before each line, by plain code: wrapped lines are joined, pages are put back together, and indentation is kept. Each file gets a Save button. Scanned text can misread a character, so the answer names the first line to check in any Python file that does not parse.
- **Length.** CodeHaven reads 64 KB of text at once, so a longer document is cut at a cell or page boundary and the note says how much was kept.

## Read code from a picture

CodeHaven can read the code in a screenshot or photo and turn it into a `.py` file, offline. This needs [Tesseract](https://tesseract-ocr.github.io/tessdoc/Installation.html) installed on this computer (step 4 of [Get started](#get-started)); check with `tesseract --version`. If it is missing, CodeHaven says so and shows the install command, and everything else keeps working.

**In the browser page:**

1. Start `codehaven --gui`.
2. Give it the picture in any of four ways: click the paperclip button beside the question box, paste a copied screenshot with Cmd+V (Ctrl+V on Windows and Linux), drop the picture anywhere on the page, or click **Upload a file…** in the sidebar. PNG and JPEG pictures up to 8 MB and 40 megapixels work.
3. After a few seconds a note in the chat and in the sidebar says how many lines were read, for example `Read 18 lines from the picture shot.png into shot.py`, and the chat is now about the new file `shot.py`. A pasted screenshot has no name of its own, so it becomes `image.py`.
4. Check the text. The note lists the lines to compare with the picture; click a line number, or **View shot.py**, to see it. For Python it also says whether the file is valid Python and, if not, the first line that is wrong.
5. Click **Save shot.py…** to save the file through your browser, or ask questions about it first ("What does this file do?"), draw its map, or make flashcards.

The picture is read as soon as it arrives; you do not need to ask for it in the chat, and typing "I will send a picture" does nothing by itself. The conversation is kept: earlier questions and answers stay on the page and follow-up questions still remember them. Because the picture's file replaces what was open before, citations in those earlier answers no longer open, and questions are now answered from the new file. Click **New chat** to start over.

**From the terminal**, without the browser or the model:

```sh
codehaven --ocr /path/to/shot.png                      # writes /path/to/shot.py
codehaven --ocr /path/to/shot.png --out ~/code/area.py # choose the file to write
```

The command prints the lines to check and never replaces a file: if the target exists, it stops and asks for another name with `--out`.

What to expect:

- **The file name.** `shot.png` becomes `shot.py`. A picture named after its code, such as `cart.js.png`, keeps that name (`cart.js`); only `.py` files get the Python check.
- **Indentation is kept.** Tesseract returns each word with its position, and CodeHaven rebuilds the leading spaces, the spacing between words, and blank lines from those positions. An editor's line-number column is dropped.
- **Mistakes happen.** Reading a picture is never perfect: a quote, colon, or look-alike character (`l` and `1`, `O` and `0`) can be wrong, so compare the listed lines before running the code. Two common misreadings are repaired and listed: curly quotes and long dashes become plain ones, and `@` becomes `0`, because coding fonts draw zero with a slash (decorators such as `@property` are left alone).
- **Best results.** Use a sharp screenshot cropped to the code, light or dark theme. Photos of a screen, small text, and pictures with menus or several columns read poorly. Only English letters and code symbols are read.
- **Private.** Tesseract runs on this computer on a temporary copy of the picture, which is deleted as soon as it is read. In the browser page the text is kept in the same private temporary folder as any uploaded file and deleted when you open something else. Your picture is never changed.

## Long-term memory

CodeHaven keeps answers about a repository on this computer and uses them again in later sessions, in the browser page and in the terminal. It is on by default; start with `--no-remember` and nothing is saved to disk:

```bash
codehaven --gui --no-remember
```

- **What is saved.** Only answers that passed the answer checks and cite lines of code. Unverified answers, and answers about an uploaded file, are never saved.
- **Where.** One file per repository in `~/CodeHaven/memory` (change it with `--memory-dir`), readable by your user only. Nothing is written inside the repository, and nothing leaves the computer.
- **When it is used.** A new question brings back at most two saved answers that share its key words, shown to the model as notes from earlier sessions.
- **When it is dropped.** Each saved answer records a fingerprint of the files it cites. If any of them has changed, the answer is deleted instead of being trusted. Up to 200 answers are kept per repository; the oldest go first.
- **Forgetting.** Click **Forget this project** under **Settings** in the page's sidebar, or run `codehaven --forget --workspace ~/dev/project`.

## Saved chats

The browser page keeps your chats about a repository on this computer, so a reloaded page or a restarted server does not lose them. It is on by default, and `--no-remember` saves nothing.

- **Where.** One file per repository in `~/CodeHaven/chats` (change it with `--chats-dir`), readable by your user only. Up to 30 chats per repository, 60 questions each; the oldest go first.
- **Reopening.** Click a chat under **Saved chats**. Follow-up questions remember it the same way as when it was live. A reloaded page still starts a new chat, so follow-ups never use context you cannot see.
- **Stale code.** A saved chat records what was said, not a checked fact. The code may have changed since, so its citations open the files as they are now.
- **Deleting.** The × beside a chat deletes it. **Forget this project** under **Settings**, or `codehaven --forget`, deletes all of them along with the saved answers.
- Chats about an uploaded file are never saved.

## Search by meaning

Key-word search finds "late fee" only where those words appear. With a local embedding model installed, CodeHaven also compares the meaning of your question with every indexed passage, so "what stops the model from repeating itself?" finds a class named `RepetitionGuard`. The two rankings are mixed, so exact names still win.

```sh
ollama pull nomic-embed-text     # once, while online
codehaven --doctor               # prints "Meaning search: nomic-embed-text:latest"
```

- **Local.** The embedding model is a second, small Ollama model on this computer, reached over loopback like the chat model. Nothing leaves the machine. Cloud-backed models are never used.
- **Automatic.** It is on when an embedding model is installed and off otherwise. `--no-semantic` turns it off, and `--embed-model NAME` picks one; without it, the first installed of `nomic-embed-text`, `embeddinggemma`, `mxbai-embed-large`, `bge-m3`, `snowflake-arctic-embed`, and `all-minilm` is used.
- **First run.** Every passage is embedded once, at roughly 20 passages a second on a laptop, so a mid-sized project takes under a minute. The command waits up to 60 seconds and the page up to 15; the rest is prepared in the background while you ask questions, which use what is ready.
- **Saved vectors.** Vectors are kept in `~/CodeHaven/index` (change it with `--index-dir`), one file per repository, readable by your user only, so later runs embed only changed passages. The file holds numbers and hashes, never code text. With `--no-remember` nothing is written and vectors live in memory only.
- **Saved keyword index.** The keyword index is kept beside the vectors, one `.keywords` file per repository, readable by your user only. It holds each file's size, modification time, and text hash, the word counts of its passages, and its parsed outline (names, line numbers, imports), never a passage's text. Each file is read again and its hash compared, so a changed file is always indexed afresh. `--no-remember` writes nothing, and `--forget` or **Forget this project** deletes it.
- **Failure is harmless.** If the embedding model stops answering, a one-line note says so and search goes back to key words for the session.
- **Memory.** A small embedding model (about 300 MB) normally fits beside the chat model. On a machine short of memory Ollama may swap the two, which slows every step; use `--no-semantic` there. See [Local inference speed](#local-inference-speed).

The evaluation harness keeps using key-word search alone, so its results stay comparable from run to run.

## Ask in Arabic

Ask in Arabic and CodeHaven answers in Arabic, in the browser page and in the terminal:

```sh
codehaven --workspace ~/dev/project 'اشرح الدالة `checkout_total`'
codehaven --workspace ~/dev/project 'ما الذي تغير في آخر commit؟'
```

- **Nothing to switch on.** A question written mostly in Arabic is answered in Arabic. Quoted text, file paths, and code names do not count when the language is decided, so an English question that names an Arabic file stays English.
- **Citations stay as they are.** File paths, names from the code, and `path:line` citations are kept in Latin letters and Western digits, and are checked the same way as for English.
- **The same requests work.** Asking in Arabic for your Git changes, a file review, test gaps, or a project tour reaches the same helper as in English.
- **Spelling variants match.** Short vowels, the forms of alef, a final ى or ة, and Arabic-Indic digits are folded to one spelling, and "ال" and common endings are dropped, so الدوال finds دوال.
- **Right to left.** The page lays out Arabic questions and answers right to left, while code and citations stay left to right.
- **The page in Arabic.** The **العربية** button in the top bar shows the whole page in Arabic, laid out right to left, with Arabic suggested questions; **English** switches back. English stays the default, and the choice is remembered in your browser only. In the Arabic page, flashcards are written in Arabic too.
- **Reports in Arabic.** A file review, the test-gap list, and the project tour asked for in Arabic come back in Arabic, including the sentences CodeHaven writes itself. Error messages from the server and the step log under an answer stay in English.
- **Finding code.** Code is written in Latin letters, so an Arabic question finds it through the names it mentions, through Arabic comments and documentation in the project, and through [search by meaning](#search-by-meaning) when the embedding model handles Arabic (`bge-m3` does).
- **Expect less polish.** The default 7B model writes weaker Arabic than English, and the evals measure English questions only. English questions get exactly the same prompts as before.

## Use it from the terminal

The same assistant works without the browser. Check that Ollama and the model are ready, then ask a question:

```sh
codehaven --doctor
codehaven --workspace /absolute/path/to/project 'Explain this project'
```

Ask for a change and you get an explanation, not an edit:

```sh
codehaven --workspace /absolute/path/to/project \
  'Fix Store.low_stock so items exactly at the threshold are included'
```

The answer names the lines to change (here `inventory/store.py:27-29`), says what to change them to (`<` becomes `<=`), and leaves your file untouched.

For several questions in a row, start an interactive session. Follow-ups remember up to eight earlier questions, the same way as in the browser page, and the index refreshes between questions. A single `codehaven 'question'` command has no memory. Type `/reset` to forget earlier answers and `exit` to quit:

```sh
codehaven --workspace /absolute/path/to/project --interactive
```

Typed at a terminal with no question, plain `codehaven` starts the same session in the current folder.

To ask across several repositories at once, such as a backend and its frontend, add each extra one with `--also`: `codehaven --workspace ~/dev/api --also ~/dev/web -i`. They are indexed together and paths are shown from their common parent (`api/server.py`, `web/src/client.js`); nothing else under that parent is read. On the page, put the full paths in the folder box separated by `;`.

In a session, and in the page's question box, slash commands are short forms of the requests below: `/trace name`, `/review file`, `/why path:line`, `/impact name`, `/explain name`, `/tour`, `/onboard`, `/diagram [name]`, `/deps`, `/scan`, `/gaps`, `/changes`, `/review-changes`, `/commit`, `/pr`, `/export`, and `/undo`. `/help` lists them. The up and down arrows bring back earlier questions.

To let the model check something by running it, such as what a function returns for a sample input, add `--allow-python`. The model can then ask to run a short Python snippet (up to 8,000 bytes). CodeHaven prints the code and runs it only if you answer `y`, in the same Docker container as [isolated tests](#run-isolated-project-tests): no network, a read-only copy of the project as its working directory, 30 seconds, and only the packages in the test image. It cannot change your files. Without the flag the action does not exist and the prompts are exactly as before. The browser page does not offer it yet, because it has no way to ask you to approve the code.

If something goes wrong that CodeHaven did not expect, it says so in one sentence and the session carries on. Set `CODEHAVEN_DEBUG=1` to also print the full traceback, for a bug report.

Answers stream to the terminal as the model writes them; add `--no-stream` to print each answer only once it is complete. `codehaven`, `offline-agent`, and `python -m offline_agent` are the same command (on Windows, use `python -m offline_agent`). Reinstall the package after updating to register the commands.

## Use it from VS Code

The [VS Code extension](https://github.com/Walid-Ahmed/codehaven/tree/main/editors/vscode) adds commands to ask about the open folder, explain the file or the selected lines, and trace the function under the cursor. It turns every `path:line` citation in a terminal into a link that opens the cited lines. It runs the `codehaven` command on this computer and holds no model of its own; see [its README](https://github.com/Walid-Ahmed/codehaven/blob/main/editors/vscode/README.md) to install it. Its logic is tested without VS Code, but it has not yet been tried inside a running VS Code.

## Choosing a model

`qwen2.5-coder:7b` is the default and the tested model. To use another installed local model, choose it in the browser page or pass `--model`:

```sh
codehaven --model qwen2.5:14b --workspace /path/to/project 'Explain this project'
```

Measured on 34 questions about three real libraries (see [docs/EVALS.md](https://github.com/Walid-Ahmed/codehaven/blob/main/docs/EVALS.md)), with the same code and one run each:

| Model | Size on disk | Correct | Verified | Time for 34 questions | Per question |
|---|---|---|---|---|---|
| `qwen2.5-coder:7b` (the default) | 4.7 GB | 31/34 (91%) | 21/34 | 1,188 s | 35 s |
| `qwen2.5:14b` | 9.0 GB | 31/34 (91%) | 28/34 | 2,031 s | 60 s |
| `llama3` (8B) | 4.7 GB | 25/34 (74%) | 25/34 | 909 s | 27 s |
| `qwen2.5:0.5b` | 0.4 GB | 13/34 (38%) | 9/34 | 479 s | 14 s |

"Correct" means the answer holds the facts; "verified" means every citation in it also points at lines the model was shown. The default gets as many answers right as the 14B model in a little over half the time. The 14B model is the more careful one: use it if you have about 10 GB of memory to spare and would rather wait than re-check a citation. The prompts were tuned on the default, so the others are measured on prompts written for a different model.

Names of cloud models (ending in `-cloud` or `:cloud`) are refused, and so are models Ollama reports as remote-backed or embedding-only. With `--gui`, if the default model is not installed, CodeHaven starts with another installed chat model.

## Ollama and offline use

The [startup script](https://github.com/Walid-Ahmed/codehaven/blob/main/scripts/start_ollama.py) sets `OLLAMA_NO_CLOUD=1` and binds the server to `127.0.0.1:11434`, following [Ollama's local-only instructions](https://docs.ollama.com/faq). It is in the repository, not in the installed package, so run it from the root of a clone, on macOS, Linux, or Windows (use `python` if that is your Python command). With an installed `codehaven`, `codehaven --start-ollama` does the same for one run. Leave that terminal open; Ctrl+C stops the server. Check its logs for `Ollama cloud disabled: true`.

If Ollama is already running, the script checks its local API, prints a friendly message, and exits successfully without launching a second server. It cannot change or verify that server's cloud setting. To enforce `OLLAMA_NO_CLOUD=1`, quit the existing desktop app or stop its service, then run the script again. An unrecognized listener on the port still produces an error. These environment settings apply only to a server launched by the script.

After downloading a model, disconnect from the internet to use it offline. Disabling cloud features does not block model downloads or all network traffic. CodeHaven checks that the model is installed and rejects remote-backed and cloud models; a loopback URL alone cannot guarantee how a separately configured server performs inference. Installation downloads LangGraph and its dependencies; runtime does not require internet access. Reading code from a picture runs Tesseract, a separate program installed once; it works offline and makes no network connection.

## What v0.14 does

Also new in 0.14: CodeHaven can change code when you start it with `--allow-edits`, always after you approve the diff, with undo (see [Change code](#change-code-opt-in)). New answers made by plain code: libraries, a security and secrets scan, what a change would break, why a line is there (git blame), an onboarding guide, Mermaid diagrams, and a one-file project report. It explains a pasted stack trace, reviews only the functions your changes touched, writes commit messages and PR descriptions, saves answers as Markdown, asks across several repositories (`--also`), takes slash commands (`/help`), and parses C, C++, C#, Ruby, PHP, Kotlin, and Swift. An answer that fails its checks is sent back to the model once. `codehaven --setup` gets a new computer ready, and the VS Code extension has a chat panel.

New in 0.14: faster on large projects and clearer when something goes wrong. The keyword index is saved between runs, so a large repository reopens in about a quarter of the time (FastAPI, 2,400 files: 8.5 s on 0.13, 2.0 s), and after you edit a file only that file is indexed again (8.5 s to 2.8 s). Listing, searching, and checking for changed files are two to three times faster. An answer whose cited lines use code that is not in the repository, such as a library or a file that was never checked in, says so under its own heading. When preloaded files leave too little room in the prompt, the reference excerpts are retrieved again to fit, instead of being gathered and then compacted away. Plain `codehaven` at a terminal starts an interactive session with arrow-key history. An unexpected problem is explained in a sentence in the terminal and on the page, never as a traceback or a bare "Failed to fetch".

New in 0.13: looks for each value an answer reports (a quoted string or a number) in the code the model was shown. A value on the lines the answer cites needs nothing; a value shown on another line gets a citation of that line; a value on no shown line was not read from the code, and the answer is marked **Unverified**. On the seven real repositories this flags two wrong answers the citation checks passed, including an OpenAPI version of `3.0.2` (it is `3.1.0`), and one correct answer whose quoted code the model made up. No correct answer was lost. See [the eval results](https://github.com/Walid-Ahmed/codehaven/blob/main/docs/EVALS.md).

New in 0.12: searches for quoted settings and dotted names a question mentions, so an answer that is one line somewhere in the project is found; checks citations against every line the model was shown, and cites the code names an uncited answer mentions; sees project files of up to 1 MB, where files over 64 KB, often a project's central modules, were invisible before; stops indexing and downloads from the page; and is measured on a fourth, much larger repository. On the real repositories nearly every correct answer now passes the answer checks (39 of 41, from 26 of 40). The checks confirm that an answer cites lines the model was shown, not that it read them right, so read **Unverified** as "a citation does not hold" and a checked answer as "quick to check at the cited lines". See [the eval results](https://github.com/Walid-Ahmed/codehaven/blob/main/docs/EVALS.md).

New in 0.11: shows the model the definitions a question names, with the constants they use, before it answers; traces a function's calls and callers; stops an answer in progress; indexes projects of up to 5,000 files and keeps the index while nothing changes; parses Go, Java, and Rust with Tree-sitter; starts Ollama for a run and says what is missing; saves chats and flashcards; adds a VS Code extension; and is tested on macOS, Windows, and Linux, with evals on three real repositories.

New in 0.10: explains Git changes, reviews a file one function at a time, lists functions with no tests, suggests a reading order, reads notebooks and PDFs, saves chats, searches by meaning with a local embedding model, and follows Go, Java, and Rust imports.

- Never changes files. The only actions are `read`, `search`, `retrieve`, `run_tests`, and `finish`, and the workspace layer has no write method. The one file CodeHaven writes for you is the new file `--ocr` makes from a picture, and it refuses to replace an existing file.
- Lists up to 5,000 visible project files and lets the model read selected UTF-8 files.
- Reads long files in pages. Content such as `120-180` asks for a line range. A read that would not fit in half the prompt budget returns whole lines up to that size and names the next range to request, so evidence is never silently truncated.
- Preloads up to two files that your task names, such as `explain chapter-06/gateway/app/main.py`, with line numbers for citing. The model starts with the file's lines instead of spending steps finding and reading it, and those lines count as evidence for citations. A file too long to fit shows its start, its end, and the lines around any code-like name in the task, such as `SKU-0042`, because the answer is often not on the first page. A plain file name like `store.py` counts only if exactly one file has that name. Hidden and excluded files are never preloaded.
- Searches the project for code names in a question, such as `apply_discount` or `applyCoupon`, before the model's first step, and shows each match with the function it is in. Left alone, the model often answered "who calls X?" from the definition without searching.
- Also searches for a question's quoted settings and dotted names, because their answer is often one line somewhere in the project: `'trust proxy'` finds `this.set('trust proxy', false)`, and `express.static` finds `exports.static = require('serve-static')`. A dotted name is searched as an assignment (`.static =`) and as a quoted key (`'static'`). Only matches in source files are shown for these, source files are listed before tests and docs for code names too, and keyword retrieval, which brings examples and documentation first, is no longer the only way in.
- Adds citations to an answer that has none, for the code names it mentions, taken from lines the model was actually shown and listed under their own heading. The model often writes a correct sentence about `checkout_total` without citing it. A name that appears on no shown line adds nothing, so nothing is made up, and a citation the model wrote itself is still checked as before.
- Shows the model the code a question names before its first step. A function, method, or class that the question names in backticks, with a dot (`Response.ok`, `app.listen`), an underscore, camelCase, or as a capitalised class name is looked up in the parsed code, and its lines are put in the prompt with their numbers. A definition too long to show whole, usually a class, is shown as its start, its end, and the lines around the question's own words. Under it come the values of the constants those lines use (`DEFAULT_POOLSIZE = 10`, from whichever file sets it) and, for a class, the classes that inherit from it. On real repositories the model answers from what it is shown at its first step, and without these lines it guessed. Plain English words are never looked up.
- Cites a line the model was shown when it names the right thing in the wrong place, such as the file that imports a constant instead of the file that sets it. The answer is then checkable instead of being marked unverified.
- Answers questions and change requests in a stricter format: an answer plus up to 10 points. Each point names a part of the code: a function, class, `Class.method`, variable, route such as `/health`, `imports`, a whole file, or a line such as a table row. CodeHaven finds that part's real lines and prints `path:start-end` from them, because small models describe code well but make up line numbers. Python files are parsed, never run; other names match the first line that mentions them. A point naming a file beside the wrong folder is matched to the one file with that name. A range is narrowed to the lines the model actually saw. A name that cannot be found is shown as not found and flagged. Explaining a named file limits the overview to a short paragraph.
- Search results name the enclosing function or class of each match and mark definitions.
- Draws a structure map of one file (its parts and which call which) or of several files (which imports which) by parsing the code, without the model.
- Writes flashcards about chosen files with the local model, and looks up the lines each answer is about instead of trusting the model's numbers.
- Reads the code in a PNG or JPEG picture into a new file with Tesseract on this computer, rebuilding indentation and listing the lines to check.
- Remembers checked, cited answers per repository between sessions, and deletes a saved answer as soon as a file it cites changes.
- Runs unittest or pytest in isolated Docker containers after approval, with networking disabled, read-only project snapshots, a 30-second timeout, and bounded output. Tests cannot change your project.
- Keeps long tasks within the prompt budget by first replacing older tool results and file contents with one-line stubs, oldest first, such as `Tool result for read big.py … [Older result compacted: 9,412 bytes omitted]`. Older messages are dropped only if that is not enough.
- Lists, searches, indexes, and reads project files of up to 1 MB, in pages of at most 64 KB, and limits tasks to 12 steps by default (maximum 30). Large projects keep their central modules in big files: FastAPI's `routing.py` is 176 KB.
- Rejects traversal, hidden paths, and symlinks.
- Connects only to numeric HTTP loopback endpoints, with proxies and redirects disabled.

Use `--endpoint http://127.0.0.1:11434` for a different local port and `--max-steps 20` for longer tasks. Exit codes: 0 finished/doctor passed, 1 error, 2 step limit or unverified answer, 130 interrupted. A checked answer is not proof that the explanation is right; read the cited lines.

## File exclusions

File listing, search, RAG indexing, dependency retrieval, and direct reads respect root and nested `.gitignore` / `.agentignore` rules. Add persistent agent-only rules to `.agentignore`, or pass extra patterns:

```sh
codehaven --workspace /path/to/repo \
  --exclude 'private/**' --exclude '*.pem' 'Explain this project'
```

Hidden/built-in paths stay blocked. User exclusions add restrictions; they cannot undo Git ignores. Rules apply to tracked files too. [Exclusion details](https://github.com/Walid-Ahmed/codehaven/blob/main/docs/EXCLUSIONS.md) cover precedence, negation, root scope, and reference libraries.

## Change code (opt-in)

CodeHaven answers a change request by explaining the change, unless you start it with `--allow-edits` (in the terminal, or with `--gui`). Then it can make the change, always after showing you the diff: in the terminal you answer `y` or `n`, and on the page you click **Apply** or **Decline** under the diff. **Undo last change** in the page's sidebar does the same as `/undo`.

| You ask | What happens |
|---|---|
| "Fix `low_stock` in store.py so items at the threshold count" | The model proposes exact replacements; you see the diff and answer `y` or `n` |
| "Fix the code until the tests pass" | The tests run in the Docker sandbox; a failure goes back to the model, up to 3 rounds, each diff approved by you |
| "Write tests for `low_stock`" | New tests in a new or existing test file, in the style of your other tests |
| "Add docstrings to store.py" | Docstrings for the functions and classes that have none, and no other change |
| "Rename `low_stock` to `below_threshold`" | Done by plain code, not the model: whole-word replacement in every code file that uses the name |
| "Write a README" / "Write architecture notes" | Written from the project tour and the libraries list |
| "Apply the review findings in store.py" | The file is reviewed function by function, and the model fixes what the review found |

An edit must copy the text it replaces exactly, and that text must occur once, in a file CodeHaven may read: hidden, excluded, linked, and outside files are never changed. A file that changed while you were reading the diff is not overwritten. CodeHaven saves the original file contents outside the repository in `~/CodeHaven/undo` before applying a change. Use `/undo` in a session or `codehaven --undo` to restore an applied change or recover an interrupted one. Undo checks for later edits before restoring files. Everything stays offline.

## Code that is not in the repository

When the lines an answer cites use code the repository does not hold, the answer says so under the heading "Code these lines use that is not in this repository". It lists each import: a library, such as `requests` or `jsonwebtoken`, or a relative import of a file that is not there, with the line that imports it. Only imports whose name appears on the cited lines are listed, and Python's standard library and Node's built-in modules are left out, because the model already knows them. Imports are found by parsing Python, JavaScript, and TypeScript; nothing is run. The note is not a citation, so it never makes an answer unverified; it tells you where the answer stops being able to show you the code.

## Local reference knowledge base (RAG)

The repository selected by `--workspace` is automatically indexed for RAG. CodeHaven retrieves relevant source code, README/documentation, and common configuration/build files before answering, with citations such as `repo/src/orders.py:1-25`. No separate indexing command is needed. For Python and JavaScript/TypeScript, retrieval also follows local imports up to two hops and adds relevant dependency passages, even when they do not match the question keywords.

```sh
codehaven --workspace /path/to/repo 'Explain how order validation works'
```

**You can also add your own reference documents.** Put `.md`, `.txt`, or `.rst` files in your project's `knowledge/` folder, or use `--knowledge-base /path/to/references`. Bundled LangGraph documentation notes cover graph construction, checkpointing, and approval interrupts, with official source links. They are available to RAG automatically, offline, and are project-authored notes rather than the complete official manual. Reference folders inside the workspace must be allowed by its ignore rules. If `knowledge/` is ignored (as in this repository), use an external reference library instead.

```sh
codehaven --workspace /path/to/project --knowledge-base /path/to/references \
  'Use my references to explain LangGraph conditional edges'
```

The model can call `retrieve` for more passages, with source and line citations. Indexing and retrieval run entirely on your device using BM25 keyword ranking. No vector database, embeddings, extra model, or internet access is needed. Startup reports the repository-file count and warns if index limits were reached. The index is built at the start of each run. Between questions in a session CodeHaven lists the files again and rebuilds the index only if a file was added, removed, or changed, so edits you make yourself are picked up and an unchanged project costs almost nothing. A project at the 5,000-file limit takes about 8 seconds to index and about 1 second to check. For a larger project, open the subfolder you are working in. See [how to add manuals and your own references](https://github.com/Walid-Ahmed/codehaven/blob/main/docs/KNOWLEDGE_BASE.md) for supported formats, limits, and examples.

## Dependency-aware retrieval and complete functions

If `orders.py` imports a helper from `pricing.py`, retrieval can include the pricing definition too. Python AST and local Tree-sitter JavaScript/TypeScript parsers analyze code without executing it. Supported JS/TS imports include relative ES imports, re-exports, literal `require()`, directory `index` files, and common `.js` specifiers pointing to `.ts` source. Package imports, computed/dynamic paths, and tsconfig/bundler aliases remain unresolved.

Retrieval prefers complete parsed functions, methods, classes, and supported TS declarations when they fit. Results mark `symbol_complete: true` for full symbols or `false` when falling back to a partial excerpt. A symbol also carries the values of up to three module constants it uses, such as `MAX_GUESTS = 4`, because the answer is often the value rather than the name. Retrieval considers different files before repeatedly selecting chunks from one file, reserves space for dependencies, and skips candidates that cannot fit instead of ending retrieval immediately.

Words are reduced to simple stems and identifiers are split at underscores and camelCase, so "restocking" finds `restock` and "apply discount" finds both `applyDiscount` and `apply_discount`. The bundled LangGraph notes are left out of results when a question does not mention LangGraph and the project has matches of its own.

Up to four keyword matches and four dependency passages share a configurable UTF-8 JSON budget (CLI default 4,000 bytes). For example:

```sh
codehaven --workspace /path/to/repo --retrieval-budget 8000 \
  'Explain checkout_total and its imported helpers'
```

`--retrieval-budget` accepts 2,000–16,000 bytes. It controls retrieved context only; it does not measure model tokens or cap accumulated conversation history. Imports are followed up to two hops over already indexed files. See [retrieval details](https://github.com/Walid-Ahmed/codehaven/blob/main/docs/KNOWLEDGE_BASE.md#retrieval-budgets-and-complete-symbols) for metadata and limitations.

## Local inference speed

**Check this first if every step takes a minute or more.** Ollama unloads a model when another one needs the memory. If another program is using a different model at the same time and both do not fit, Ollama swaps them on every request, and most of each step goes to reloading. This has been measured at 35–113 seconds of loading per step on a 24 GB machine. CodeHaven warns at startup when another model is loaded, and warns during a run when a later step had to reload. Check with `ollama ps`, and stop the other program for much faster runs.

Model requests wait up to 10 minutes for a response, so a slow reload does not fail the task.

CodeHaven sends a task-ranked sample of at most 40 paths / 2,000 bytes instead of the entire file list. Ollama requests keep the model loaded for 30 minutes and preserve the conversation prefix until compaction is necessary, allowing server prompt-cache reuse when available. The keyword index is kept on disk, so a repository reopens quickly (see [Search by meaning](#search-by-meaning) for what it holds), and only sessions (`--interactive` or the browser page) carry recent answers between questions. Another client or model unloading can prevent reuse.

`--prompt-budget` bounds message content plus a small per-message allowance (default 12,000 UTF-8 bytes). Older evidence is omitted when necessary; oversized recent evidence is marked incomplete. System rules and the original task stay. This is a byte budget, not an exact token count. Full graph history stays in RAM. Requests reserve a context window of at least 8,192 tokens, increasing with the configured budgets; larger settings consume more memory and may run slower.

Responses are limited to 1,024 tokens per action. A response stopped by that limit is rejected before any action is executed. For longer answers, raise the limits:

```sh
codehaven --max-output-tokens 4096 --prompt-budget 24000 \
  --workspace /path/to/project 'Explain the whole request pipeline'
```

Output limits accept 256–8,192 tokens; prompt budgets accept 8,000–64,000 bytes. Small tasks with the defaults should require less prompt processing, but performance still depends on hardware, context, and Ollama. No fixed speed improvement is guaranteed.

Progress lines such as `Step 1 (max 12): read inventory/store.py` show the actual action and target alongside the model's narration. An identical repeated action is skipped and triggers one finish-only recovery call, within the action limit. If the model ignores recovery, the run stops with exit code 2. A step-limit exit also means the task is incomplete; intermediate tool narration is not a final answer. This guard catches repeated lookup requests, not every possible reasoning loop or incorrect answer.

The final call in `--max-steps` is reserved for an answer: a four-step run permits up to three tool actions and one final response. The final response must summarize available evidence and disclose gaps. With `--max-steps 1`, no tools can run. If the model ignores the finish-only schema, the run exits incomplete without executing its proposed tool. This reserves time to answer; it cannot guarantee that the model's answer is correct or complete.

Search, read, and retrieved evidence is retained with paths, line ranges, short snippets, and heuristic labels (`service`, `test`, `stub`, `reference`, `source`). The bounded list holds up to 50 records / 4,000 bytes. When space runs low, snippets go first; then each file's records are merged into continuous line ranges, which keeps every observed line covered; only then are the oldest records dropped, because an answer usually cites the newest evidence. It is supplied again on the final reserved call, so older discoveries survive conversation trimming. Classification is a hint, not a deployment guarantee.

Explicit requests to find/list/identify FastAPI entry points use a local discovery node: search broadly for the exact literal `FastAPI(`, classify matches, then request one cited summary. It scans eligible files beyond the RAG document limit, within the search tool's bounds, and avoids a model-driven read of every match. Other tasks keep the normal tool workflow. This first planner does not detect aliased constructors, application factories without this literal, or other frameworks. It never proves that every entry point has been found.

Final-answer checks require observed path:line citations for questions and change requests when evidence exists, reject citation ranges that include a line the model was never shown (a range may span two adjacent passages), and flag a singular-entry-point claim when multiple service candidates were found. Planned discovery also checks that each retained service candidate has a supported citation. Answers with detected gaps are displayed as **unverified** and exit with code 2. These are bounded syntax and coverage checks, not semantic verification of every claim; evidence can be partial. Final answers print once, without duplicating progress narration.

Discovery summaries use a short dedicated prompt and a bounded response schema. Checks also flag repeated substantial lines and test/stub paths listed under a conflicting recognized heading. If a discovery summary fails checks, it is withheld and replaced with the classified source inventory plus the specific warnings. The raw model reply remains in run state; the source inventory does not silently turn a rejected model summary into a verified answer.

After each model response, CodeHaven shows the timing fields Ollama supplies: model loading, prompt evaluation, generation and total seconds, prompt/generated token counts, and generation tokens per second. `cached_tokens` is a reported count when present, or `null` when Ollama does not report it. Missing cache metrics never imply a cache hit. Timings are per request, not an end-to-end task benchmark. See the [Ollama response fields](https://docs.ollama.com/api/chat).

## Search file contents

```sh
codehaven --workspace /absolute/path/to/project 'Search for validate_order and explain where it is used'
```

The model can call `search` with the literal query in `content` and an optional relative file or directory in `path`. An empty path searches the workspace. Search needs no approval. Matching is case-sensitive, single-line, and literal (no regex); queries must be nonblank and at most 256 characters.

Results contain relative paths, 1-based line numbers, up to 320 characters of text around the first match on each matching line, and the function or class each match is in. Search returns at most 50 matching lines and 16,000 bytes of JSON. It considers up to 5,000 eligible files per scope and skips hidden/excluded paths, symlinks, files over 1 MB, binary data, unreadable files, and invalid UTF-8. Narrow the scope when a limit is reported. `files_searched` and `files_skipped` describe attempted candidates; `limit_reached` and `candidate_limit_reached` flag potentially incomplete results. A no-match result only describes the files actually searched. Search uses the same ignore and exclusion policy as file listing and RAG. The terminal shows a short summary (counts, limits, and up to 20 `path:line` matches); the model always receives the full JSON.

Search results also report the exact `query`, `scope`, and `literal: true`. Queries are source text, not filename filters: searching for `FastAPI(` finds constructors; `FastAPI(.py` searches for those exact characters and will usually find nothing. File extensions and globs must not be appended to the query.

## Run isolated project tests

Start a local Docker Linux-container runtime and prepare the image once while online:

```sh
docker build -t offline-agent-tests:0.7.0 sandbox
```

Then request either unittest (the default) or pytest:

```sh
codehaven --workspace /path/to/project --test-runner pytest \
  'Run tests and explain failures'
```

CodeHaven asks for approval before each run. Tests receive a filtered, read-only project copy, disabled networking, and a writable temporary area. They cannot change the original project through the mounted filesystem. Host environment variables and the Docker socket are not exposed. Time/resource/output limits and forced container cleanup apply.

**No host fallback:** Docker and a prepared local image are required. CodeHaven never pulls images or installs packages during a test run. For project dependencies, prepare an image and select `--test-image my-project-tests:local`. See [isolated test setup and limits](https://github.com/Walid-Ahmed/codehaven/blob/main/docs/ISOLATED_TESTS.md).

## Current limits

CodeHaven is read-only, but its file tools are not an OS sandbox: they rely on path checks, which are not hardened against hostile filesystem races. Avoid moving files or directories around while it runs. It runs only the fixed test commands described above and cannot accept arbitrary commands or install dependencies.

Hidden files are skipped, but visible files can still contain secrets. Only point CodeHaven at projects you intend to expose to your local model. Conversation context accumulates within a task. Compaction keeps it within `--prompt-budget`, but stubbed results must be read again if the model needs them. Sessions remember up to eight recent questions, with older answers reduced to their first sentence, and the cited locations found so far. Between sessions, only long-term memory's saved answers are kept on disk, and `--no-remember` turns that off (see Long-term memory). Model prose is untrusted and may make unsupported claims, so read the cited lines.

## Development

```sh
python3 -m unittest discover -s tests -v
python3 -m compileall -q offline_agent tests
```

Tests include a simulated agent workflow, a real loopback HTTP fixture, and the browser page's server, without downloading a model. With the dev extras installed (`python -m pip install -e '.[dev]'`), `tests/test_browser.py` also drives the page in your installed Google Chrome with Playwright: it opens a repository, asks a question, follows a citation, and checks that the page shows no script errors. It downloads no browser and is skipped when Playwright or Chrome is missing.

### Evaluate the local model

To measure whether a prompt or tool change actually helps the model, run the fixed eval tasks against your local Ollama:

```sh
python3 -m offline_agent.evaluation
python3 -m offline_agent.evaluation --only low-stock-bug --only last-product
```

To check that a change is not fitted to those tasks, also run the [second set](https://github.com/Walid-Ahmed/codehaven/blob/main/evals/bookings_tasks.json) over a [different small repository](https://github.com/Walid-Ahmed/codehaven/tree/main/evals/bookings_repo). Results are recorded in [the plan](https://github.com/Walid-Ahmed/codehaven/blob/main/docs/PLAN.md):

```sh
python3 -m offline_agent.evaluation --tasks evals/bookings_tasks.json --repo evals/bookings_repo
```

[evals/tasks.json](https://github.com/Walid-Ahmed/codehaven/blob/main/evals/tasks.json) holds 12 questions over the small [sample repository](https://github.com/Walid-Ahmed/codehaven/tree/main/evals/sample_repo), including a paged read of a 600-line file, entry-point discovery, and explaining a bug and its fix. Every task is a question checked by regexes on the answer; three tasks also ask follow-up questions in the same session ("What tax rate does *that function* add?"), each checked on its own answer, to test the follow-up memory. Each task runs on a fresh temporary copy with test runs declined, and **a task fails if any file in the copy changed**, so the evals also check that CodeHaven stays read-only. The run prints a table of pass/fail, exit code, steps, tokens, and time, and writes the full report, including each task's run log, raw model replies, and changed files, to `evals/results/latest.json`, which Git ignores. The summary separately counts tasks that also passed CodeHaven's own answer checks (exit code 0), and warns if model reloads made the timings unrepresentative. Use `--model` to score another installed model. Like normal use, evaluation talks only to loopback Ollama. Compare reports before and after a change. Results vary between runs, so look at trends rather than one pass or fail.

See [the implementation plan and roadmap](https://github.com/Walid-Ahmed/codehaven/blob/main/docs/PLAN.md) for architecture, acceptance criteria, and next steps. API integration follows [Ollama chat](https://docs.ollama.com/api/chat) and [structured outputs](https://docs.ollama.com/capabilities/structured-outputs).

**Real repositories.** Six more question sets run on real open-source libraries, each pinned to one release: requests, click, and express, and a held-out group of flask, cobra, and axios whose questions were written before any change was tried on them. They are not kept in this repository, so download them once, while online:

```sh
python3 scripts/fetch_eval_repos.py
python3 -m offline_agent.evaluation --suite requests
```

The script is a developer tool and the only eval step that uses the internet; the installed package never runs it. Scores for every set, and what they do not measure, are recorded in [docs/EVALS.md](https://github.com/Walid-Ahmed/codehaven/blob/main/docs/EVALS.md).

Automated tests use fake model responses and a loopback HTTP fixture, so they do not establish answer quality. The local evals measure the real model on short questions with one right answer; they do not establish quality on whole-project explanations or on large monorepos.
