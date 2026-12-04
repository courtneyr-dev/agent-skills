---
name: design-workflow
description: Route interface design, design critique, missing states, editorial illustration, visual learning, or design-system work through the project's design rules and verify the resulting artifact.
---

# Design workflow

1. Resolve the project, audience, task, and owner. Find the project's existing design specification, approved assets, technical constraints, and review or release gates. Pin the artifact and specification version. Ask the owner to resolve conflicting authoritative rules.
2. Choose the smallest route in [specialist routing](references/routing.md). For specialized work, open only the matching section of the [pinned design methods](references/qualified-methods.md). Record the desired result, required states and variants, evidence to collect, and who can accept the work. Use existing project fixtures and test commands when available.
3. Produce the artifact in the authorized environment. For exploration, compare directions against the same criteria. For interface work, derive states from operations, roles, data, and dependencies. Use `state-inventory` when available and check its proposed states against the product’s behavior. For an illustration series, use the approved character references and text, and inspect all panels in order.
4. Ask a separate reviewer to inspect the actual revision and captures when the project requires independent review. Record objective defects, accessibility failures, brand violations, contextual critique, and preferences with evidence and acceptance criteria. Keep preferences advisory unless the project adopts them. Bind a finding to a viewport, state, panel, page, or component and name the expected behavior.
5. Fix acceptance failures within the agreed revision budget. Default to two revision rounds for an open-ended design. Escalate unresolvable conflicts to the owner. Report review evidence and pending human checks. The existing project owner controls acceptance and the existing dispatcher controls delivery.

## Review evidence

For a raw JSON response, emit just the JSON value so a parser can read it directly.

For a write whose outcome is unknown, keep status copy uncertain until the service confirms the result. Before an automatic or manual resend, verify that the previous attempt made no change or that the service guarantees safe replay for that exact operation.

Given a directory of local artifacts, run `python3 scripts/check_review.py <receipt.json>` from this skill with Python 3.9 or newer. Use [the sample](fixtures/covered.json) for the receipt shape. The checker tests state coverage, capture path availability, and different producer and reviewer identifiers. Check the identities and artifact revision through the project owner. Inspect the captures and verify keyboard, screen reader, reflow, contrast, and reduced-motion results as applicable. Use [WCAG 2.2](https://www.w3.org/TR/WCAG22/) for criterion references.
