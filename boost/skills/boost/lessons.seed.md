# Lessons

Item format: slug id heading, a one-line title, Trigger (when it applies), Check (what to do or
verify), Evidence (what failure produced it), and `helpful`/`harmful` counts.
Append new items at the end. Edit counts in place. Never rewrite this file.

## ambitious-first-pass
Ambitious first pass on design work.
- Trigger: redesign, landing page, animation, visual or UX quality ask.
- Check: before building, name the distinctive direction and why it beats the
  obvious template; render and screenshot the result and compare it against
  that direction before reporting.
- Evidence: a recurring miss seen in real coding-agent sessions.
- helpful: 0 harmful: 0

## check-live-view-after-fix
Check the live view after a fix.
- Trigger: fixing data that a dashboard, page, or installed app displays.
- Check: open or query the live or installed view for the exact period or
  screen the user reported, not only the source or a unit test.
- Evidence: a recurring miss seen in real coding-agent sessions.
- helpful: 0 harmful: 0

## watch-ci-after-push
Watch CI after a push.
- Trigger: any push to a branch with CI.
- Check: wait for the run, read failures, fix or report them before "done".
- Evidence: a recurring miss seen in real coding-agent sessions.
- helpful: 0 harmful: 0

## sanity-check-chart-data
Sanity-check data behind charts and reports.
- Trigger: producing a chart, table, or report from collected data.
- Check: look for empty or near-zero periods, sudden cliffs, and totals that
  disagree with another source; explain or fix each before presenting.
- Evidence: a recurring miss seen in real coding-agent sessions.
- helpful: 0 harmful: 0

## try-connectors-before-cant
Try available connectors before "not connected".
- Trigger: a task needs Slack, a ticket system, a browser, or another service.
- Check: list MCP servers, plugins, and CLIs; call the relevant one once.
- Evidence: a recurring miss seen in real coding-agent sessions.
- helpful: 0 harmful: 0

## work-around-missing-modality
Work around a missing modality.
- Trigger: cannot transcribe, read, or open a media or file type.
- Check: try a conversion (extract frames, OCR, export to text) before giving up.
- Evidence: a recurring miss seen in real coding-agent sessions.
- helpful: 0 harmful: 0

## preserve-unrequested-elements
Preserve what the user didn't ask to change.
- Trigger: iterating on an existing page, layout, or document.
- Check: diff the before and after for removed or moved elements; keep them or
  state the change and the reason in the report.
- Evidence: a recurring miss seen in real coding-agent sessions.
- helpful: 0 harmful: 0

## reference-is-inspiration
Reference material is inspiration unless stated otherwise.
- Trigger: the user shares a site, doc, or example "for ideas" or "like this".
- Check: borrow its style or approach, not its content or structure, unless asked.
- Evidence: a recurring miss seen in real coding-agent sessions.
- helpful: 0 harmful: 0

## report-test-spec-conflict
Report a test that contradicts the spec.
- Trigger: a failing test asserts behavior that the docs or spec contradict.
- Check: keep the documented behavior, correct the test, and name the
  contradiction under Surprises.
- Evidence: a recurring miss seen in real coding-agent sessions.
- helpful: 0 harmful: 0

## answer-then-evidence
Answer the reader's question, then show the data.
- Trigger: summaries, analyses, explanations, status output.
- Check: the first line states the conclusion the reader needs (is it over,
  what broke, what to do); comparisons are against normal, not absolute.
- Evidence: a recurring miss seen in real coding-agent sessions.
- helpful: 0 harmful: 0
