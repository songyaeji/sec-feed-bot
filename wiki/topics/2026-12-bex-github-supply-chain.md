---
slug: bex-github-supply-chain
first_seen: 2026-12-15
tags: [공급망공격, GitHubActions, DevSecOps, 비밀정보유출]
cves: []
---

오픈소스 프로젝트 **bex-co/bex** GitHub 저장소가 소프트웨어 공급망 공격을 받았다. 공격자가 CI/CD 파이프라인의 4개 스크립트에 자격증명 수집 훅(hook)을 심었고, 로그 필터링 기능을 패치해 필터를 우회함으로써 **GitHub Actions** 빌드 로그를 통해 프로덕션 비밀정보를 공개적으로 유출시켰다.

## 타임라인

- 2026-12-15 [The Hacker News](https://thehackernews.com/2026/12/bex-supply-chain-attack-dumps.html) — bex 저장소 공급망 공격, CI/CD 조작, GitHub Actions 로그 필터 우회, 프로덕션 비밀정보 유출

## 관련

[[2026-12-ai-stealer-supply-chain]]
[[2026-12-zotero-mcp-supply-chain]]
