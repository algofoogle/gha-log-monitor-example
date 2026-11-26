# LibreLane progress demo

This standalone GitHub Actions demo runs a mock hardener and a background log
watcher in the same job. Both steps have their own logs.

1. Extract the ZIP and push the contents of this directory, including
   `.github/`, to the default branch of a GitHub repository.
2. Open **Actions → LibreLane progress demo → Run workflow**. Leave **quick**
   unchecked for the two-hour run, or check it for a three-minute preview.
3. Open the **harden** job. Expand **LibreLane live progress** for the
   two-minute snapshots and **Mock LibreLane hardening** for the raw output.
   In quick mode, the watcher reports every three seconds.
4. After the run, download **mock-librelane-logs** from the run's artifacts.

| Record | Normal cadence | Console | Files |
| --- | --- | --- | --- |
| Status OK | 2 seconds | stdout | flow.log |
| Status Warning | 63 seconds | stderr | flow.log, warning.log |
| Status ERROR | 125 seconds | stderr | flow.log, error.log |

Each status starts at counter 1 on its first interval and uses its own counter.
The two-hour run emits 3,600 OK records, 114 warnings and 57 errors. The errors
are simulated diagnostics and the process exits successfully. The numbered
stage directories are simulated, too. The files model LibreLane's separate
warning and error logs. The stdout/stderr split is a demo convention.

The watcher reads the shared run directory. Each update includes elapsed time,
the latest stage directory, total and new flow lines, warning and error counts,
time since the last log entry, the latest warning and error, and up to ten new
flow lines. GitHub cancels the watcher once the mock hardener returns, so the
final log artifact can include lines that arrived after the last heartbeat.

To adapt this to Tiny Tapeout, keep the upstream Build GDS step between the
watcher and its cancellation. Point the watcher at the real LibreLane run
directory and adapt timestamp parsing to the actual log format. The scripts
in this demo use an explicit run directory and ISO 8601 timestamps.

[GitHub Actions background steps](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_idstepsbackground)
