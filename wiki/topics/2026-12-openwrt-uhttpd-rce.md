---
slug: openwrt-uhttpd-rce
first_seen: 2026-12-22
tags: [OpenWrt, uhttpd, RCE, 라우터보안, 13년전제로데이]
cves: []
---

**OpenWrt** 프로젝트가 라우터 웹 인터페이스의 13년 된 원격코드실행 취약점을 패치했다. 웹 서버 **uhttpd**의 임계점 결함으로, LuCI 브라우저 인터페이스에 웹 접근이 가능한 공격자는 인증 없이 루트 권한으로 명령을 실행할 수 있다. 25.12.7 버전으로의 긴급 업그레이드가 권장된다.

## 타임라인

- 2026-12-22 [The Hacker News](https://thehackernews.com/2026/12/openwrt-patches-13-year-old-router-web.html) — OpenWrt 25.12.7, 13년 된 uhttpd 웹 인터페이스 RCE 임계점 패치, 인증 우회로 루트 명령 실행 가능

## 관련
