# Bộ khởi tạo thương hiệu GSM (Xanh SM / Green SM)

Tệp mẫu dùng để cài đặt nhanh vào không gian làm việc trên Dream trước khi chạy thử 14 ngày với đội chiến dịch của GSM.

## 1. Nhận diện cốt lõi
- **Màu chủ đạo:** Xanh lục lam `#00D2C4` (nhận diện xe điện Xanh SM / Green SM).
- **Màu nền phụ:** Trắng `#FFFFFF`.
- **Màu chữ trên nền sáng:** Xanh đậm `#0A2A2E`.
- **Màu nền cấm:** Đỏ rực, vàng chói toàn khung, hiệu ứng đồng tiền / tờ tiền bay.

## 2. Giọng văn & cam kết nội dung
- Ngắn gọn, rõ mức ưu đãi, ghi rõ điều kiện áp dụng (tối đa bao nhiêu tiền, hạn dùng, mã giảm giá).
- **Không được viết:** cam kết thu nhập cố định phi thực tế (như `cam kết thu nhập 100 triệu/tháng`, `vào là nhận`, `làm giàu nhanh`).
- Dùng thông điệp thực tế cho tuyển dụng: `Thu nhập ổn định`, `Lịch chạy linh hoạt`, `Phúc lợi đầy đủ`.

## 3. Biến số dùng để nhân bản đa tỉnh thành (0 credit)
- `city`: tên tỉnh/thành (`Hà Nội`, `TP. Hồ Chí Minh`, `Đà Nẵng`...)
- `airport_or_zone`: điểm đón / tuyến trọng điểm (`Sân bay Nội Bài`, `Sân bay Tân Sơn Nhất`...)
- `discount_label`: mức giảm (`GIẢM 25%`, `GIẢM 20%`, `GIẢM 30%`...)
- `promo_code`: mã khuyến mãi theo vùng (`XANHHN25`, `XANHHCM20`, `XANHDN30`...)
- `disclaimer_text`: dòng ghi chú AI **phải khớp ngôn ngữ thị trường**:
  - Việt Nam (`vi`): `(*) Hình ảnh minh họa được tạo bởi AI.`
  - Indonesia / Philippines / Quốc tế (`en`): `(*) AI-generated illustration.`
  - Indonesia (`id`): `(*) Ilustrasi dibuat oleh AI.`
  - Lào (`lo`): ghi chú tiếng Lào tương ứng trước khi phát hành.
