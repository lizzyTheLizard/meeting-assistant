---
name: implement-issue
description: Use this skill when the user wants to implement a GitHub issue. Guides the full flow from selecting an issue, gathering information, creating an implementation plan, branching, working, and finally committing/pushing and opening a PR.
version: 0.1.0
---

# Implement GitHub Issue

Guide the user from selecting a GitHub issue through implementation, commit, and PR — in a structured, checklist-driven flow.

## Workflow

### Step 0: Check if this is an ongoing implementation

If the current branch is already in the form `issue-#NUMBER-short-title-with-dashes`, ask if you should continue with the implementation of this issue. If so, go directly to step 5.

### Step 1: Select the issue

If the user has not already specified an issue number, list open issues so they can pick one:

```bash
gh issue list --state open
```

Ask the user which issue they want to work on if it is not already clear.

Once an issue is identified, fetch its full details:

```bash
gh issue view <NUMBER> --json number,title,body,labels,comments
```

Read and summarise the issue for the user: title, user story, acceptance criteria, and any technical notes.

### Step 2: Gather all information and ask clarifying questions

Before writing the plan, make sure every question is answered. Cover only what is not already clear from the issue:

- Which component(s) are affected — `cli/`, `backend/`, and/or `testdatagenerator/`?
- Are there related issues, dependencies, or blocked work?
- Are there open questions in the issue comments that are not yet resolved?
- Are there edge cases or error states not covered by the acceptance criteria?
- Are there any known constraints (performance, security, backwards compatibility, privacy)?

Stop asking once all acceptance criteria can be met without ambiguity.

### Step 3: Create an implementation plan

Call `EnterPlanMode` now. Write the implementation plan to the plan file. The plan must include:

1. **Branch name** — format: `issue-#NUMBER-short-title-with-dashes` (lowercase, no special characters)
2. **Affected components** — list which of `cli/`, `backend/`, `testdatagenerator/` are touched
3. **Files to create or modify** — list each file and what changes are needed
4. **Tests** — list new or updated test files under each component's `tests/` directory
5. **Order of implementation** — a step-by-step sequence that avoids breaking intermediate states

When the plan file is complete, call `ExitPlanMode` — this presents the plan to the user and requests approval. Step 4 begins only after the user approves.

### Step 4: Create the branch and start implementing

Once the user approves the plan, ensure the working tree starts from a clean, up-to-date main:

```bash
git checkout main
git pull
```

If there are uncommitted changes on the current branch, stop and ask the user how to handle them before switching.

Then create and switch to the feature branch:

```bash
git checkout -b issue-#NUMBER-short-title-with-dashes
```

Implement the plan step by step in the agreed order. After each logical chunk, briefly report what was done and what comes next.

### Step 5: Pre-commit checks

When finished with the implementation, ask the user to review it and confirm whether you can commit. Do NOT commit without explicit agreement.

Run the following checks inside **each affected component directory** (`cli/`, `backend/`, `testdatagenerator/`):

1. **Lint and format:**
   ```bash
   uv run ruff check . && uv run ruff format .
   ```
   Fix any lint or formatting errors before proceeding.

2. **Type checking:**
   ```bash
   uv run pyright
   ```
   Resolve all type errors before proceeding.

3. **Tests:**
   ```bash
   uv run pytest
   ```
   All tests must pass. Fix any failures before proceeding.

Report the outcome of each check to the user. Only proceed to commit once all checks pass in all affected components.

### Step 6: Commit and push

Follow the template in [`commit-template.md`](commit-template.md) to stage relevant files, write the commit message, and push the branch.

### Step 7: Open a Pull Request

Follow the template in [`pr-template.md`](pr-template.md) to create the PR.

Return the PR URL to the user when done.

## Guidelines

- Plan mode (Steps 3–4) enforces that no code is written before the user approves the plan.
- Never commit without running lint, type checks, and tests first.
- Always run checks inside the affected component directory, not from the repository root.
- Always use `Closes #NUMBER` in the PR body.
- One clarifying question at a time — never ask multiple questions in a single message.
- If the issue changes significantly during implementation (scope creep, new information), flag it to the user and revise the plan before continuing.
