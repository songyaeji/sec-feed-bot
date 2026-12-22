---
slug: gemini-cli-supply-chain-attack
first_seen: 2026-12-21
tags: [공급망공격, 오픈소스, CI/CD침해, 이머지, API키유출, 국제]
cves: []
---

**Gemini CLI**, **Genesis**, **tRPC** 등 다수의 오픈소스 프로젝트가 머지되지 않은 Pull Request(PR)를 통한 공급망 공격 대상이 됨. 공격자들은 이머지되지 않은 PR에 악성코드를 삽입하여 빌드 과정에서 코드를 실행시켰고, Gemini CLI의 테스트 작업에서 사용하는 API 키가 암호화된 파일 형태로 외부에 노출됨.

## 타임라인

- 2026-12-21 [The Hacker News](https://thehackernews.com/2026/12/attackers-run-malicious-code-in-gemini.html) — Gemini CLI 등 여러 오픈소스 프로젝트 빌드에 악성코드 삽입, API 키 유출 확인

## 관련
