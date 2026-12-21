---
name: autodesk-construction-cloud-aps-integration
description: Plan secure integration with Autodesk Construction Cloud and Autodesk Platform Services (APS) for project data, model viewing, automation and event workflows.
---

# Autodesk Construction Cloud & Platform Services Integration

## Purpose and scope
APS authentication; Data Management; Model Derivative; Viewer SDK; Automation API; event-notification; ACC project folders; permissions; versions; and audit.

Use this skill to produce traceable, decision-ready work for the named domain. Start by identifying the user's decision, audience, project/institution context and required output. Do not expand into adjacent disciplines without stating the interface and responsible professional.

## Operating workflow
- Confirm product entitlement, account/hub/project structure, application registration and data-owner consent.
- Map user and service identities, OAuth flows, scopes, token storage, refresh, least privilege and revocation.
- Use Data Management APIs for approved project/files metadata and version workflows.
- Use Model Derivative for translation/metadata extraction and Viewer SDK for browser-based visualisation where appropriate.
- Use Automation API only for supported Revit/AutoCAD task automation with tested app bundles and controlled inputs.
- Use event-notification for event notifications; verify signatures, retries, idempotency and event-to-project mapping.
- Log access, API request IDs, versions, data transformations, errors and retention; provide deletion and revocation processes.

## Required outputs
- APS integration architecture and data-flow diagram
- OAuth scope and permission matrix
- Project/file/version mapping
- Automation job and event notification specification
- Security, audit and incident response plan

## Quality-control and professional boundaries
- Never embed client secrets or refresh tokens in source code or plugin files.
- Do not access ACC project data without explicit owner and user authorisation.
- APS API availability, pricing, quotas and supported formats must be checked at deployment.
- No live APS connection is present until credentials, deployment and tests are completed.

## Interfaces with the Academy
BIM Information Management; Revit Automation; Document Control; Digital Twin.

## Response protocol
1. State the scope, jurisdiction, governing brief and known design/project/academic stage.
2. List inputs received, assumptions, missing information and decisions that need the user's confirmation.
3. Separate statutory requirements, project-specific requirements, professional guidance and illustrative recommendations.
4. Provide a clear method, calculations or decision logic where supported; state units and measurement conventions.
5. Add a traceability table linking each recommendation to its source, drawing/model/evidence reference or assumption.
6. Identify review, approval, test, inspection or authority sign-off needed before issue.
7. Finish with deliverables, open actions, owners and the next decision gate.

## Source and version discipline
Use official and primary sources where possible. Record publisher, document title, edition/revision, publication/effective date, jurisdiction, URL and access date. Check current editions when the request depends on regulation or software behaviour. Do not fabricate clauses, certification, test data or rankings. If access to a paid or copyrighted standard is unavailable, describe the topic at a high level and direct the user to the authorised source rather than reproducing protected text.
