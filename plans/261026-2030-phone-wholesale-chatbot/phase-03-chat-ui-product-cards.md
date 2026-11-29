---
phase: 3
title: "Chat UI + product cards (React)"
status: pending
priority: P1
effort: "3h"
dependencies: [2]
---

# Phase 3: Chat UI + product cards

## Overview
Giao diện chat tiếng Việt (React + Vite + TS + Tailwind), responsive, hiện thẻ sản phẩm. Chạy với mock stream của backend trước khi có Claude.

## Requirements
- Functional: danh sách tin nhắn, ô nhập (Enter gửi), streaming, thẻ SP (ảnh, tên, RAM/ROM, giá lẻ, bậc giá sỉ, tồn kho), câu hỏi gợi ý, trạng thái loading/lỗi/thử lại.
- Non-functional: mobile-first; aria-live cho tin mới; render text LLM như text thuần (không `dangerouslySetInnerHTML`).

## Architecture
State `messages[]` mỗi tin có `text` + `products[]`. `POST /api/chat` trả SSE: event `text` (delta), `products` (mảng thẻ), `done`, `error`. Client đọc bằng `fetch` + `ReadableStream` (POST nên không dùng EventSource). Kiểu dữ liệu giao thức ở `frontend/src/lib/chat-stream-protocol.ts`; bản Python tương ứng ở `backend/app/chat/stream_protocol.py`. Vite proxy `/api` → `http://localhost:8000`.

## Related Code Files
- Create: `frontend/src/components/chat/{chat-window,message-bubble,product-card,chat-input}.tsx`, `frontend/src/hooks/use-chat-stream.ts`, `frontend/src/lib/chat-stream-protocol.ts`, `backend/app/chat/{__init__,stream_protocol}.py`, `backend/app/routes_chat.py` (mock tạm)
- Modify: `frontend/src/App.tsx`, `frontend/vite.config.ts`

## Implementation Steps
1. Protocol types hai phía.
2. Hook `useChatStream` parse SSE (tách theo `\n\n`).
3. Components + Tailwind.
4. Mock route stream giả để duyệt UI.

## Success Criteria
- [ ] Gửi tin → thấy stream + thẻ SP mock
- [ ] Hiển thị tốt ở 375px và desktop
- [ ] Lỗi mạng hiện thông báo, thử lại được

## Risk Assessment
Proxy buffer SSE → header `Cache-Control: no-cache`, `X-Accel-Buffering: no`. Parser phải xử lý chunk cắt giữa event.
