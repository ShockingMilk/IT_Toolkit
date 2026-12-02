# IT Recovery Environment — Integration Contract

**Contract version:** 1.0.0  
**Status:** Draft  
**Owner:** IT Recovery Environment  
**Consumer:** One-Click IT Toolkit

## 1. Purpose

This document defines the interface between the IT Recovery Environment and One-Click IT Toolkit.

The projects remain independent. The Recovery Environment provides the bootable recovery platform, hardware preparation, storage management, user interface, and orchestration.

The Toolkit provides system detection, diagnostic modules, portable runtime management, reporting, and execution auditing.

Communication occurs through a process-based interface using configuration and result files.

Neither project should require the other to function in its normal standalone environment.

## 2. Design principles

The integration must follow these principles:

- Offline-first operation. No Internet connection is required at runtime.
- Independent repositories and release cycles.
- Explicit contract versioning.
- Portable paths supplied by the Recovery Environment.
- Persistent reports and session information.
- Read-only diagnostic operation by default.
- No automatic system repairs or destructive operations.
- Explicit approval for system-changing operations.
- Consistent behavior across supported recovery platforms.
- Clear errors and useful diagnostic logging.

## 3. Responsibilities

### 3.1 Recovery Environment

The Recovery Environment is responsible for:

- Booting and preparing the recovery platform.
- Initializing supported hardware.
- Detecting and validating shared storage.
- Creating diagnostic sessions.
- Generating session configuration files.
- Launching the Toolkit.
- Monitoring Toolkit execution.
- Collecting execution status and presenting results.
- Preserving session information and reports.

### 3.2 One-Click IT Toolkit

The Toolkit is responsible for:

- Validating supplied configuration.
- Detecting the current operating environment.
- Running supported diagnostic modules.
- Managing explicitly selected portable runtimes.
- Generating diagnostic reports.
- Recording execution audit information.
- Returning a documented exit status.

The Toolkit must not assume that its application directory is writable.

## 4. Integration method

The Recovery Environment launches the Toolkit as a separate operating-system process.

Configuration and results are exchanged through files stored on shared storage.

The integration must not require:

- A network connection between projects.
- A continuously running background service.
- A database shared between projects.
- Direct imports of Recovery Environment code into the Toolkit.

The exact executable entry point and launch arguments will be defined when the Toolkit launcher integration is implemented.

## 5. Contract versioning

The contract uses semantic versioning:

`MAJOR.MINOR.PATCH`

- **MAJOR:** Incompatible changes to the contract.
- **MINOR:** Backward-compatible additions.
- **PATCH:** Clarifications and corrections that do not change compatibility.

The Recovery Environment owns the authoritative specification.

The Toolkit must explicitly declare the contract versions it supports.

An unsupported major version must result in a configuration or compatibility error. Unknown required fields must not be silently ignored.

## 6. Session configuration

Each Toolkit execution receives a session configuration file.

The configuration identifies:

- Contract version.
- Unique session ID.
- Recovery platform and version.
- Toolkit application location.
- Configuration location.
- Writable session location.
- Report location.
- Execution mode.
- Whether system-changing operations are permitted.

Example:

    {
      "contract_version": "1.0.0",
      "session_id": "generated-session-id",
      "environment": {
        "platform": "linux_live",
        "version": "0.1.0"
      },
      "paths": {
        "toolkit_root": "/shared/toolkit/application",
        "configuration_root": "/shared/toolkit/configuration",
        "session_root": "/shared/sessions/generated-session-id",
        "report_root": "/shared/reports"
      },
      "execution": {
        "mode": "diagnostic",
        "allow_system_changes": false
      }
    }

The example paths are illustrative. Actual paths must be supplied by the Recovery Environment.

### 6.1 Supported environment identifiers

Initial identifiers:

- `linux_live`
- `windows_pe`

Additional environments may be introduced through compatible contract changes.

### 6.2 Execution modes

Initial execution mode:

- `diagnostic`

Additional modes must be explicitly documented before implementation.

## 7. Storage and path requirements

The Recovery Environment must validate shared storage before launching the Toolkit.

Required locations:

| Location | Purpose |
| --- | --- |
| `toolkit_root` | Toolkit application files |
| `configuration_root` | Toolkit configuration |
| `session_root` | Current session input, output, and logs |
| `report_root` | Persistent diagnostic reports |

The Toolkit must treat application files as potentially read-only.

All generated session information, reports, runtime staging data, and audit records must use configured writable locations.

The Toolkit must not assume that the recovery USB is mounted at a fixed drive letter or mount point.

## 8. Session directory structure

Each session has its own directory:

    sessions/
    └── <session-id>/
        ├── session.json
        ├── input/
        ├── output/
        └── logs/

The session ID must be unique.

A session must not overwrite another session's files.

The Recovery Environment is responsible for creating the session directory before launching the Toolkit.

## 9. Execution lifecycle

The expected lifecycle is:

1. Recovery Environment boots.
2. Shared storage is located and validated.
3. A unique session is created.
4. Session configuration is generated.
5. Toolkit application and required runtime availability are checked.
6. Toolkit is launched as a separate process.
7. Toolkit validates its configuration.
8. Toolkit performs the requested diagnostic operations.
9. Toolkit writes reports and an execution result.
10. Toolkit exits with a documented exit code.
11. Recovery Environment reads the result and presents the outcome.
12. Session data is retained for later review.

If a required step fails, the Recovery Environment must record the failure and provide a useful explanation.

## 10. Result format

The Toolkit must generate a machine-readable execution summary.

Initial result example:

    {
      "contract_version": "1.0.0",
      "session_id": "generated-session-id",
      "status": "completed",
      "exit_code": 0,
      "started_at": "2026-11-26T14:00:00Z",
      "completed_at": "2026-11-26T14:05:00Z",
      "reports": [
        {
          "type": "json",
          "path": "/shared/reports/example-report.json"
        },
        {
          "type": "markdown",
          "path": "/shared/reports/example-report.md"
        }
      ],
      "message": "Diagnostics completed successfully."
    }

The example timestamps and report paths are illustrative.

The Recovery Environment must validate the session ID and contract version in the result before associating it with a session.

Report paths must be validated before files are opened. The launcher must not trust arbitrary paths supplied by a result file.

## 11. Exit codes

Initial exit code definitions:

| Code | Meaning |
| ---: | --- |
| 0 | Completed successfully |
| 1 | General execution failure |
| 2 | Invalid configuration or unsupported contract |
| 3 | Required storage or path unavailable |
| 4 | Required runtime unavailable |
| 5 | Execution cancelled |

The result file and process exit code must agree.

If the Toolkit terminates before producing a result file, the Recovery Environment must report an incomplete execution rather than assuming success.

## 12. Safety and security

The integration must follow these restrictions:

- Diagnostic execution is read-only by default.
- System-changing actions require explicit authorization.
- Destructive disk operations are not part of the default workflow.
- Application files and configuration must be validated before execution.
- Session-specific output must remain within approved storage locations.
- Untrusted configuration must not be executed as code.
- Secrets must not be written into ordinary diagnostic reports.
- Runtime executables must pass the Toolkit's existing verification requirements.
- Interrupted sessions must remain identifiable and must not be silently treated as successful.

## 13. Failure handling

The Recovery Environment must handle:

- Missing shared storage.
- Read-only or insufficient storage.
- Missing Toolkit application files.
- Unsupported contract versions.
- Invalid configuration.
- Missing required runtimes.
- Toolkit process failure.
- Missing or invalid result files.
- Interrupted execution.

Errors must be recorded in the session logs whenever writable storage is available.

A failure in one session must not corrupt other sessions or the Toolkit installation.

## 14. Compatibility and standalone operation

The Toolkit must remain usable outside the Recovery Environment.

When no externally supplied path configuration is provided, existing standalone defaults must continue to work.

The Recovery Environment must not become a required dependency of the Toolkit.

The Toolkit must not become responsible for bootloader configuration, recovery image creation, or recovery hardware initialization.

## 15. Future extensions

Potential future additions include:

- Additional recovery operating systems.
- GUI-based recovery interface.
- Additional execution modes.
- Structured diagnostic progress events.
- More detailed hardware and environment metadata.
- Signed configuration and result manifests.
- Additional report formats.

Extensions must preserve the independent responsibilities of both projects.

## 16. Acceptance criteria

Contract version 1.0.0 is ready for implementation when:

- Both projects can operate independently.
- A session configuration can be generated and validated.
- The Toolkit can be launched as a separate process.
- The Toolkit can use externally supplied writable paths.
- Reports and session results can be written to shared storage.
- The Recovery Environment can interpret the Toolkit's exit code and result file.
- Invalid configuration and unsupported versions fail safely.
- The integration works without Internet access.
- Existing standalone Toolkit behavior remains intact.
