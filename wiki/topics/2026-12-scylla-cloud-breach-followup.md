---
slug: scylla-cloud-breach-followup
first_seen: 2026-12-23
tags: [클라우드보안, 자격증명유출, 데이터베이스, 재침해, 인시던트대응]
cves: []
---

Scylla Cloud 클라우드 데이터베이스 서비스가 초기 침해 후 1주일 만에 **삭제된 자격증명으로 재침입당했다**. 공격자가 Jenkins 빌드 서버에서 탈취한 인증토큰을 사용했으나, 해당 토큰을 발급한 서비스들이 여전히 이를 유효한 것으로 인정함으로써 보안관리 사각지대가 노출됐다.

## 타임라인

- 2026-12-23 [The Hacker News](https://thehackernews.com/2026/12/scylla-attacker-got-back-in-using.html) — Scylla Cloud 토요일 재침입, 삭제된 자격증명 여전히 유효, Jenkins 도용 토큰으로 접근, NebuSec 사건 대응팀 조사

## 관련
