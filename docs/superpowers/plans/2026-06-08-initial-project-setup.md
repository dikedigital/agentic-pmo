# Agentic PMO Initial Project Setup

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Initialize the git repo, scaffold the folder structure per the README, move skill files into the canonical location, and install the three PMO skills to `~/.claude/skills/`.

**Architecture:** The repo separates method (schema, prompts, governance) from adapters and client configs. Skills live in `skills/` in the repo and are installed as folders under `~/.claude/skills/` for personal use. No client data ever enters the repo.

**Tech Stack:** Shell (bash), git, Claude Code skills system

---

### Task 1: git init and .gitignore

**Files:**
- Create: `.gitignore`

- [ ] **Step 1: Run git init**

```bash
cd /Users/eamonsousa/Documents/DIKE/Agentic-PMO
git init
```

Expected: `Initialized empty Git repository in .../Agentic-PMO/.git/`

- [ ] **Step 2: Create .gitignore**

```
# Client data — never commit
clients/*/records/
clients/*/transcripts/
clients/*/outputs/
*.transcript
*.json.client

# Credentials and secrets
.env
*.token
*.key

# OS
.DS_Store

# Private sections (analytics, extensions) committed only in full private repo
analytics/
extensions/
```

- [ ] **Step 3: Verify**

```bash
cat .gitignore
```

---

### Task 2: Scaffold repo folder structure

**Files:**
- Create: `skills/` (directory)
- Create: `adapters/README.md`
- Create: `examples/synthetic/README.md`
- Create: `clients/_TEMPLATE/config.yaml`
- Create: `clients/_TEMPLATE/CHANGELOG.md`

- [ ] **Step 1: Create directories**

```bash
mkdir -p skills adapters examples/synthetic clients/_TEMPLATE
```

- [ ] **Step 2: Create adapters/README.md**

```markdown
# Adapters

Swappable integrations per source and output surface. One adapter per integration.

Current adapters:
- `granola/` — transcript source
- `google-drive/` — client record and output storage
- `asana/` — task surface

Swap adapters per client without touching the core schema, prompts or governance rules.
```

- [ ] **Step 3: Create examples/synthetic/README.md**

```markdown
# Synthetic Examples

Safe-to-publish synthetic transcripts and expected extraction outputs.
No real client data. No real names. No real commitments.

Use these to:
- Test prompt changes against the anti-fabrication probes.
- Onboard new operators.
- Validate schema changes before shipping.
```

- [ ] **Step 4: Create clients/_TEMPLATE/config.yaml**

Copy the content of the root `config.yaml` template verbatim — it is already the canonical template.

- [ ] **Step 5: Create clients/_TEMPLATE/CHANGELOG.md**

```markdown
# Client Changelog

| Date | Skill version | Notes |
|------|--------------|-------|
| YYYY-MM-DD | v0.0.0 | Initial deploy |
```

---

### Task 3: Move skill files into skills/

**Files:**
- Create: `skills/pmo-workflow.md` (from `Agentic_PMO_SKILL.md`)
- Create: `skills/pmo-extract.md` (from `Extract_SKILL.md`)
- Create: `skills/pmo-status.md` (from `Status_SKILL.md`)
- Delete: `Agentic_PMO_SKILL.md`, `Extract_SKILL.md`, `Status_SKILL.md`

- [ ] **Step 1: Move files**

```bash
mv Agentic_PMO_SKILL.md skills/pmo-workflow.md
mv Extract_SKILL.md skills/pmo-extract.md
mv Status_SKILL.md skills/pmo-status.md
```

- [ ] **Step 2: Verify**

```bash
ls skills/
```

Expected: `pmo-extract.md  pmo-status.md  pmo-workflow.md`

---

### Task 4: Install skills to ~/.claude/skills/

Each skill installs as a folder `~/.claude/skills/<name>/SKILL.md`.

**Files:**
- Create: `~/.claude/skills/pmo-workflow/SKILL.md`
- Create: `~/.claude/skills/pmo-extract/SKILL.md`
- Create: `~/.claude/skills/pmo-status/SKILL.md`

- [ ] **Step 1: Create skill directories**

```bash
mkdir -p ~/.claude/skills/pmo-workflow ~/.claude/skills/pmo-extract ~/.claude/skills/pmo-status
```

- [ ] **Step 2: Copy each skill**

```bash
cp skills/pmo-workflow.md ~/.claude/skills/pmo-workflow/SKILL.md
cp skills/pmo-extract.md ~/.claude/skills/pmo-extract/SKILL.md
cp skills/pmo-status.md ~/.claude/skills/pmo-status/SKILL.md
```

- [ ] **Step 3: Install references alongside skills**

```bash
mkdir -p ~/.claude/skills/pmo-workflow/references
cp references/canonical-schema.md ~/.claude/skills/pmo-workflow/references/
cp references/governance-and-sop.md ~/.claude/skills/pmo-workflow/references/
cp references/reasoning-prompt-pack.md ~/.claude/skills/pmo-workflow/references/
```

- [ ] **Step 4: Verify installation**

```bash
ls ~/.claude/skills/ | grep pmo
ls ~/.claude/skills/pmo-workflow/
```

Expected:
```
pmo-extract
pmo-status
pmo-workflow

SKILL.md
references/
```

---

### Task 5: Initial commit

- [ ] **Step 1: Stage all files**

```bash
git add .gitignore skills/ references/ adapters/ examples/ clients/ config.yaml README.md README_Clients.md docs/
```

- [ ] **Step 2: Commit**

```bash
git commit -m "chore: initial project scaffold — skills, references, folder structure"
```

- [ ] **Step 3: Verify**

```bash
git log --oneline
git status
```

Expected: one commit, clean working tree.

---

### Task 6: Tag v0.1.0

Per README: "Tag every release with semantic versioning, starting v0.1.0."

- [ ] **Step 1: Create tag**

```bash
git tag v0.1.0 -m "v0.1.0 — initial release: three base skills, canonical schema, governance"
```

- [ ] **Step 2: Update config.yaml to pin the version**

In `config.yaml`, change `skill_version: v0.0.0` to `skill_version: v0.1.0`.

- [ ] **Step 3: Commit the version pin**

```bash
git add config.yaml
git commit -m "chore: pin skill_version to v0.1.0 in template config"
git tag -f v0.1.0
```

- [ ] **Step 4: Verify**

```bash
git tag
git log --oneline
```
