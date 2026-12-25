# Day 5 — Kế hoạch bán Dream cho GSM (Xanh SM) kèm mẫu chạy thật

Tài liệu công khai trả lời đề bài **Vita Dream Challenge Day 5**: bán Dream cho GSM, giúp đội GSM quay lại dùng hằng tuần và mở rộng sang 34 tỉnh thành cùng thị trường quốc tế.

## Nội dung trong kho mã
- `index.html`, `styles.css`, `app.js`: trang tài liệu kiểu Notion kèm bộ tính thử chi phí theo số tỉnh thành.
- `data/gsm-report.json`: dữ liệu thật từ 4 mẫu chạy trên Dream (`G01–G04`) và 3 ảnh nhân bản địa phương (`0` credit).
- `assets/`: ảnh mẫu đã nén gọn nhẹ.
- `starter-kit/`:
  - `gsm-brand-starter.md`: bộ cài đặt nhận diện Xanh SM / Green SM rút gọn.
  - `gsm-guardrails.json`: quy tắc kiểm tra màu, vùng bị nút che và câu từ cấm.
  - `gsm_check.py`: mã nguồn Python kiểm tra 4 mẫu và nhân bản 3 thành phố `0` credit (chỉ đọc `BLUE_API_KEY` từ biến môi trường).
