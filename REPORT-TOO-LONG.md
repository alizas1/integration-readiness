# When a report is cut off at the AI reply limit

Sometimes one job can't check all of your use cases at once. If a job takes on too much at once, checking multiple complex use cases or reading a lot of resources, its report grows too long for the AI to write in one reply. The AI stops partway, and the job ends without a report. Its status shows `Failed`, with the error code `reply_limit` and a message such as "The report was cut off at the 128,000-token reply limit for claude-sonnet-5-5 before it was handed in."

If this happens, you can split the use cases across smaller jobs, and each job reports on its share. To get one report and one fix file for all of them, you combine those jobs with the Combine call. It costs one call, and it joins the reports into one, with each finding counted once.

You might need this when:

- **A Review or a Validation was cut off at the reply limit.** Its job info shows `"failureCode": "reply_limit"`. Follow the steps below.
- **You want a closer look at some use cases.** Give them smaller jobs of their own, starting at Step 2 with the use cases you choose, then combine them in Step 4.
- **A Validation's job info has `mergeNote`.** The Validation finished, but its report has only its own findings, not the Review's. Start at Step 4. The first `/combine` after a `mergeNote` is at no cost to your plan.

If a Validation that didn't start from a Review was cut off, split its use cases across two smaller Validations, each with the cut-off job's ID in `priorReport.jobId`, `2` in `useCases.max`, and half of the use case titles in `useCases.specified`. Their reports can't be combined into one, because Combine needs at least one Review. Generate a fix file from each, as described in [Get started with TrailCheck: Generate the fix file](./TUTORIAL.md#step-5-generate-the-fix-file).

If a Combined job was cut off, use each job's own report to generate a fix file from each, as described in [Get started with TrailCheck: Generate the fix file](./TUTORIAL.md#step-5-generate-the-fix-file).

Only combine jobs about the same resources. TrailCheck doesn't check this, and unrelated jobs give a misleading report.

The examples use `curl`, `jq` and a bash shell, with your keys in `TRAILCHECK_API_KEY` and `MODEL_KEY`, as described in [Get started with TrailCheck](./TUTORIAL.md).

## Step 1: Check why the job failed

Send a `GET` request to `/jobs/<jobId>/info`, with the `jobId` of the failed Review or Validation: from its email, or from `GET /jobs?status=Failed`. For a Validation, the job info looks like this:

```json
{
  "id": "00000000-0000-0000-0000-000000000002",
  "status": "Failed",
  "type": "Validation",
  "priorReportJobIds": ["00000000-0000-0000-0000-000000000001"],
  "failureCode": "reply_limit"
}
```

| Field | What it means |
| --- | --- |
| `id` | The ID of the Validation that failed. You don't need it again: the smaller Validations in Step 2 start from the Review, not from this job. |
| `status` | `Failed`: the job ended without saving a report, so the call it used was given back to your plan. |
| `type` | `Validation`: the job worked through each use case from your resources, and was meant to return the combined report with the Review's findings. |
| `priorReportJobIds` | The Review the Validation started from. Steps 2 and 4 use its ID: the smaller Validations start from it, and the Combined job joins it with them. |
| `failureCode` | `reply_limit`: the report was cut off at the AI model's reply limit before it was handed in, because checking all the use cases at once made it too long. `failureDetails`, also in the job info, says the same in words, with what to do. |

Then send a `GET` request to `/jobs/<jobId>/info`, with the Review's ID from `priorReportJobIds`. Its `useCaseRecords` list the Review's use cases and their IDs, such as `uc-1` to `uc-4`. Numbers can skip, so use the IDs you see there.

```bash
export REVIEW_JOB_ID="<the Review's ID from priorReportJobIds>"
```

## Step 2: Start two smaller jobs

Divide the use cases between two new jobs of the same kind as the one that failed. Each one costs one call.

### To split a Validation

Send two `POST` requests to `/validation`, each with the Review's ID from Step 1 in `priorReport.jobId`, half of the Review's use case IDs in `useCases.ids`, and the number of IDs in that half in `useCases.max`. Each report includes all of the Review's findings, with the use cases it didn't check listed as not run.

```bash
export VALIDATION_A_JOB_ID=$(curl -s -X POST "https://agent-server-production-a722.up.railway.app/validation" \
  -H "Authorization: Bearer $TRAILCHECK_API_KEY" \
  -H "x-model-key: $MODEL_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "priorReport": { "jobId": "'"$REVIEW_JOB_ID"'" },
    "useCases": { "max": 2, "ids": ["uc-1", "uc-2"] },
    "aiModel": { "primaryName": "claude-sonnet-5-5" }
  }' | jq -r '.jobId // .error')
```

Send the second the same way, with `["uc-3", "uc-4"]`, and save its ID as `VALIDATION_B_JOB_ID`. If the Review has 3 use cases, send `["uc-3"]` and `1` in `useCases.max`.

### To split a Review

**If you specified use cases:**

Run 2 smaller reviews each with half the use cases. Send two `POST` requests to `/review`, each with the failed Review's `jobId` in `priorReport.jobId`, `2` in `useCases.max`, and different titles in `useCases.specified`. A use case's title is the text you sent in `useCases.specified` (for example: `["Create a customer", "Cancel a subscription"]`).

**If you didn't specify use cases:**

Run a new smaller review. Send one `POST` request to `/review`, with the failed Review's `jobId` in `priorReport.jobId`, `2` in `useCases.max`, and no titles. The Review chooses 2 use cases on its own, and copies the failed Review's resources. That Review is the whole flow: wait for it as described in [Get started with TrailCheck: Wait for the job](./TUTORIAL.md#step-3-wait-for-the-job), then generate its fix file as described in [Get started with TrailCheck: Generate the fix file](./TUTORIAL.md#step-5-generate-the-fix-file). You don't need the rest of this guide.

## Step 3: Wait for both

Send a `GET` request to `/jobs/<jobId>/info` once a minute, with each `jobId` from the `202`s in Step 2, until both are no longer `In progress`. When both are `Completed`, go to Step 4. If one is `Failed`, `failureDetails` says why and what to do.

## Step 4: Start a Combined job

Send a `POST` request to `/combine`, with the IDs of the jobs to join in `priorReport.jobIds`:

- **To combine Validations:** the Review's ID from `priorReportJobIds` in Step 1, and the IDs of the two smaller Validations from Step 2.
- **To combine Reviews:** the `jobId`s of both smaller Reviews from Step 2.
- **To combine a Validation that has `mergeNote`:** the Validation's ID, and the Review's ID from the Validation's `priorReportJobIds`.

The first `/combine` after a `mergeNote` is at no cost to your plan.

| Field | Required | What to send |
| --- | --- | --- |
| `priorReport.jobIds` | Yes | The IDs of the jobs to combine, as a list: at least two, with at least one Review. With fewer, or with no Review, the server returns `400` with `send priorReport.jobIds with one or more Review jobs, plus any Validation jobs`, and no call is used. |
| `aiModel.primaryName` | Yes | The name of any model your AI model key can call. It writes the combined report. |
| `title` | No | A name for the job. It appears in the job info, the job list and the email. |
| `notifyEmail` | No | An email address to notify when the job ends, with the status and how to get the combined report. |
| `aiModel.cheapName` | No | A cheaper model for the lighter passes. Default: `primaryName`, for every pass. |
| `aiModel.company` | No - but recommended | The AI model company, for example `anthropic`. Default: worked out from the key when possible. Always send it with a DeepSeek key, which can't be told apart from an OpenAI key, and with a Mistral key, which can't be recognized. |
| `aiModel.key` | Yes - unless sent as a header | Your AI model key, if you don't send it in the `x-model-key` header. If you send both and they differ, the server returns `400`. |

This example combines Validations:

```bash
export COMBINED_JOB_ID=$(curl -s -X POST "https://agent-server-production-a722.up.railway.app/combine" \
  -H "Authorization: Bearer $TRAILCHECK_API_KEY" \
  -H "x-model-key: $MODEL_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "priorReport": { "jobIds": ["'"$REVIEW_JOB_ID"'", "'"$VALIDATION_A_JOB_ID"'", "'"$VALIDATION_B_JOB_ID"'"] },
    "aiModel": { "primaryName": "claude-sonnet-5-5" }
  }' | jq -r '.jobId // .error')
```

## Step 5: Get the combined report

Wait until the Combined job is no longer `In progress`, with the `jobId` from the `202` in Step 4. When it's `Completed`, send a `GET` request to `/jobs/<jobId>/report`, with the same `jobId`. If it's `Failed`, `failureDetails` says why and what to do.

```bash
curl -sf "https://agent-server-production-a722.up.railway.app/jobs/$COMBINED_JOB_ID/report" -H "Authorization: Bearer $TRAILCHECK_API_KEY" -o combined-report.md
```

## Step 6: Generate the fix file

Start a Fix job as described in [Get started with TrailCheck: Generate the fix file](./TUTORIAL.md#step-5-generate-the-fix-file), with the `jobId` from the `202` in Step 4 in `priorReport.jobId`. The fix file covers every finding in the combined report. If the Fix job's `status` is `Partial`, the fix file stopped partway: finish it as described in [Finish a partial fix file](./PARTIAL-FIX-FILE.md).

## Step 7: Apply the fix file

Hand `fix.md` to your coding agent, and choose a run mode, as described in [Get started with TrailCheck: Apply the fix file](./TUTORIAL.md#step-6-apply-the-fix-file).

## Code samples

### Splitting and combining a failed Validation

Save this as `combine.sh` and run it with the Review's ID from Step 1: `bash combine.sh <id>`. It runs Steps 2 to 6: it reads the Review's use case IDs, splits them between two Validations, then starts the Combined job and the Fix job. It saves `combined-report.md` and `fix.md`, ready for Step 7. If a job doesn't start, it prints the server's message and stops. If a job fails, it prints `failureDetails` and stops.

```bash
#!/usr/bin/env bash
set -euo pipefail

# Usage: bash combine.sh <Review jobId>
REVIEW_JOB_ID="${1:?Send the ID of the Review: bash combine.sh <jobId>}"
HOST="https://agent-server-production-a722.up.railway.app"

wait_for() {
  while true; do
    info=$(curl -s "$HOST/jobs/$1/info" -H "Authorization: Bearer $TRAILCHECK_API_KEY")
    job_status=$(echo "$info" | jq -r .status)
    [ "$job_status" != "In progress" ] && break
    sleep 60
  done
  echo "$info" | jq 'with_entries(select(.key == "id" or .key == "status" or .key == "failureDetails"))'
  [ "$job_status" = "Completed" ] || [ "$job_status" = "Partial" ]
}

# Prints the job ID from a start's reply, or the server's message and stops.
job_id() {
  id=$(echo "$1" | jq -r '.jobId // empty')
  if [ -z "$id" ]; then
    echo "$2 didn't start: $(echo "$1" | jq -r '.error // .')" >&2
    exit 1
  fi
  echo "$id"
}

start_validation() {
  curl -s -X POST "$HOST/validation" \
    -H "Authorization: Bearer $TRAILCHECK_API_KEY" \
    -H "x-model-key: $MODEL_KEY" \
    -H "Content-Type: application/json" \
    -d '{
      "priorReport": { "jobId": "'"$REVIEW_JOB_ID"'" },
      "useCases": { "max": '"$(echo "$1" | jq length)"', "ids": '"$1"' },
      "aiModel": { "primaryName": "claude-sonnet-5-5" }
    }'
}

# Step 2: read the Review's use case IDs, and start two smaller Validations, each with half of them
USE_CASE_IDS=$(curl -s "$HOST/jobs/$REVIEW_JOB_ID/info" -H "Authorization: Bearer $TRAILCHECK_API_KEY" | jq -c '[.useCaseRecords[]?.id]')
if [ "$(echo "$USE_CASE_IDS" | jq length)" -lt 2 ]; then
  echo "Job $REVIEW_JOB_ID has fewer than 2 use cases with IDs, so there's nothing to split. Check that it's the Review's ID from Step 1."
  exit 1
fi
FIRST_HALF=$(echo "$USE_CASE_IDS" | jq -c '.[:(length / 2 | ceil)]')
SECOND_HALF=$(echo "$USE_CASE_IDS" | jq -c '.[(length / 2 | ceil):]')
VALIDATION_A_JOB_ID=$(job_id "$(start_validation "$FIRST_HALF")" "The Validation for $FIRST_HALF")
VALIDATION_B_JOB_ID=$(job_id "$(start_validation "$SECOND_HALF")" "The Validation for $SECOND_HALF")
echo "Validation jobs: $VALIDATION_A_JOB_ID $VALIDATION_B_JOB_ID"

# Step 3: wait for both
wait_for "$VALIDATION_A_JOB_ID"
wait_for "$VALIDATION_B_JOB_ID"

# Step 4: combine the Review and both Validations
COMBINED_JOB_ID=$(job_id "$(curl -s -X POST "$HOST/combine" \
  -H "Authorization: Bearer $TRAILCHECK_API_KEY" \
  -H "x-model-key: $MODEL_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "priorReport": { "jobIds": ["'"$REVIEW_JOB_ID"'", "'"$VALIDATION_A_JOB_ID"'", "'"$VALIDATION_B_JOB_ID"'"] },
    "aiModel": { "primaryName": "claude-sonnet-5-5" }
  }')" "The Combined job")
echo "Combined job: $COMBINED_JOB_ID"

# Step 5: wait, then get the combined report
wait_for "$COMBINED_JOB_ID"
curl -sf "$HOST/jobs/$COMBINED_JOB_ID/report" -H "Authorization: Bearer $TRAILCHECK_API_KEY" -o combined-report.md
echo "Combined report saved to combined-report.md"

# Step 6: generate the fix file from the combined report
FIX_JOB_ID=$(job_id "$(curl -s -X POST "$HOST/fix" \
  -H "Authorization: Bearer $TRAILCHECK_API_KEY" \
  -H "x-model-key: $MODEL_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "priorReport": { "jobId": "'"$COMBINED_JOB_ID"'" },
    "aiModel": { "primaryName": "claude-sonnet-5-5" }
  }')" "The Fix job")
echo "Fix job: $FIX_JOB_ID"
wait_for "$FIX_JOB_ID"
curl -sf "$HOST/jobs/$FIX_JOB_ID/fix" -H "Authorization: Bearer $TRAILCHECK_API_KEY" -o fix.md
echo "Fix file saved to fix.md"
if [ "$job_status" = "Partial" ]; then
  echo "The fix file stopped partway. To finish it: bash finish-fix.sh $FIX_JOB_ID (see PARTIAL-FIX-FILE.md)"
fi
```

### Splitting and combining a failed Review

Save this as `split-review.sh` and run it with the failed Review's `id` from Step 1 and the two halves of its use case titles, as lists: `bash split-review.sh <id> '["Send a payment", "Refund a payment"]' '["Create a customer", "Cancel a subscription"]'`. It runs Steps 2 to 6: two Reviews with the titles split between them, the Combined job, and the Fix job. It saves `combined-report.md` and `fix.md`, ready for Step 7. If a job fails, it prints `failureDetails` and stops.

```bash
#!/usr/bin/env bash
set -euo pipefail

# Usage: bash split-review.sh <failed Review jobId> '<first half of titles>' '<second half of titles>'
# For example: bash split-review.sh <jobId> '["Send a payment", "Refund a payment"]' '["Create a customer", "Cancel a subscription"]'
FAILED_REVIEW_JOB_ID="${1:?Send the ID of the failed Review, then the two halves of its use case titles}"
FIRST_HALF="${2:?Send the first half of the use case titles, as a JSON list}"
SECOND_HALF="${3:?Send the second half of the use case titles, as a JSON list}"
HOST="https://agent-server-production-a722.up.railway.app"

wait_for() {
  while true; do
    info=$(curl -s "$HOST/jobs/$1/info" -H "Authorization: Bearer $TRAILCHECK_API_KEY")
    job_status=$(echo "$info" | jq -r .status)
    [ "$job_status" != "In progress" ] && break
    sleep 60
  done
  echo "$info" | jq 'with_entries(select(.key == "id" or .key == "status" or .key == "failureDetails"))'
  [ "$job_status" = "Completed" ] || [ "$job_status" = "Partial" ]
}

start_review() {
  curl -s -X POST "$HOST/review" \
    -H "Authorization: Bearer $TRAILCHECK_API_KEY" \
    -H "x-model-key: $MODEL_KEY" \
    -H "Content-Type: application/json" \
    -d '{
      "priorReport": { "jobId": "'"$FAILED_REVIEW_JOB_ID"'" },
      "useCases": { "max": 2, "specified": '"$1"' },
      "aiModel": { "primaryName": "claude-sonnet-5-5" }
    }' | jq -r '.jobId // .error'
}

# Step 2: start two smaller Reviews, each with half of the use case titles
REVIEW_A_JOB_ID=$(start_review "$FIRST_HALF")
REVIEW_B_JOB_ID=$(start_review "$SECOND_HALF")
echo "Review jobs: $REVIEW_A_JOB_ID $REVIEW_B_JOB_ID"

# Step 3: wait for both
wait_for "$REVIEW_A_JOB_ID"
wait_for "$REVIEW_B_JOB_ID"

# Step 4: combine both Reviews
COMBINED_JOB_ID=$(curl -s -X POST "$HOST/combine" \
  -H "Authorization: Bearer $TRAILCHECK_API_KEY" \
  -H "x-model-key: $MODEL_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "priorReport": { "jobIds": ["'"$REVIEW_A_JOB_ID"'", "'"$REVIEW_B_JOB_ID"'"] },
    "aiModel": { "primaryName": "claude-sonnet-5-5" }
  }' | jq -r '.jobId // .error')
echo "Combined job: $COMBINED_JOB_ID"

# Step 5: wait, then get the combined report
wait_for "$COMBINED_JOB_ID"
curl -sf "$HOST/jobs/$COMBINED_JOB_ID/report" -H "Authorization: Bearer $TRAILCHECK_API_KEY" -o combined-report.md
echo "Combined report saved to combined-report.md"

# Step 6: generate the fix file from the combined report
FIX_JOB_ID=$(curl -s -X POST "$HOST/fix" \
  -H "Authorization: Bearer $TRAILCHECK_API_KEY" \
  -H "x-model-key: $MODEL_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "priorReport": { "jobId": "'"$COMBINED_JOB_ID"'" },
    "aiModel": { "primaryName": "claude-sonnet-5-5" }
  }' | jq -r '.jobId // .error')
echo "Fix job: $FIX_JOB_ID"
wait_for "$FIX_JOB_ID"
curl -sf "$HOST/jobs/$FIX_JOB_ID/fix" -H "Authorization: Bearer $TRAILCHECK_API_KEY" -o fix.md
echo "Fix file saved to fix.md"
if [ "$job_status" = "Partial" ]; then
  echo "The fix file stopped partway. To finish it: bash finish-fix.sh $FIX_JOB_ID (see PARTIAL-FIX-FILE.md)"
fi
```

## Run it with an agent

To have your coding agent run these steps, point it at the workflow in [arazzo.yaml](./arazzo.yaml) for the job that was cut off: `split-validation-and-combine` for a Validation, or `split-review-and-combine` for a Review. Each one starts the two smaller jobs, combines them, and generates the fix file.
