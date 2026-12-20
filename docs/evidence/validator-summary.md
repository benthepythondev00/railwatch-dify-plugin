## Local DIFYPKG Validation Summary

- Report directory: /home/paseo/.t3/worktrees/railwatch/ie-f4a5eb4f9c-railwatch-393ee0fa8c65abc8/.jobtmp/val-railwatch
- Blocking failures: 0
- Warning categories: 3
- Environment/check execution failures: 0

| Check | Type | Status | Findings |
|---|---|---|---|
| `package_contents` | blocking | PASS | No findings. |
| `package_secrets` | blocking | PASS | No findings. |
| `package_binaries` | blocking | PASS | No findings. |
| `manifest_metadata` | blocking | PASS | No findings. |
| `readme_metadata` | blocking | PASS | No findings. |
| `package_dependencies` | blocking | PASS | No findings. |
| `python_compile` | blocking | PASS | No findings. |
| `python_safety` | warning | PASS | No findings. |
| `prohibited_financial_activity` | warning | PASS | No findings. |
| `access_domains` | warning | PASS | detected 1 outbound domain(s) by static scan: |
| `dependency_vulnerabilities` | warning | PASS | dependency source: requirements.txt (1 pinned, 0 unpinned) |
| `sensitive_capabilities` | blocking | PASS | sensitive capability signals detected; reviewer should verify PR disclosure: |

### Skipped checks
- PR title/body language and template checks require GitHub PR metadata
- Marketplace duplicate-version check requires Marketplace/PR workflow context
- plugin install and upload-package tests are not run by this local validator

### Warnings for review
- access_domains:
  - detected 1 outbound domain(s) by static scan:
  -   alerts.listingrail.com [domain] (tools/railwatch_client.py:9)
  - 2 of 2 outbound call site(s) build their address at runtime; those hosts cannot be extracted statically
- dependency_vulnerabilities:
  - dependency source: requirements.txt (1 pinned, 0 unpinned)
  - no known vulnerabilities in the pinned dependency set
- sensitive_capabilities:
  - sensitive capability signals detected; reviewer should verify PR disclosure:
  - arbitrary network requests: tools/railwatch_client.py:82: with request.urlopen(req, timeout=REQUEST_TIMEOUT_SECONDS) as response:
