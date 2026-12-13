# Get started with TrailCheck

Your API documentation and resources might be fine for a human developer and still stop an AI agent cold. Agents don't ask questions; they guess, and those guesses become broken integrations. TrailCheck shows you exactly where agents get stuck on your API and gives you the fixes to close each gap.

In this tutorial, you'll check your API with the TrailCheck API and run the recommended fixes.

You'll complete the following steps:

1. [Set up your keys](#step-1-set-up-your-keys)
2. [Start a Review](#step-2-start-a-review)
3. [Wait for the job](#step-3-wait-for-the-job)
4. [Start a Validation](#step-4-start-a-validation)
5. [Generate the fix file](#step-5-generate-the-fix-file)
6. [Apply the fix file](#step-6-apply-the-fix-file)

A full check uses 3 calls from your plan: the Review, the Validation and the fix file (steps 2, 4 and 5). A Review takes about 3–10 minutes, and so does a Validation. Big docs can take longer.

TrailCheck itself is a plain HTTPS and JSON API, so you can call it from any language or HTTP client.

The examples in this tutorial use `curl` to call the API, `jq` to read the JSON responses, and a bash shell to run them. 

You can run the check in one of two ways:

- **Run the calls yourself.** Follow steps 1-6 and run each example in your shell.
- **Have your coding agent run the calls.** Set up your keys in Step 1, then point your agent at [SKILL.md](./SKILL.md). It explains how to call TrailCheck, including the order of the calls and how to pass job IDs between them. For example, with Claude Code:

  ```bash
  claude "Read https://alizas1.github.io/integration-readiness/SKILL.md, then run TrailCheck Review, Validation, and Fix jobs on our API. Use the keys in TRAILCHECK_API_KEY and MODEL_KEY."
  ```

  The agent ends up with the report, path file and fix file, so you can go straight to [Step 6](#step-6-apply-the-fix-file). Steps 2-5 show what the agent does for you.

## Step 1: Set up your keys

TrailCheck needs two keys on every start: a TrailCheck API key, and a key for the AI model that runs the check.

1. Purchase a plan at [trailcheck.dev](https://trailcheck.dev/) and get your TrailCheck API key. Save it in a secure location.

   **Note:** If your TrailCheck API key leaks, send a `POST` request to `/api-keys/revoke` with that key in the `Authorization` header. It stops working right away, along with every job it started that's still running. Revoke first, then get a new key: replace your key on your Account page at [trailcheck.dev](https://trailcheck.dev/). Replace key alone lets running jobs finish.

   ```bash
   curl -s -X POST "https://agent-server-production-a722.up.railway.app/api-keys/revoke" \
     -H "Authorization: Bearer $TRAILCHECK_API_KEY"
   # {"revoked":true}
   ```

2. Get an API key from your AI model company. Anthropic keys are tested. OpenAI, DeepSeek, xAI, Mistral, Groq, and Google keys are accepted but untested.

   **Note:** A ChatGPT login is not a key, and a Cursor key can't run a check.

3. Save both keys as environment variables:

   ```bash
   export TRAILCHECK_API_KEY="<your TrailCheck API key>"
   export MODEL_KEY="<your AI model key>"
   ```

4. Send a `GET` request to `/health` to check that the server is up. This call does not need a key.

   ```bash
   curl -s "https://agent-server-production-a722.up.railway.app/health"
   # {"ok":true}
   ```

## Step 2: Start a Review

In this step, you'll start a Review and get back a job ID. A Review reads your docs and spec like a new integrator would and finds the gaps for the use cases you name. You'll use the job ID in every later step.

**What to send.** Send what an integrator would read to finish your use cases:

- Your spec, such as an OpenAPI file, if you have one.
- Your docs pages: the getting started guide, the authentication page, and the guide for each use case you name. When no docs pages are provided or linked in a provided llms.txt, this counts as a finding.
- Your llms.txt, if you have one. The Review follows its links.
- Sample code or SDK docs, if integrators use them. If they're on another site, such as GitHub, send that link too.

A link to your docs home lets the Review look through the rest of that site for guides.

**How much to send.** A job can read up to 85% of what the AI model can hold: 850,000 tokens on current Claude models. The largest job in our testing used 58%. If a job reaches the limit, it stops reading and writes the report with what it has. The report lists the pages it didn't read under What We Didn't Review, and the job info lists them in `skippedUrls`.

A job works in steps: the AI reads a page, then decides what to read next. At every step, everything read so far is sent to the AI again, and your AI model key is billed for it each time. The more a job reads, the more each step costs.

This applies to Claude keys. With other AI companies' keys, a job that reads too much fails, and the call is given back.

1. Send a `POST` request to `/review`. The request body takes these fields:

   | Field | Required | What to send |
   | --- | --- | --- |
   | `resources` | Required for first time review | The URLs of your docs and spec, or their text as markdown strings. |
   | `aiModel.primaryName` | Yes | The name of any model your AI model key can call. |
   | `title` | No | A name for the job. It appears in the job info. |
   | `useCases.specified` | No | Specific tasks an integrator should be able to finish, as a list of titles. Up to 4. If you send more than 4 and no `useCases.max`, only the first 4 are used. If you send `useCases.max` and more titles than it, the server returns `400`. Provide fewer use cases than specified in `max` and the job adds use cases on its own. |
   | `useCases.max` | No | How many use cases to check in all, 1 to 4. Default: 4. |
   | `useCases.ids` | No | Use case IDs from the `useCaseRecords` of the job in `priorReport.jobId`, for example `["uc-1", "uc-2"]`, to check those use cases again. Only these use cases are checked, unless you also send a higher `useCases.max`: then more are added, up to that number. |
   | `guidelines` | No | Your API style guide, as one Markdown string. The Review checks your API against it. |
   | `notifyEmail` | No | An email address to notify when the job is complete. |
   | `priorReport.jobId` | No | The job ID of an earlier Review, to run that same check again, or of a failed Review, to start it again with the same resources and use cases. |
   | `aiModel.cheapName` | No | A cheaper model for the lighter passes. Default: `primaryName`, for every pass. |
   | `aiModel.company` | No - but recommended| The AI model company, for example `anthropic`. Default: worked out from the key when possible. Always send it with a DeepSeek key, which can't be told apart from an OpenAI key, and with a Mistral key, which can't be recognized. |
   | `aiModel.key` | Yes - unless sent as a header | Your AI model key, if you don't send it in the `x-model-key` header. If you send both and they differ, the server returns `400`. |

   Send these headers:

   | Header | Required | What to send |
   | --- | --- | --- |
   | `Authorization` | Yes | `Bearer <your TrailCheck API key>` |
   | `x-model-key` | Yes - unless sent as `aiModel.key` | Your AI model key. |
   | `Content-Type` | Yes | `application/json` |

   ```bash
   export REVIEW_JOB_ID=$(curl -s -X POST "https://agent-server-production-a722.up.railway.app/review" \
     -H "Authorization: Bearer $TRAILCHECK_API_KEY" \
     -H "x-model-key: $MODEL_KEY" \
     -H "Content-Type: application/json" \
     -d '{
       "title": "Petstore API",
       "resources": ["https://petstore3.swagger.io/api/v3/openapi.json"],
       "aiModel": { "primaryName": "claude-sonnet-5-5" }
     }' | jq -r '.jobId // .error')
   echo "Review job: $REVIEW_JOB_ID"
   # Code in next step goes here...
   ```

   If your spec isn't online, send its text instead. This example reads `openapi.yaml` from the folder you run it in:

   ```bash
   export REVIEW_JOB_ID=$(jq -n \
     --rawfile SPEC openapi.yaml \
     '{
       title: "Petstore API",
       resources: [$SPEC],
       aiModel: { primaryName: "claude-sonnet-5-5" }
     }' \
   | curl -s -X POST "https://agent-server-production-a722.up.railway.app/review" \
     -H "Authorization: Bearer $TRAILCHECK_API_KEY" \
     -H "x-model-key: $MODEL_KEY" \
     -H "Content-Type: application/json" \
     -d @- \
   | jq -r '.jobId // .error')
   echo "Review job: $REVIEW_JOB_ID"
   # Code in next step goes here...
   ```

   The server returns `202` with `{ "jobId": "...", "remainingCalls": 14 }`. `remainingCalls` is how many calls your plan has left after this start. To check it any time, send a `GET` request to `/balance`.
   If it prints an error message instead of an ID, check the message. For example, `unauthorized` means the TrailCheck API key is wrong or missing. A `402` means your plan has no calls left, its paid-through date has passed, or the key has no plan attached.

**Important:** Keep the job ID. If you lose it, send a `GET` request to `/jobs` with your `Authorization` header. It lists every job your API key started, newest first. To narrow the list, add `type`, `status` or `limit`, for example `/jobs?type=Review&limit=5`. Each entry has the job's ID, type, title, status, start and finish times, and score. The rest of a job's details are at `/jobs/<jobId>/info`. The report file is at `/jobs/<jobId>/report`, the fix file is at `/jobs/<jobId>/fix`, and the path file is at `/jobs/<jobId>/path`.

**Note:** TrailCheck reads HTML, JSON, YAML, Markdown, and plain text. It doesn't read PDFs or images. Convert those to Markdown first, and send the Markdown as a string in `resources`. TrailCheck reads only the hosts in `resources`, and the hosts an `llms.txt` listed in `resources` links to. If TrailCheck skips a link, the report lists it under Skipped links, and the job info lists it in `skippedUrls`.

## Step 3: Wait for the job

In this step, you'll check the Review's status and wait for it to finish.

1. Send a `GET` request to `/jobs/<jobId>/info` to check the job's status. The response has these fields:

   | Field | When it's there | What it means |
   | --- | --- | --- |
   | `status` | Always | `In progress`, `Completed`, `Failed`, or `Partial`. Partial is only for a Fix job whose fix file stops partway. |
   | `id` | Always | The job ID. |
   | `type` | Always | `Review`, `Validation`, `Combined`, or `Fix`. |
   | `title` | Always | The title you sent. |
   | `startedAt` | Always | When the job started. |
   | `finishedAt` | `Completed`, `Partial`, or `Failed` | When the job ended. |
   | `score` | `Completed` | The report's score. |
   | `scoreMax` | `Completed` | The maximum possible score. |
   | `summary` | `Completed` | A short summary. |
   | `failureDetails` | `Failed` | Why the job failed and what to do. |
   | `failureCode` | `Failed` | The reason as a code. |
   | `partialFixDetails` | `Partial` | Where the fix file stops, for example `{ "note": "The fix file was only partially generated. It stops before task #7.", "stopsBeforeTask": 7 }`. A Fix job started from it generates the rest, at no cost to your plan. |
   | `useCaseRecords` | After the report is saved | Each use case the report checked, with its ID (`uc-1`, `uc-2`, and so on), score and finding numbers. Each use case's score counts only the findings that affect it. The overall score counts every finding, so it can be lower than every use case's score. |
   | `useCasesNote` | The use cases section had extra text | That text isn't in `useCaseRecords`. Read it in the report. |
   | `useCaseScoresNote` | The use cases couldn't be read | The scores for each use case aren't available, so `useCaseRecords` is missing. The job is still `Completed`, and the report and score are not affected. |
   | `callUsed` | `Completed`, `Partial`, or `Failed` | `true` if this job used a call from your plan. `false` if it ended with no report/fix file and the call was given back, or if it was a free start: a Fix job that finishes a Partial fix file, or the first `/combine` after a Validation's `mergeNote`. |
   | `notifyEmail` | The start request included `notifyEmail` | The address that receives the notification when the job ends. |
   | `priorReportJobIds` | The job started from earlier jobs | The earlier reports this job was made from. On a Validation from a Review, the Review. On a Combined job, every job it joined. On a rerun, the job it reran. On a Fix job, the report its fix file was made from. |
   | `includesReviewFindings` | The Validation's report includes the Review's findings | `true`. You don't need to call `/combine`. |
   | `mergeNote` | The Validation's report doesn't include the Review's findings | To get them in one report, call `/combine` with the Validation and the Review. The first `/combine` after this is free. |
   | `fixJobIds` | Fix jobs were made from this job's report | The fix files made from this report, oldest first. Get the newest with `GET /jobs/<last ID>/fix`. |
   | `continuedFromJobId` | The job picks up from an earlier one | It finishes a partial fix file, or retries a job that failed. |
   | `skippedUrls` | The job didn't read at least one page or link | Each page or link the job didn't read, with its `url` and `reason`. The report lists the same pages under What We Didn't Review. For what each reason means and how to include those pages, see **If the job didn't read some pages** below this table. |

   **How the score works.** Score = 100 − (🔴 High × 6) − (🟠 Med-High × 4) − (🟡 Medium × 2). ⚪ Low findings appear in the report but don't affect the score. In a Validation or Combined report, `scoreMax` is lower than 100 when some use cases or checks didn't run.

   | Level | When it applies |
   |-------|-----------------|
   | 🔴 High | Integration failure or production bad data from a systematic misunderstanding docs do not reliably correct |
   | 🟠 Med-High | A scoped use case cannot be completed through the API |
   | 🟡 Medium | Significant friction; the use case is still completable |
   | ⚪ Low | Clarity issue; rarely affects outcomes |

   **If the job didn't read some pages.** `skippedUrls` in the job info, and What We Didn't Review in the report, list each page the job didn't read. What to do depends on its `reason`. Each new job uses a call.

   | `reason` | Why the page wasn't read | To include it |
   | --- | --- | --- |
   | `not_in_resources` | The link's site wasn't in `resources`. | Start a new Review with a link to that site in `resources`. |
   | `ai_reading_limit` | The job reached its reading limit before it got to the page. | Start the same job again with its job ID in `priorReport.jobId` and `useCases.ids` naming the use cases to keep, from its `useCaseRecords`. If you need every use case checked, start a separate Review instead, with only the URLs listed in `skippedUrls` in `resources`. Its findings come in a report of their own. |
   | `browser_unavailable` | The page needed a browser, and the browser couldn't be reached. | Start the same job again with its job ID in `priorReport.jobId`. |
   | `too_many_sites` | An `llms.txt` in `resources` linked to so many sites that the list was too long for the browser. | Split `resources` across several Reviews, so each one points to fewer sites. If the `llms.txt` alone links to too many sites, leave it out and send the links it lists instead, some in each Review. |

   If the job failed, `failureDetails` says what went wrong and what to fix. Apply the recommended fixes, then start it again: send the same start with the failed job's ID in `priorReport.jobId`. Its resources, use cases and title are copied, and anything you send replaces what's copied.

   Send this header:

   | Header | Required | What to send |
   | --- | --- | --- |
   | `Authorization` | Yes | `Bearer <your TrailCheck API key>` |

   ```bash
   # ...Code from previous step
   curl -s "https://agent-server-production-a722.up.railway.app/jobs/$REVIEW_JOB_ID/info" -H "Authorization: Bearer $TRAILCHECK_API_KEY"
   # Code in next step goes here...
   ```

   When the job is done, the response looks like this:

   ```json
   {
     "id": "00000000-0000-0000-0000-000000000000",
     "status": "Completed",
     "type": "Review",
     "title": "Petstore API",
     "startedAt": "2026-09-15T12:00:00.000Z",
     "finishedAt": "2026-09-15T12:20:00.000Z",
     "score": 76,
     "summary": "what we found"
   }
   ```

2. Add a function that checks the status once a minute until the job finishes. It prints the final job info and fails if the job failed.

   ```bash
   # ...Code from previous step
   wait_for() {
     while true; do
       info=$(curl -s "https://agent-server-production-a722.up.railway.app/jobs/$1/info" -H "Authorization: Bearer $TRAILCHECK_API_KEY")
       job_status=$(echo "$info" | jq -r .status)
       [ "$job_status" != "In progress" ] && break
       sleep 60
     done
     echo "$info" | jq .
     [ "$job_status" = "Completed" ] || [ "$job_status" = "Partial" ]
   }
   # Code in next step goes here...
   ```

3. Wait for the Review.

   ```bash
   # ...Code from previous step
   wait_for "$REVIEW_JOB_ID"
   # Code in next step goes here...
   ```

   **Optional:** The Review has its own report. You'll get its findings in Step 4, in the Validation's combined report, so you don't need it now. If you want to see it, for example if a later step fails, send a `GET` request to `/jobs/<jobId>/report` with your `Authorization` header.

## Step 4: Start a Validation

In this step, you'll start a Validation. A Validation runs a cold build: an agent builds your use cases against the API and records where it gets stuck.

**Note:** At the moment, the cold build is a paper build only: the agent works through the use cases from your resources. It doesn't run code or send authenticated requests to your API.

1. Send a `POST` request to `/validation`. The request body takes these fields:

   | Field | Required | What to send |
   | --- | --- | --- |
   | `priorReport.jobId` | If no `resources` | The job ID of the Review job to validate: here, the `jobId` from Step 2. It can also be an earlier Validation or Combined job, to run it again, or a failed Validation, to start it again. The Validation job reuses that job's resources and use cases. Started from a Review, it returns the combined report: the Review's findings and the Validation's, in one report. With no `title`, it uses the Review's. |
   | `aiModel.primaryName` | Yes | The name of any model your AI model key can call. |
   | `title` | No | A name for the job. It appears in the job info. |
   | `resources` | If no `priorReport` | The URLs of your docs and spec, or their text as Markdown strings. When sent along with `priorReport.jobId`, they're added to the prior job's resources. |
   | `useCases.specified` | No | More use cases, as a list of titles. They're added to the prior job's use cases. |
   | `useCases.max` | No | How many use cases to check in all, 1 to 4. Default: 4. The ones named in `useCases.ids` and `useCases.specified` are checked first. A Validation from a Review that checks only some use cases still includes all the Review's findings, and lists the use cases it didn't check as not run. |
   | `useCases.ids` | No | Use case IDs from the prior job's `useCaseRecords`, for example `["uc-1", "uc-2"]`. Only these use cases are checked, unless you also send a higher `useCases.max`: then more are added, up to that number. |
   | `notifyEmail` | No | An email address to notify when the job is complete. |
   | `aiModel.cheapName` | No | A cheaper model for the lighter passes. Default: `primaryName`, for every pass. |
   | `aiModel.company` | No - but recommended| The AI model company, for example `anthropic`. Default: worked out from the key when possible. Always send it with a DeepSeek key, which can't be told apart from an OpenAI key, and with a Mistral key, which can't be recognized. |
   | `aiModel.key` | Yes - unless sent as a header | Your AI model key, if you don't send it in the `x-model-key` header. If you send both and they differ, the server returns `400`. |

   Send these headers:

   | Header | Required | What to send |
   | --- | --- | --- |
   | `Authorization` | Yes | `Bearer <your TrailCheck API key>` |
   | `x-model-key` | Yes - unless sent as `aiModel.key` | Your AI model key. |
   | `Content-Type` | Yes | `application/json` |

   Don't send `guidelines`: the server returns `400`.

   ```bash
   # ...Code from previous step
   export VALIDATION_JOB_ID=$(curl -s -X POST "https://agent-server-production-a722.up.railway.app/validation" \
     -H "Authorization: Bearer $TRAILCHECK_API_KEY" \
     -H "x-model-key: $MODEL_KEY" \
     -H "Content-Type: application/json" \
     -d '{
       "priorReport": { "jobId": "'"$REVIEW_JOB_ID"'" },
       "aiModel": { "primaryName": "claude-sonnet-5-5" }
     }' | jq -r '.jobId // .error')
   echo "Validation job: $VALIDATION_JOB_ID"
   # Code in next step goes here...
   ```

2. Wait for the Validation.

   ```bash
   # ...Code from previous step
   wait_for "$VALIDATION_JOB_ID"
   # Code in next step goes here...
   ```

   Because this Validation starts from your Review, its job info has `includesReviewFindings`, and its report is the combined report: the Review's findings and the Validation's, in one report. If it has `mergeNote` instead, the report has only the Validation's findings. To get them in one report, combine them, as described in [When a report is cut off at the AI reply limit: Start a Combined job](./REPORT-TOO-LONG.md#step-4-start-a-combined-job).

   **Optional:** To get the Validation's report, send a `GET` request to `/jobs/<jobId>/report`, with the `jobId` from step 1 above and your `Authorization` header.

3. Save the path file: the route the agent took through your API. It's saved as `path.md` in the folder you're running in.

   ```bash
   # ...Code from previous step
   curl -sf "https://agent-server-production-a722.up.railway.app/jobs/$VALIDATION_JOB_ID/path" -H "Authorization: Bearer $TRAILCHECK_API_KEY" -o path.md
   # Code in next step goes here...
   ```

<a name="generate-the-fix-file"></a>

## Step 5: Generate the fix file

In this step, you'll start a Fix job. It writes one fix file from the Validation's combined report, so the fix file covers the Review's findings and the Validation's. It costs one call. If no fix file is saved, the call is given back.

1. Send a `POST` request to `/fix`. The request body takes these fields:

   | Field | Required | What to send |
   | --- | --- | --- |
   | `priorReport.jobId` | Yes | The job ID of the job whose report the fix file should be based on: here, the `jobId` from Step 4. |
   | `aiModel.primaryName` | Yes | The name of any model your AI model key can call. |
   | `notifyEmail` | No | An email address to notify when the job is complete. Default: the address on the job in `priorReport.jobId`. |
   | `aiModel.cheapName` | No | A cheaper model for the lighter passes. Default: `primaryName`, for every pass. |
   | `aiModel.company` | No - but recommended| The AI model company, for example `anthropic`. Default: worked out from the key when possible. Always send it with a DeepSeek key, which can't be told apart from an OpenAI key, and with a Mistral key, which can't be recognized. |
   | `aiModel.key` | Yes - unless sent as a header | Your AI model key, if you don't send it in the `x-model-key` header. If you send both and they differ, the server returns `400`. |

   Send these headers:

   | Header | Required | What to send |
   | --- | --- | --- |
   | `Authorization` | Yes | `Bearer <your TrailCheck API key>` |
   | `x-model-key` | Yes - unless sent as `aiModel.key` | Your AI model key. |
   | `Content-Type` | Yes | `application/json` |

   ```bash
   # ...Code from previous step
   export FIX_JOB_ID=$(curl -s -X POST "https://agent-server-production-a722.up.railway.app/fix" \
     -H "Authorization: Bearer $TRAILCHECK_API_KEY" \
     -H "x-model-key: $MODEL_KEY" \
     -H "Content-Type: application/json" \
     -d '{
       "priorReport": { "jobId": "'"$VALIDATION_JOB_ID"'" },
       "aiModel": { "primaryName": "claude-sonnet-5-5" }
     }' | jq -r '.jobId // .error')
   echo "Fix job: $FIX_JOB_ID"
   # Code in next step goes here...
   ```

   The server returns `202` with a new job ID: the Fix job's.

2. Wait for the Fix job, then send a `GET` request to `/jobs/<jobId>/fix`, with the `jobId` from step 1 above, to save the fix file.

   ```bash
   # ...Code from previous step
   wait_for "$FIX_JOB_ID"
   curl -sf "https://agent-server-production-a722.up.railway.app/jobs/$FIX_JOB_ID/fix" -H "Authorization: Bearer $TRAILCHECK_API_KEY" -o fix.md
   ```

   If the Fix job's `status` is `Partial`, the fix file stopped partway. Finish it as described in [Finish a partial fix file](./PARTIAL-FIX-FILE.md), with the `jobId` from step 1 above. If it's `Failed`, `failureDetails` in the job info says why and what to do.

**Note:** If a job fails, the jobs before it still have their files. For example, if the Fix job fails, the Validation's combined report is still at `/jobs/<jobId>/report`, with the `jobId` from Step 4.

## Step 6: Apply the fix file

In this step, you'll hand the fix file to your coding agent. `fix.md` is written for a coding agent to follow, and it holds the fixes for the gaps in the report.

1. Make sure `fix.md` is in the repo where your docs and spec live. It's saved in the folder the calls ran from. If that folder isn't the docs repo, copy `fix.md` there. If an agent ran the calls for you, it already has the fix file, so you can stay in the same session.

2. Choose a run mode. If you don't name one, the agent asks which one you want.

   | Run mode | Paste into your agent | What the agent does |
   | --- | --- | --- |
   | Handle it yourself | `Run the fix file. Handle it yourself.` | Fixes the issues it can confirm and opens a PR without asking you anything. Anything unclear goes in a notes file in the PR with the question that would settle it. Issues that need an engineer go in a separate engineering notes file in the PR, and a second PR has docs workarounds in case they aren't fixed. |
   | Docs only | `Run the fix file. Docs only.` | Asks about your docs guidelines, fixes only docs, sample and spec issues, then asks you about anything unclear. Opens one docs PR. Issues that need an engineer go in a notes file in the PR. |
   | Prove everything | `Run the fix file. Prove everything.` | Explains each issue and shows you the details to decide on before changing anything. It offers to open a PR once it has gone through every issue. |

   In every mode, the agent treats the fix file as leads, not facts. It checks each issue in your repo first and skips any that don't actually need to be fixed.

   If the fix file has a section called "Lines held back for you to check", the agent goes through it first, in every mode. TrailCheck took these lines out of their tasks because they run a command against your site or give an AI tool an order. The agent shows you each line and asks whether it's safe to act on. It never runs a command from the fix file itself: for a command you approve, it tells you what it does and you run it.

3. Ask your coding agent to apply the fixes in the run mode you chose. If you're starting a new session, start it in the repo with your docs and spec. For example, with Claude Code:

   ```bash
   claude "Run the fix file. Handle it yourself."
   ```

4. Review the agent's recommended changes, and make any required edits/changes. Then publish your updated docs and spec.

## Full code

Save this as `trailcheck.sh` and run it with `bash trailcheck.sh`.

```bash
#!/usr/bin/env bash
set -euo pipefail

curl -s "https://agent-server-production-a722.up.railway.app/health"
echo

wait_for() {
  while true; do
    info=$(curl -s "https://agent-server-production-a722.up.railway.app/jobs/$1/info" -H "Authorization: Bearer $TRAILCHECK_API_KEY")
    job_status=$(echo "$info" | jq -r .status)
    [ "$job_status" != "In progress" ] && break
    sleep 60
  done
  echo "$info" | jq .
  [ "$job_status" = "Completed" ] || [ "$job_status" = "Partial" ]
}

# Review
export REVIEW_JOB_ID=$(curl -s -X POST "https://agent-server-production-a722.up.railway.app/review" \
  -H "Authorization: Bearer $TRAILCHECK_API_KEY" \
  -H "x-model-key: $MODEL_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Petstore API",
    "resources": ["https://petstore3.swagger.io/api/v3/openapi.json"],
    "aiModel": { "primaryName": "claude-sonnet-5-5" }
  }' | jq -r '.jobId // .error')
echo "Review job: $REVIEW_JOB_ID"

wait_for "$REVIEW_JOB_ID"

# Validation
export VALIDATION_JOB_ID=$(curl -s -X POST "https://agent-server-production-a722.up.railway.app/validation" \
  -H "Authorization: Bearer $TRAILCHECK_API_KEY" \
  -H "x-model-key: $MODEL_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "priorReport": { "jobId": "'"$REVIEW_JOB_ID"'" },
    "aiModel": { "primaryName": "claude-sonnet-5-5" }
  }' | jq -r '.jobId // .error')
echo "Validation job: $VALIDATION_JOB_ID"

wait_for "$VALIDATION_JOB_ID"

# Fix job
export FIX_JOB_ID=$(curl -s -X POST "https://agent-server-production-a722.up.railway.app/fix" \
  -H "Authorization: Bearer $TRAILCHECK_API_KEY" \
  -H "x-model-key: $MODEL_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "priorReport": { "jobId": "'"$VALIDATION_JOB_ID"'" },
    "aiModel": { "primaryName": "claude-sonnet-5-5" }
  }' | jq -r '.jobId // .error')
echo "Fix job: $FIX_JOB_ID"

wait_for "$FIX_JOB_ID"
curl -sf "https://agent-server-production-a722.up.railway.app/jobs/$VALIDATION_JOB_ID/report" -H "Authorization: Bearer $TRAILCHECK_API_KEY" -o report.md
curl -sf "https://agent-server-production-a722.up.railway.app/jobs/$VALIDATION_JOB_ID/path" -H "Authorization: Bearer $TRAILCHECK_API_KEY" -o path.md
curl -sf "https://agent-server-production-a722.up.railway.app/jobs/$FIX_JOB_ID/fix" -H "Authorization: Bearer $TRAILCHECK_API_KEY" -o fix.md
if [ "$(curl -s "https://agent-server-production-a722.up.railway.app/jobs/$FIX_JOB_ID/info" -H "Authorization: Bearer $TRAILCHECK_API_KEY" | jq -r .status)" = "Partial" ]; then
  echo "The fix file stopped partway. To finish it: bash finish-fix.sh $FIX_JOB_ID (see PARTIAL-FIX-FILE.md)"
fi
```

## Next steps

- **Check against your own style guide.** Send `guidelines`, your API style guide as a Markdown string, on the Review start.
- **Review the notes.** Your coding agent leaves notes on what it couldn't settle on its own: questions to answer, and issues that need an engineer. Look into anything that needs more research or sign-off from another person.
- **Run it again after you fix things.** Start a new Review with the `jobId` from Step 2 in `priorReport.jobId`. It keeps the earlier use cases and adds any new `resources` you send.

## Run it with an agent

To have your coding agent start the Review, the Validation and the Fix job for you, point it at the `review-then-validation-then-fix` workflow in [arazzo.yaml](./arazzo.yaml).
