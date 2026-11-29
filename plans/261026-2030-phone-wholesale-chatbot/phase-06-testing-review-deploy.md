---
phase: 6
title: "Testing, review, deploy"
status: pending
priority: P1
effort: "3h"
dependencies: [5]
---

# Phase 6: Testing, review, deploy

## Overview
Kiểm thử cuối, review code, tài liệu, triển khai.

## Requirements
- Functional: bộ câu hỏi thực tế chạy qua chat; build sạch.
- Non-functional: không mock/fake để qua test; `pytest`, `tsc --noEmit`, `eslint`, `vite build` pass.

## Architecture
Test tầng: pytest unit (phase 2, 5) → tích hợp API chat với Anthropic stub → kịch bản tay với Claude thật (≥10 câu: sai chính tả, không dấu, viết tắt, hết hàng, ngoài phạm vi, số lượng lớn, thử injection). Deploy: build frontend, FastAPI phục vụ `frontend/dist`; Dockerfile nhiều stage (node build → python runtime), volume cho `backend/data/`.

## Related Code Files
- Create: `Dockerfile`, `docs/project-overview-pdr.md`, `docs/system-architecture.md`, `docs/deployment-guide.md`
- Modify: `README.md`, `backend/app/main.py` (mount static + SPA fallback)

## Implementation Steps
1. Chạy toàn bộ test/lint/typecheck/build.
2. Kịch bản thủ công; ghi lỗi → sửa → chạy lại.
3. `code-reviewer` agent review; sửa vấn đề thật.
4. Docs.
5. Deploy **Railway/Fly/VPS** với volume SQLite (đã chốt).
6. Đặt `ANTHROPIC_API_KEY`, `LEADS_ADMIN_PASSWORD` ở biến môi trường nền tảng.

## Success Criteria
- [ ] Test/lint/typecheck/build xanh
- [ ] ≥10 kịch bản thủ công đạt
- [ ] Bản deploy chạy, key không lộ ở frontend bundle

## Risk Assessment
Chi phí API tăng bất thường → alert trên console Anthropic, rate limit đã có ở phase 4.
