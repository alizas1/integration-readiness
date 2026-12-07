---
name: docs-reader-walkthrough
description: >-
  Walk changed docs pages like a first-time reader trying to finish a real task.
  Surface where someone would get confused or fail to finish. Works on any kind
  of docs page.
---

# Docs reader walkthrough

Built on the [api-friction-walkthrough](https://github.com/alizas1/skills/tree/main/api-friction-walkthrough) skill. That skill walks an API's docs as a whole. This one walks a change to any kind of docs page.

Read **only what a reader would see**: the changed pages and the pages they link to. No internal knowledge, source code or chat history. Find where a first-time reader would get confused, guess wrong, or fail to finish a real task, and list them.

## What you're given

- the changed pages, and what changed on each
- the pages they link to
- the request that led to the change

Don't ask questions. Nobody may be there to answer. If something you need is missing, say so in your findings.

## Steps

### 1. What the page is for

Complete in one sentence: **"This page helps a reader ___."**
Write it from the reader's side: what they can do after reading, not how the product works inside.
If you can't finish that sentence from the pages in scope alone, that gap is itself a finding.

### 2. Pick 1–2 real tasks

Write 1–2 concrete tasks a real reader would come to this page for (not "learn about X"). At least one has to go through the part that changed.
Example shape: "Set up X, then check that Y shows up."
For a small change, one task is enough.
These tasks anchor the rest of the walkthrough. When unsure whether something matters, ask: *would someone doing one of these tasks actually hit this?*

### 3. Follow the page like a first-time reader

Using only the pages in scope, follow the path for those tasks. Prefer noticing what doesn't fit.
Use these prompts (skip any that don't apply):
- Do headings and names match what each section actually covers?
- If I follow the steps, where do I have to guess?
- Are examples copy-pasteable, and do they match what the page says?
- When something goes wrong, does the page tell me what to do next?
- On API or SDK pages: if an agent only has the reference and examples, is the important shape still there?

Stay with contradictions. If the changed page and a page it links to disagree, say so. If you need an answer that only exists outside the pages in scope, that is a finding. Don't fill it from what you know.

### 4. Write findings

For each real issue, write:
- **What broke**: the concrete confusion or failure
- **Where**: the page and section
- **Why it matters**: which task from step 2 it blocks or slows
- **New or already there**: whether the change caused it, or it was there before

Drop nitpicks that would not affect those tasks.
End with the purpose sentence (or the gap if missing), the tasks, and the findings.
