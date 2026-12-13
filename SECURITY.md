# Security / 安全说明

## Current status

This repository contains development candidate builds and source archives. No production security audit or supported-version guarantee is claimed.

## Reporting a vulnerability

Do not post exploit details, passwords, access tokens, or private data in public issues. If GitHub private vulnerability reporting is enabled, use the Security tab to submit a report. Otherwise open a minimal issue requesting a private reporting channel without revealing sensitive details, and wait for maintainer instructions.

Include the affected version, impact, reproduction steps in a safe test environment, and a proposed mitigation if available. Do not test against systems without authorization.

## Safe evaluation

- Verify downloaded artifacts against `releases/SHA256SUMS.txt`; checksums alone do not prove an artifact is safe.
- Use non-sensitive sample data and an isolated test environment.
- Review dependencies and configuration before running or exposing any server.
- Never commit API keys, passwords, signing keys or personal learning data.

## 中文说明

请勿在公开 Issue 中披露漏洞利用细节、密钥或个人信息。优先使用 GitHub 私密漏洞报告（如果已启用）。当前版本尚未通过独立安全审计，建议在隔离环境内使用测试数据。
