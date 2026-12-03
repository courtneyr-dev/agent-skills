# Specialist routing

Use one entry point and load the applicable role and project sources. In a fleet workload, resolve the named fleet and workload first. Its coordinator assigns roles and records the handoff. The existing dispatcher owns execution and the named acceptance owner decides on the artifact.

| Assignment | Inputs and work | Output and review |
|---|---|---|
| Design lead and design operations | Resolve scope, owner, evidence, constraints, and time budget. Use for system changes and multi-artifact requests. | Brief, decisions, owners, and review budget. Escalate scope, brand, funding, or delivery decisions to the project owner. |
| Research, service design, and content design | Read real user tasks, roles, access needs, and evidence. Separate observations from hypotheses. Map journeys, consequences, and recovery copy. | Evidence-linked task and state inventory. Escalate missing evidence to the research owner. |
| Product, interaction, and information design | Use the state inventory and project specification. Compare concepts for a common task at supported breakpoints and data densities. | Flow, layout, state and interaction specification with named acceptance criteria. Escalate conflicts to the design lead. |
| Design-system and frontend engineering | Inspect the component registry, token sources, and production constraints. Use existing components and record exceptions. | Implementation and reproducible captures with revision and environment. Escalate incompatible changes to the component owner. |
| Art direction and editorial production | Resolve approved references, composition, representation, exact lettering, and delivery size. Preserve character and device continuity. | Brief, editable source or production artifact, panel sequence, and focused revision record. Escalate identity changes to the brand owner. |
| Data visualization and design education | Identify the claim or learning objective, audience, and source data. Use an accessible chart or editable diagram with a text equivalent. | Artifact with source, units or labels, and equivalent explanation. Escalate data or instructional assumptions to the subject owner. |
| Independent design and accessibility review | Inspect candidate, acceptance criteria, project specification, and required states. Use reproducible checks and human testing where needed. | Findings with evidence, criterion, severity and next action. Report unchecked behavior and route acceptance to its owner. |

## Choose the scope of the workflow

| Task | Stages to run | Evidence to hand off |
|---|---|---|
| Quick refinement with a settled brief | Confirm scope and the affected design rule. Make the change, verify the affected state, and record the decision. | Before and after evidence with the tested state and revision. Apply the project’s review rule. |
| Routine implementation | Intake, brief, requirements and brand constraints, specification, implementation, verification, remediation, and owner acceptance. Reuse the project’s research and design system. | Current component or content source, named state and viewport checks, and unresolved findings. |
| Complex work with unresolved decisions | Capture evidence and use Wayfinder to track the decisions that block a spec. Hand the accepted spec to the project’s delivery workflow. | Decision links, versioned spec, verification criteria, and limits. |
| Creative exploration | Establish intent and criteria, explore distinct directions, compare each against the same task, and prototype the chosen direction. | Reviewed alternatives, reason for selection, and the approved brief. If selection authority is missing, ask the project owner to name it before implementation. |
| High-risk or unfamiliar interaction | Include research, recovery and access states, independent critique, accessibility and usability evaluation, and actual artifact verification. Track revisions to the tested artifact. | Evidence tied to the current revision, open human checks, and the owner’s decision. Stop at missing authority, unresolved risk, or the agreed revision limit. |

Attach the decision and evidence to the existing project record. Use the project’s regression or design-debt tracker after delivery. Carry observed gaps into the next fixture or retrospective.

## Use the existing delivery handoff

- Apply pstack’s practice of testing the smallest useful change before expanding it. Keep the observed result in the project’s decision record.
- Use Wayfinder for multi-session decisions. Move the accepted requirement into the project’s versioned specification before assigning implementation.
- When factory-rig owns delivery, hand it the accepted specification and verification criteria. Its dispatcher assigns the work. Noodle executes under that dispatcher where selected.
- When T3 owns the work item, use the existing thread or delegated task for the handoff. Send the scope, candidate revision, evidence to verify, and stop condition. Record acceptance with the named owner.

## Design in existing fleet workloads

Resolve the profile and workload through Company Fleets. Use the roles and skills returned for that combination. If the resolver refuses it, ask the coordinator which authorized workload owns the request. When a workload needs design review beyond its attached skills, the coordinator can request a scoped Design Workflow review and name its reviewer and acceptance owner.

| Design task | Example profile and workload | Existing assignment |
|---|---|---|
| Design-system review | `agency` and `agency.workload.brand-and-design-system` | The engagement director coordinates. The UX/UI designer receives Design Workflow. |
| Service catalogue or early product design | `enterprise` and `hosting.workload.service-catalogue`, or `product` and `product.workload.discovery` | The hosting service designer maps customer and support needs. The product UX and content designer works from discovery evidence. |
| Accessibility, localization, or rebrand review | `enterprise` and `consultancies.workload.accessibility-engagement`, or `agency` and `consultancies.workload.localization` or `consultancies.workload.rebrand` | The practice coordinator routes work to the named auditor, localization reviewer, or rebrand designer. Keep independent review and human locale review where the workload requires them. |
| Editable worked example or accessible lesson | `devrel` and `devrel.workload.docs-and-workshop`, or `devrel` and `instructional-design.workload.course-build` | The developer educator prepares the workshop material. The accessible media designer works within the course build. Give diagrams a text equivalent and verify the rendered version. |

## Project routing examples

- For an offline application, trace first visit without a cached shell, connection loss during work, recovery, and duplicate-submission handling through the established application fixture.
- For a data dashboard, compare mobile and desktop task completion, clear-filter focus, keyboard navigation, and empty, loading, error, and dense data states. Give charts accessible names and text or table equivalents.
- For a WordPress admin screen, check existing WordPress components, keyboard operation, role permissions, localization, and copy describing data or syndication behavior.
- For a website or editorial asset, read the project's visual language before selecting tokens, typography, imagery, or motion. Keep approved narrative and character references attached to the brief.
- For knowledge visuals and developer education, pick editable sources such as Mermaid, Excalidraw, or JSON Canvas and include the text equivalent and source links.

## Evidence and maintenance

At upstream or model change, rerun the same fixture with the same criteria and record the candidate revision, client, model, effort, sample, and cost where measured. Keep source-only, discovered, invoked, and outcome-verified states distinct. Route recurring lessons through the existing skill retrospective and maintain project design rules with their owner.
