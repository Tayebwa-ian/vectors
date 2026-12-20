# MCP Server Proposals (for user approval)

Policy: `.kilo/skill/mcp-tooling/SKILL.md`. Local servers are approved by
default (they run in-process, no network, no credentials). **Every remote
server below is disabled in `.kilo/kilo.jsonc` until you explicitly approve
it.** Remote MCP servers are a real attack surface — they can exfiltrate
context, prompt-inject via tool results, or act on your accounts — so each
entry states what data flows and what the server can do.

## Current status

| Server | Type | Status | Config |
|---|---|---|---|
| `project` | local stdio | **ENABLED** | `src/mcp/project_server.py` |
| `arxiv` | local (public API) | disabled — proposed | `.kilo/kilo.jsonc` |
| `huggingface` | remote | disabled — proposed | `.kilo/kilo.jsonc` |
| `github` | remote | disabled — proposed | `.kilo/kilo.jsonc` |
| `context7` | remote | disabled — proposed | `.kilo/kilo.jsonc` |

---

## Proposal 1 — arXiv MCP (`arxiv-mcp-server`)

- **What**: local Python package (run via `uvx`) exposing tools to search and
  download arXiv metadata/abstracts (search by keyword/author, fetch paper
  details, list categories).
- **Who operates it**: open-source package; no central service.
- **Data flow**: outbound queries to `export.arxiv.org` (public, no auth);
  inbound paper metadata (title, abstract, authors, id, date). Your repo
  context is not sent anywhere — the server runs locally.
- **Capabilities**: read-only against arXiv; can write files locally if a
  download tool is used (we will restrict tool permissions to search/fetch).
- **Why for this project**: the researcher's source policy requires
  arXiv-ID-verifiable papers; this makes that a one-tool-call instead of
  web-search guesswork. Directly serves the proactive research loop.
- **Auth**: none (public API).
- **Risk**: low. Main risk is a malicious package version — pin the version
  on first approval and review the package source once.
- **Recommendation**: **approve** (lowest-risk, highest-value item).

## Proposal 2 — Hugging Face MCP (official, `https://mcp.hf.co`)

- **What**: official HF server for searching datasets/models, reading
  dataset cards, and (with auth) metadata operations.
- **Who operates it**: Hugging Face (official product).
- **Data flow**: outbound: your queries + OAuth token; inbound: dataset/model
  metadata (sizes, **license fields**, configs). Repo context is not sent.
- **Capabilities**: with a read-scoped token: search + metadata reads. We
  would NOT grant write/token-scope for pushing.
- **Why for this project**: the data-engineer's provenance gate needs license
  and consent metadata for candidate corpora; this is the authoritative
  source for dataset cards (e.g. AfriNLP/Masakhane datasets on HF).
- **Auth**: OAuth or fine-grained read-only access token from `.env`
  (never committed).
- **Risk**: medium. A remote server sees your queries; token must be
  read-only. Prompt-injection is possible via dataset-card text — treat
  tool results as untrusted data (the board protocol already does this for
  all inputs).
- **Recommendation**: approve with a **read-only** token.

## Proposal 3 — GitHub MCP (official, `https://mcp.github.com`)

- **What**: official GitHub server: PRs, issues, checks/CI status, file
  contents, code search.
- **Who operates it**: GitHub (official product).
- **Data flow**: outbound: queries + OAuth; inbound: PR/CI/issue data for
  this repo.
- **Capabilities**: with a least-privilege token: read PR/CI status, create
  PRs. We would NOT grant admin/repo-destructive scopes.
- **Why for this project**: git-manager + orchestrator currently read CI by
  fetching the web; a PR-status tool makes the green-PR gate a tool call.
- **Auth**: OAuth or PAT from `.env`, repo-scoped, no admin.
- **Risk**: medium. Same remote-server caveats; token scope is the main
  control.
- **Recommendation**: approve after the first real PR exists (needs nothing
  before then), with a least-privilege token.

## Proposal 4 — Context7 (remote, `https://mcp.context7.com/mcp`)

- **What**: up-to-date library documentation retrieval (fetches current API
  docs for a library instead of relying on training data).
- **Who operates it**: Context7 (third-party commercial service).
- **Data flow**: outbound: library-name queries + your repo context may be
  included in requests (their model summarizes docs in context); inbound:
  doc snippets.
- **Capabilities**: read-only doc retrieval.
- **Why for this project**: ml-engineer/coder working with fast-moving ML
  stacks (torch, transformers, mcp SDK) get current APIs instead of stale
  ones.
- **Auth**: API key from `.env`.
- **Risk**: **highest of the four** — a third party (not the vendor of the
  library) sees query context. Approve only if you are comfortable with a
  third party receiving (anonymized) query context; otherwise prefer reading
  official docs via `webfetch` instead.
- **Recommendation**: optional; default to `webfetch` on official docs until
  you decide.

## Approval checklist (per server)

- [ ] Reviewed the data-flow and capability sections.
- [ ] Auth model agreed (read-only / least privilege / no auth).
- [ ] Version pinned (local packages) or official endpoint confirmed.
- [ ] Permission map set in `.kilo/kilo.jsonc` (tools `ask` → specific
      `allow` only after observed use).

Tell me which to enable and I will flip `enabled: true`, set the
permissions, and smoke-test each.
