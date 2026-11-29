# Finish a partial fix file

A fix file is written in parts when it's too long for one AI reply. When the parts run out before every task is written, the Fix job ends with the status `Partial`: the tasks written so far are saved, and the rest are missing. This guide shows how to get the rest. Finishing a partial fix file is at no cost to your plan.

The examples use `curl`, `jq` and a bash shell, with your keys in `TRAILCHECK_API_KEY` and `MODEL_KEY`, as in the [tutorial](./TUTORIAL.md).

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

The new Fix job's info has `continuedFromJobId`, the partial Fix job's ID. If another Fix job for the same report is still running, for example because this request was sent twice, the server returns `409` with `{ "error": "the fix file is already being written" }`. That Fix job is already writing the fix file, so use it instead of starting another: its ID is the last one in `fixJobIds`, in the job info of the report job, with the `jobId` from `priorReportJobIds` in Step 1. When it ends `Completed`, get its fix file as in Step 4. When it ends `Partial`, go back to Step 1 with its ID.

## Step 4: Check how the new Fix job ended

Send a `GET` request to `/jobs/<jobId>/info` once a minute, with the `jobId` from the `202` in Step 3, until its `status` is no longer `In progress`. Then:

| `status` | What to do |
| --- | --- |
| `Completed` | Send a `GET` request to `/jobs/<jobId>/fix`, with the `jobId` from the `202` in Step 3. The fix file has every task: the ones from the partial file, and the rest. It replaces the partial file you got in Step 2. |
| `Partial` | The fix file stopped partway again, a few tasks further on. Go back to Step 1, with the `jobId` from the `202` in Step 3. Each Fix job started from a partial one is at no cost to your plan. |
| `Failed` | `failureDetails` in the job info says why, and what to do. When it says to call Generate Fix File again, start another Fix job from the same partial one, as in Step 3, with the `id` from Step 1. That one is at no cost to your plan too. When `failureCode` is `refused`, the fix file check refused a line: starting again won't help, TrailCheck staff are notified, and `failureDetails` says how to contact support. Starting a Fix job from the failed one, instead of from the partial one, writes a new fix file from the report, from task #1, and costs a call. |

```bash
while true; do
  job_status=$(curl -s "https://agent-server-production-a722.up.railway.app/jobs/$NEXT_FIX_JOB_ID/info" -H "Authorization: Bearer $TRAILCHECK_API_KEY" | jq -r .status)
  [ "$job_status" != "In progress" ] && break
  sleep 60
done
echo "Fix job $NEXT_FIX_JOB_ID: $job_status"
if [ "$job_status" = "Completed" ]; then
  curl -sf "https://agent-server-production-a722.up.railway.app/jobs/$NEXT_FIX_JOB_ID/fix" -H "Authorization: Bearer $TRAILCHECK_API_KEY" -o fix.md
fi
```
