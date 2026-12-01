# Finish a partial fix file

A fix file is written in parts when it's too long for one AI reply. When the parts run out before every task is written, the Fix job ends with the status `Partial`: the tasks written so far are saved, and the rest are missing. This guide shows how to get the rest. Finishing a partial fix file is at no cost to your plan.

The examples use `curl`, `jq` and a bash shell, with your keys in `TRAILCHECK_API_KEY` and `MODEL_KEY`, as described in [Get started with TrailCheck](./TUTORIAL.md).

## Step 1: Check where the fix file stops

Send a `GET` request to `/jobs/<jobId>/info`, with the `jobId` from the `202` of the `POST /fix` that started the Fix job. If you don't have it, send a `GET` request to `/jobs?type=Fix&status=Partial`: it lists your partial Fix jobs, newest first. A partial Fix job looks like this:

```json
{
  "id": "00000000-0000-0000-0000-000000000003",
  "status": "Partial",
  "type": "Fix",
  "priorReportJobIds": ["00000000-0000-0000-0000-000000000002"],
  "partialFixDetails": {
    "note": "The fix file was only partially generated. It stops before task #7.",
    "stopsBeforeTask": 7
  }
}
```

| Field | What it means |
| --- | --- |
| `id` | The partial Fix job's ID. Steps 2 and 3 use it. |
| `status` | `Partial`: the fix file stops partway. |
| `type` | `Fix`: a job that writes a fix file from a report. |
| `priorReportJobIds` | The report the fix file is based on. |
| `partialFixDetails.note` | Where the fix file stops, in words. |
| `partialFixDetails.stopsBeforeTask` | The first task that's missing. Here, tasks #1 to #6 are saved. |

Save the Fix job's ID for the next steps:

```bash
export FIX_JOB_ID="<the id from Step 1>"
```

## Step 2: Get the partial fix file

Send a `GET` request to `/jobs/<jobId>/fix`, with the `id` from Step 1. The file has every task written so far, and its beginning says where it stops and how to generate the rest. You can start working through those tasks now.

```bash
curl -sf "https://agent-server-production-a722.up.railway.app/jobs/$FIX_JOB_ID/fix" -H "Authorization: Bearer $TRAILCHECK_API_KEY" -o fix.md
```

## Step 3: Generate the rest of the fix file

Send a `POST` request to `/fix`, with the `id` from Step 1 in `priorReport.jobId`. It's at no cost to your plan, so the `202` has the new job's ID and no `remainingCalls`.

```bash
export NEXT_FIX_JOB_ID=$(curl -s -X POST "https://agent-server-production-a722.up.railway.app/fix" \
  -H "Authorization: Bearer $TRAILCHECK_API_KEY" \
  -H "x-model-key: $MODEL_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "priorReport": { "jobId": "'"$FIX_JOB_ID"'" },
    "aiModel": { "primaryName": "claude-sonnet-5-5" }
  }' | jq -r '.jobId // .error')
echo "Fix job: $NEXT_FIX_JOB_ID"
```

The new Fix job's info has `continuedFromJobId`, the partial Fix job's ID. If another Fix job for the same report is still running, for example because this request was sent twice, the server returns `409` with `{ "error": "the fix file is already being written" }`. That Fix job is already writing the fix file, so use it instead of starting another: its ID is the last one in `fixJobIds`, in the job info of the report job, with the `jobId` from `priorReportJobIds` in Step 1. When it ends `Completed`, get its fix file as described in Step 4. When it ends `Partial`, go back to Step 1 with its ID.

## Step 4: Check how the new Fix job ended

Send a `GET` request to `/jobs/<jobId>/info` once a minute, with the `jobId` from the `202` in Step 3, until its `status` is no longer `In progress`. Then:

| `status` | What to do |
| --- | --- |
| `Completed` | The rest of the fix file is written. Go to Step 5. |
| `Partial` | The fix file stopped partway again, a few tasks further on. Go back to Step 1, with the `jobId` from the `202` in Step 3. Each Fix job started from a partial one is at no cost to your plan. |
| `Failed` | `failureDetails` in the job info says why, and what to do. When it says to send the same `POST /fix` request again, start another Fix job from the same partial one, as described in Step 3, with the `id` from Step 1. That one is at no cost to your plan too. When `failureCode` is `refused`, the fix file check refused a line: starting again won't help, TrailCheck staff are notified, and `failureDetails` says how to contact support. Starting a Fix job from the failed one, instead of from the partial one, writes a new fix file from the report, from task #1, and costs a call. |

```bash
while [ "$(curl -s "https://agent-server-production-a722.up.railway.app/jobs/$NEXT_FIX_JOB_ID/info" -H "Authorization: Bearer $TRAILCHECK_API_KEY" | jq -r .status)" = "In progress" ]; do sleep 60; done
curl -s "https://agent-server-production-a722.up.railway.app/jobs/$NEXT_FIX_JOB_ID/info" -H "Authorization: Bearer $TRAILCHECK_API_KEY" | jq '{status, failureDetails}'
```

## Step 5: Get the whole fix file

Send a `GET` request to `/jobs/<jobId>/fix`, with the `jobId` from the `202` in Step 3. The fix file has every task: the ones from the partial file, and the rest. It replaces the partial file you got in Step 2.

```bash
curl -sf "https://agent-server-production-a722.up.railway.app/jobs/$NEXT_FIX_JOB_ID/fix" -H "Authorization: Bearer $TRAILCHECK_API_KEY" -o fix.md
```

## Step 6: Apply the fix file

Hand `fix.md` to your coding agent, and choose a run mode, as described in [Get started with TrailCheck: Apply the fix file](./TUTORIAL.md#step-6-apply-the-fix-file).

## Full code

Save this as `finish-fix.sh` and run it with the partial Fix job's `id` from Step 1: `bash finish-fix.sh <id>`. It runs Steps 2 to 5: it saves the partial fix file, generates the rest until a Fix job ends `Completed`, and saves the whole fix file as `fix.md`, ready for Step 6. If a Fix job fails, it prints `failureDetails` and stops.

```bash
#!/usr/bin/env bash
set -euo pipefail

# Usage: bash finish-fix.sh <partial Fix job ID>
FIX_JOB_ID="${1:?Send the ID of the partial Fix job: bash finish-fix.sh <jobId>}"
HOST="https://agent-server-production-a722.up.railway.app"

status_of() {
  curl -s "$HOST/jobs/$1/info" -H "Authorization: Bearer $TRAILCHECK_API_KEY" | jq -r .status
}

# Step 2: get the partial fix file
curl -sf "$HOST/jobs/$FIX_JOB_ID/fix" -H "Authorization: Bearer $TRAILCHECK_API_KEY" -o fix.md
echo "Partial fix file saved to fix.md"

while true; do
  # Step 3: generate the rest of the fix file
  NEXT_FIX_JOB_ID=$(curl -s -X POST "$HOST/fix" \
    -H "Authorization: Bearer $TRAILCHECK_API_KEY" \
    -H "x-model-key: $MODEL_KEY" \
    -H "Content-Type: application/json" \
    -d '{
      "priorReport": { "jobId": "'"$FIX_JOB_ID"'" },
      "aiModel": { "primaryName": "claude-sonnet-5-5" }
    }' | jq -r '.jobId // .error')
  if ! [[ "$NEXT_FIX_JOB_ID" =~ ^[0-9a-f-]{36}$ ]]; then
    echo "The Fix job didn't start: $NEXT_FIX_JOB_ID"
    exit 1
  fi
  echo "Fix job: $NEXT_FIX_JOB_ID"

  # Step 4: check how the new Fix job ended
  while [ "$(status_of "$NEXT_FIX_JOB_ID")" = "In progress" ]; do sleep 60; done
  job_status=$(status_of "$NEXT_FIX_JOB_ID")
  case "$job_status" in
    Completed)
      # Step 5: get the whole fix file
      curl -sf "$HOST/jobs/$NEXT_FIX_JOB_ID/fix" -H "Authorization: Bearer $TRAILCHECK_API_KEY" -o fix.md
      echo "Whole fix file saved to fix.md"
      exit 0
      ;;
    Partial)
      curl -sf "$HOST/jobs/$NEXT_FIX_JOB_ID/fix" -H "Authorization: Bearer $TRAILCHECK_API_KEY" -o fix.md
      echo "Stopped partway again. Generating the rest from Fix job $NEXT_FIX_JOB_ID."
      FIX_JOB_ID="$NEXT_FIX_JOB_ID"
      ;;
    *)
      echo "Fix job $NEXT_FIX_JOB_ID failed:"
      curl -s "$HOST/jobs/$NEXT_FIX_JOB_ID/info" -H "Authorization: Bearer $TRAILCHECK_API_KEY" | jq -r .failureDetails
      echo "If it says to send the same POST /fix request again, run this script again with $FIX_JOB_ID."
      exit 1
      ;;
  esac
done
```

## Run it with an agent

To have your coding agent run these steps, point it at the `finish-partial-fix` workflow in [arazzo.yaml](./arazzo.yaml). It runs one round: when the new Fix job ends `Partial` again, the agent runs the workflow again with that Fix job's ID.
