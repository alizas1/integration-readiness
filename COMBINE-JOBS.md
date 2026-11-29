# Get one report from jobs that split your use cases

Sometimes one job can't check all of your use cases at once. Then you split the use cases across smaller jobs, and each job reports on its share. To get one report and one fix file for all of them, you combine those jobs with the Combine call. It costs one call, and it joins the reports into one, with each finding counted once.

You might need this when:

- **A Validation's report was too long** for one AI reply, so the Validation failed. This guide follows that case, step by step.
- **A Review's report was too long.** Start two smaller Reviews that split the use cases, as in [When a report is too long](./REPORT-TOO-LONG.md), then go to Step 4 with both Reviews.
- **You split the use cases yourself,** for example to check some of them more closely. Go to Step 4 with the Review and your Validations.
- **A Validation's job info has `mergeNote`:** its report has only the Validation's findings, not the Review's. Go to Step 4 with the Validation and the Review in its `priorReportJobIds`. The first `/combine` after a `mergeNote` is at no cost to your plan.

Only combine jobs about the same resources. TrailCheck doesn't check this, and unrelated jobs give a misleading report.

The examples use `curl`, `jq` and a bash shell, with your keys in `TRAILCHECK_API_KEY` and `MODEL_KEY`, as in the [tutorial](./TUTORIAL.md).

## Step 1: Check why the Validation failed

Send a `GET` request to `/jobs/<jobId>/info`, with the `jobId` of the Validation that failed: from its email, or from `GET /jobs?type=Validation&status=Failed`. When its report was too long, the job info looks like this:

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

## Step 2: Start two smaller Validations

Send two `POST` requests to `/validation`, each with the Review's ID from Step 1 in `priorReport.jobId`, `2` in `useCases.max`, and half of the Review's use case IDs in `useCases.ids`. Each costs one call, and each report includes all of the Review's findings, with the use cases it didn't check listed as not run.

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

Send the second the same way, with `["uc-3", "uc-4"]`, and save its ID as `VALIDATION_B_JOB_ID`.

## Step 3: Wait for both Validations

Send a `GET` request to `/jobs/<jobId>/info` once a minute, with each `jobId` from the `202`s in Step 2, until both are no longer `In progress`. When both are `Completed`, go to Step 4. If one is `Failed`, `failureDetails` says why and what to do.

## Step 4: Start a Combined job

Send a `POST` request to `/combine`, with the IDs to join in `priorReport.jobIds`: here, the Review's ID from Step 1 and both `jobId`s from Step 2. Each Validation's report already includes the Review's findings, so they aren't counted twice.

| Field | Required | What to send |
| --- | --- | --- |
| `priorReport.jobIds` | Yes | The IDs of the jobs to combine, as a list: at least two, with at least one Review. With fewer, or with no Review, the server returns `400` with `send priorReport.jobIds with one or more Review jobs, plus any Validation jobs`, and no call is used. |
| `aiModel.primaryName` | Yes | The name of any model your AI model key can call. It writes the combined report. |
| `title` | No | A name for the job. It appears in the job info, the job list and the email. |
| `notifyEmail` | No | An email address to notify when the job ends, with the status and how to get the combined report. |
| `aiModel.cheapName` | No | A cheaper model for the lighter passes. Default: `primaryName`, for every pass. |
| `aiModel.company` | No - but recommended | The AI model company, for example `anthropic`. Default: worked out from the key. |
| `aiModel.key` | Yes - unless sent as a header | Your AI model key, if you don't send it in the `x-model-key` header. If you send both and they differ, the server returns `400`. |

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

Start a Fix job as in [Step 5 of the tutorial](./TUTORIAL.md#step-5-generate-the-fix-file), with the `jobId` from the `202` in Step 4 in `priorReport.jobId`. The fix file covers every finding in the combined report. If the Fix job's `status` is `Partial`, the fix file stopped partway: finish it with [Finish a partial fix file](./PARTIAL-FIX-FILE.md).

## Step 7: Apply the fix file

Hand `fix.md` to your coding agent, and choose a run mode, as in [Step 6 of the tutorial](./TUTORIAL.md#step-6-apply-the-fix-file).

## Full code

Save this as `combine.sh` and run it with the Review's ID from Step 1: `bash combine.sh <id>`. It runs Steps 2 to 6: two Validations with `uc-1` to `uc-4` split between them, the Combined job, and the Fix job. It saves `combined-report.md` and `fix.md`, ready for Step 7. If the Review's use case IDs differ, change them in Step 2 of the script. If a job fails, it prints `failureDetails` and stops.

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

start_validation() {
  curl -s -X POST "$HOST/validation" \
    -H "Authorization: Bearer $TRAILCHECK_API_KEY" \
    -H "x-model-key: $MODEL_KEY" \
    -H "Content-Type: application/json" \
    -d '{
      "priorReport": { "jobId": "'"$REVIEW_JOB_ID"'" },
      "useCases": { "max": 2, "ids": '"$1"' },
      "aiModel": { "primaryName": "claude-sonnet-5-5" }
    }' | jq -r '.jobId // .error'
}

# Step 2: start two smaller Validations, each with half of the Review's use cases
VALIDATION_A_JOB_ID=$(start_validation '["uc-1", "uc-2"]')
VALIDATION_B_JOB_ID=$(start_validation '["uc-3", "uc-4"]')
echo "Validation jobs: $VALIDATION_A_JOB_ID $VALIDATION_B_JOB_ID"

# Step 3: wait for both
wait_for "$VALIDATION_A_JOB_ID"
wait_for "$VALIDATION_B_JOB_ID"

# Step 4: combine the Review and both Validations
COMBINED_JOB_ID=$(curl -s -X POST "$HOST/combine" \
  -H "Authorization: Bearer $TRAILCHECK_API_KEY" \
  -H "x-model-key: $MODEL_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "priorReport": { "jobIds": ["'"$REVIEW_JOB_ID"'", "'"$VALIDATION_A_JOB_ID"'", "'"$VALIDATION_B_JOB_ID"'"] },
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
