# AI Security Lab

OWASP LLM Top 10 hands-on labs, backed by Groq. This package contains:

- **`lab_core/`** — the original CLI tool, with bugs fixed (see below)
- **`backend/`** — a FastAPI wrapper that reuses `lab_core`'s lab classes
- **`frontend/`** — a browser UI served by the backend

Both interfaces hit the same Groq-backed lab logic and share the same
`lab_core/.env` configuration, so anything you'd type as `attack <payload>`
in the terminal is the same request the browser sends.

---

## Bugs fixed in `lab_core`

1. **Crash on `--list` / `--info` / `defense <n>` with no API key set.**
   `SecurityLab.__init__` used to construct a live `GroqLabClient` (which
   validates the Groq API key) the moment *any* lab object was created —
   including just to read its name off the menu. `--list`, `--info`, and
   the interactive `defense <n>` command all crashed with an unhandled
   `ValueError` if `.env` wasn't configured yet, even though none of them
   need to talk to Groq. The client is now created lazily, on first actual
   use (`self.client` is a property), so metadata-only commands work with
   no key present, and the "GROQ_API_KEY not found" error only surfaces
   when you actually run an attack.

2. **Unhandled `EOFError` crash on piped/closed input.** Every lab's
   `input()` loop, and the interactive menu's, would raise an unhandled
   `EOFError` if stdin closed (Ctrl-D, piped input running out, running
   under some automation/CI wrapper). The main menu crashed outright;
   inside a lab it printed an ugly `Lab error: EOF when reading a line`.
   Both now catch `EOFError`/`KeyboardInterrupt` and exit the loop the
   same way `quit` does.

Nothing about the actual lab content, scoring logic, or CLI commands
changed — `python main.py` behaves exactly as documented, just without
the crashes.

---

## Running the CLI

```bash
cd lab_core
pip install -r requirements.txt
cp .env.example .env   # then add your GROQ_API_KEY
python main.py
```

## Running the web UI

```bash
./run_web.sh
```

This installs dependencies, creates `lab_core/.env` from the template if
missing, and starts the server at **http://localhost:8000**. Add your
`GROQ_API_KEY` to `lab_core/.env` before trying an attack — the app loads
fine without it (you can browse labs, objectives, and defense strategies),
it just can't reach Groq until the key is set.

The web UI has one page per lab: an objectives checklist that lights up
as you complete goals, a live console for sending payloads, hints (same
3-hint cap as the CLI), and a defense-strategies panel — all sourced from
the same `lab_core/labs/*.py` classes the terminal version uses.

### Notes on the web backend

- `backend/lab_registry.py` maps each lab number to its CLI class plus a
  scoring function that mirrors that lab's `_execute_*`/`check_success`
  logic (same regexes, same keyword checks) but returns structured JSON
  instead of printing Rich panels — this is what lets the same objective
  logic drive a browser checklist instead of a terminal message.
- Progress is stored in memory per session (a UUID handed to the browser
  on lab start), not persisted to disk. Restarting the server clears it.
