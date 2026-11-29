---
phase: 5
title: "Leads + chat history"
status: pending
priority: P2
effort: "2h"
dependencies: [3, 4]
---

# Phase 5: Leads + chat history

## Overview
Thu thập thông tin khách (tên + SĐT), lưu hội thoại, trang `/leads` cho cửa hàng xem.

## Requirements
- Functional: tool `save_lead` khi khách muốn báo giá/đặt hàng; form "Để lại SĐT" trên UI; lưu messages theo `session_id` (uuid trong localStorage); trang `/leads` liệt kê lead.
- Non-functional: validate SĐT Việt Nam (10 số đầu 0, hoặc +84); không log SĐT; `GET /api/leads` bảo vệ HTTP Basic với `LEADS_ADMIN_PASSWORD` (so sánh `secrets.compare_digest`); chỉ lưu tối thiểu cần thiết.

## Architecture
`leads_repository.py`, `messages_repository.py` dùng chung kết nối. `POST /api/leads` cho form và tool `save_lead` dùng chung một hàm (DRY). Frontend `/leads` hỏi mật khẩu, gửi Basic header, không lưu mật khẩu ngoài state.

## Related Code Files
- Create: `backend/app/leads/{__init__,repository,phone_validator}.py`, `backend/app/chat/messages_repository.py`, `backend/app/routes_leads.py`, `frontend/src/components/chat/lead-form.tsx`, `frontend/src/pages/leads-page.tsx`, tests

## Implementation Steps
1. Validator + repository + test.
2. API (POST công khai có rate limit, GET có Basic auth) + form UI + trang `/leads`.
3. Thêm tool `save_lead`.
4. Ghi messages mỗi lượt.

## Success Criteria
- [ ] SĐT sai bị từ chối với thông báo tiếng Việt
- [ ] Lead xuất hiện trong `/leads` sau khi nhập đúng mật khẩu; sai mật khẩu → 401
- [ ] Hội thoại lưu đầy đủ theo session

## Risk Assessment
Spam form → dùng chung rate limiter. Dữ liệu cá nhân → README ghi chú bảo vệ file DB.
