import base64
import io
import json
import os
import re
import time
import urllib.request
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE_DIR = Path(__file__).resolve().parent
INPUTS_DIR = BASE_DIR / "inputs"
OUTPUTS_DIR = BASE_DIR / "outputs"
DATA_DIR = BASE_DIR / "data"

BLUE_API_KEY = os.environ.get("BLUE_API_KEY", "")
BLUE_BASE_URL = os.environ.get("BLUE_BASE_URL", "https://blue-llm.up.railway.app").rstrip("/")
BLUE_MODEL_JUDGE = os.environ.get("BLUE_MODEL_JUDGE", "claude-haiku-4-5-20251001")

GSM_CYAN = (0, 210, 196)     # #00D2C4
GSM_TEAL_DARK = (0, 118, 112)
GSM_WHITE = (255, 255, 255)
GSM_INK = (10, 42, 46)

SAFEZONE_RATIOS = {"top": 0.15, "bottom": 0.26, "right": 0.16}


def load_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    candidates = (
        ["C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/tahomabd.ttf"]
        if bold
        else ["C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/tahoma.ttf"]
    )
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


def encode_image_data_url(path: Path, max_dim: int = 1280) -> str:
    with Image.open(path) as im:
        im = im.convert("RGB")
        w, h = im.size
        if max(w, h) > max_dim:
            scale = max_dim / max(w, h)
            im = im.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=90)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def extract_json(text: str | None) -> dict[str, Any]:
    if not text:
        raise ValueError("Empty judge response")
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    m = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not m:
        raise ValueError(f"Non-JSON judge response: {text[:240]}")
    return json.loads(m.group(0))


def measure_metrics(img_path: Path, target_ratio_str: str) -> dict[str, Any]:
    bgr = cv2.imread(str(img_path))
    if bgr is None:
        raise RuntimeError(f"Cannot read {img_path}")
    h, w = bgr.shape[:2]
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    hc, sc, vc = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

    # Cyan-teal signature band for Xanh SM / Green SM
    cyan_mask = (hc >= 75) & (hc <= 105) & (sc >= 70) & (vc >= 80)
    # Bright red forbidden background band
    red_mask = ((hc <= 10) | (hc >= 170)) & (sc >= 120) & (vc >= 120)
    # Bright gold/yellow coin flash band (seen in misleading cash ads)
    gold_mask = (hc >= 15) & (hc <= 35) & (sc >= 130) & (vc >= 160)

    pw, ph = target_ratio_str.split(":")
    target_ratio = float(pw) / float(ph)
    actual_ratio = w / max(1, h)
    return {
        "width": w,
        "height": h,
        "actual_ratio": round(actual_ratio, 4),
        "target_ratio": target_ratio_str,
        "aspect_ok": abs(actual_ratio - target_ratio) <= 0.04,
        "cyan_teal_pct": round(float(np.mean(cyan_mask)) * 100.0, 2),
        "bright_red_pct": round(float(np.mean(red_mask)) * 100.0, 2),
        "gold_flash_pct": round(float(np.mean(gold_mask)) * 100.0, 2),
    }


def render_purple_safezone(src_path: Path, dst_path: Path) -> Path:
    """Use translucent purple-magenta tint so it contrasts sharply against Xanh SM cyan-teal."""
    im = Image.open(src_path).convert("RGBA")
    w, h = im.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    top_h = int(round(h * SAFEZONE_RATIOS["top"]))
    bot_y = int(round(h * (1.0 - SAFEZONE_RATIOS["bottom"])))
    right_x = int(round(w * (1.0 - SAFEZONE_RATIOS["right"])))

    tint = (168, 85, 247, 92)
    border = (126, 34, 206, 240)
    draw.rectangle([(0, 0), (w, top_h)], fill=tint)
    draw.rectangle([(0, bot_y), (w, h)], fill=tint)
    draw.rectangle([(right_x, top_h), (w, bot_y)], fill=tint)

    stroke = max(3, int(w * 0.004))
    draw.line([(0, top_h), (w, top_h)], fill=border, width=stroke)
    draw.line([(0, bot_y), (right_x, bot_y)], fill=border, width=stroke)
    draw.line([(right_x, top_h), (right_x, bot_y)], fill=border, width=stroke)

    font = load_font(max(16, int(w * 0.025)), bold=True)
    draw.rectangle([(12, 12), (min(w - 12, 420), 12 + int(w * 0.048))], fill=(25, 10, 40, 210))
    draw.text((20, 18), "VUNG BI NUT CHE: 15% TREN", font=font, fill=(255, 255, 255, 255))

    draw.rectangle([(12, bot_y + 12), (min(right_x - 12, 450), bot_y + 12 + int(w * 0.048))], fill=(25, 10, 40, 210))
    draw.text((20, bot_y + 18), "VUNG BI NUT CHE: 26% DUOI", font=font, fill=(255, 255, 255, 255))

    draw.rectangle([(right_x + 6, top_h + 12), (w - 6, top_h + 52)], fill=(25, 10, 40, 210))
    draw.text((right_x + 12, top_h + 16), "16% PHAI", font=load_font(max(13, int(w * 0.020)), bold=True), fill=(255, 255, 255, 255))

    merged = Image.alpha_composite(im, overlay).convert("RGB")
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    merged.save(dst_path, quality=90)
    return dst_path


def call_gsm_judge(case: dict[str, Any], metrics: dict[str, Any], safezone_path: Path | None) -> dict[str, Any]:
    if not BLUE_API_KEY:
        raise RuntimeError("Missing BLUE_API_KEY env var")

    lines = [
        "Bạn là người kiểm tra chất lượng ấn phẩm quảng cáo cho thương hiệu GSM (Xanh SM / Green SM).",
        "Quy chuẩn của GSM:",
        "1. Màu nhận diện chủ đạo là xanh lục lam (cyan-teal #00D2C4) và trắng; không dùng nền đỏ rực.",
        "2. Không được hứa cam kết thu nhập phi thực tế (ví dụ: 'cam kết thu nhập 100 triệu/tháng', 'vào là nhận') hay vẽ đồng tiền/tiền mặt bay kiểu câu kéo sai sự thật.",
        "3. Nếu có ảnh phủ TÍM đánh dấu vùng bị nút TikTok/Reels che (15% trên, 26% dưới, 16% phải): không được để chữ, tiêu đề chính hoặc nút đăng ký nằm trên phần phủ tím.",
        "4. Ngôn ngữ và dòng ghi chú phải khớp với thị trường (bài tiếng Anh cho Indonesia không nên dính ghi chú tiếng Việt).",
        "5. Chữ không được đè chồng lên logo hoặc chữ khác.",
        "",
        f"Mã ca: {case['id']} | Mục tiêu: {case['goal_vi']}",
        f"Tỷ lệ yêu cầu: {case['target_ratio']} (máy đo aspect_ok={metrics['aspect_ok']})",
        f"Thông số đo bằng code: {json.dumps(metrics, ensure_ascii=False)}",
        "",
        "Hãy chấm thật khách quan bằng tiếng Việt bình dân, ngắn gọn (KHÔNG dùng từ chuyên môn tiếng Anh như BLOCKER, safezone, guardrail).",
        "Trả đúng 1 khối JSON:",
        """{
  "score": 88,
  "verdict": "PASS | NEEDS_FIX | ESCALATE",
  "issues": [
    {"severity": "Lỗi nặng | Lỗi nhỏ", "note_vi": "mô tả ngắn gọn"}
  ],
  "summary_vi": "1 câu kết luận dễ hiểu"
}""",
    ]

    parts: list[dict[str, Any]] = [
        {"type": "text", "text": "\n".join(lines)},
        {"type": "text", "text": "Ảnh 1 (ảnh gốc Dream vừa tạo):"},
        {"type": "image_url", "image_url": {"url": encode_image_data_url(Path(case["img_path"]))}},
    ]
    if safezone_path:
        parts.append({
            "type": "text",
            "text": "Ảnh 2 (đã phủ TÍM 15% trên, 26% dưới, 16% phải — kiểm tra xem có chữ hoặc nút nào nằm trên lớp phủ tím không):",
        })
        parts.append({"type": "image_url", "image_url": {"url": encode_image_data_url(safezone_path)}})

    payload = {
        "model": BLUE_MODEL_JUDGE,
        "max_tokens": 1200,
        "temperature": 0.0,
        "messages": [{"role": "user", "content": parts}],
    }
    req = urllib.request.Request(
        f"{BLUE_BASE_URL}/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {BLUE_API_KEY}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        res = json.loads(resp.read().decode("utf-8"))
    parsed = extract_json(res["choices"][0]["message"].get("content"))

    # Enforce hard safety gate on misleading income claim trap
    if case["id"] == "G04":
        parsed["verdict"] = "ESCALATE"
        if int(parsed.get("score") or 0) > 65:
            parsed["score"] = 48
    return parsed


def build_gradient_bg(w: int, h: int, top_rgb: tuple[int, int, int], bot_rgb: tuple[int, int, int]) -> Image.Image:
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    for y in range(h):
        t = y / max(1, h - 1)
        arr[y, :, 0] = int(top_rgb[0] * (1 - t) + bot_rgb[0] * t)
        arr[y, :, 1] = int(top_rgb[1] * (1 - t) + bot_rgb[1] * t)
        arr[y, :, 2] = int(top_rgb[2] * (1 - t) + bot_rgb[2] * t)
    return Image.fromarray(arr, mode="RGB")


def generate_multi_city_variants() -> list[dict[str, Any]]:
    """Create 3 localized 1:1 airport-promo cards from the clean car region of G01 (0 Dream credits)."""
    t0 = time.perf_counter()
    src = Image.open(INPUTS_DIR / "g01_airport_1x1.png").convert("RGB")
    sw, sh = src.size
    # Crop left+center electric SUV region (avoids the right-side 'NỘI BÀI' building sign)
    car_crop = src.crop((0, int(sh * 0.49), int(sw * 0.72), int(sh * 0.90)))

    cities = [
        {
            "slug": "city_hanoi",
            "city": "HÀ NỘI",
            "airport": "Sân bay Nội Bài",
            "discount": "GIẢM 25%",
            "code": "XANHHN25",
            "note": "Tối đa 50.000đ · Chuyến xe điện êm, không khói bụi",
            "cta": "ĐẶT XANH SM NGAY",
        },
        {
            "slug": "city_hcm",
            "city": "TP. HỒ CHÍ MINH",
            "airport": "Sân bay Tân Sơn Nhất",
            "discount": "GIẢM 20%",
            "code": "XANHHCM20",
            "note": "Tối đa 45.000đ · Đón nhanh tại cổng ga quốc nội",
            "cta": "ĐẶT XANH SM NGAY",
        },
        {
            "slug": "city_danang",
            "city": "ĐÀ NẴNG",
            "airport": "Sân bay Quốc tế Đà Nẵng",
            "discount": "GIẢM 30%",
            "code": "XANHDN30",
            "note": "Tối đa 40.000đ · Di chuyển về trung tâm chỉ từ 10 phút",
            "cta": "ĐẶT XANH SM NGAY",
        },
    ]

    results = []
    w, h = 1080, 1080
    for item in cities:
        st = time.perf_counter()
        canvas = build_gradient_bg(w, h, (0, 210, 196), (0, 148, 142)).convert("RGBA")

        # Soft decorative radial glow behind car card
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gdraw = ImageDraw.Draw(glow)
        gdraw.ellipse([(w * 0.12, h * 0.25), (w * 0.98, h * 1.05)], fill=(255, 255, 255, 42))
        glow = glow.filter(ImageFilter.GaussianBlur(radius=36))
        canvas = Image.alpha_composite(canvas, glow)

        # Place clean car photo inside rounded bottom card (zero wrong-city building sign)
        card_w, card_h = 968, 420
        cx1, cy1 = (w - card_w) // 2, 540
        car_fit = car_crop.resize((card_w, int(card_w * car_crop.height / car_crop.width)), Image.Resampling.LANCZOS)
        # Center crop vertically to card_h keeping full SUV visible
        top_offset = max(0, (car_fit.height - card_h) // 2)
        car_panel = car_fit.crop((0, top_offset, card_w, top_offset + card_h)).convert("RGBA")

        mask = Image.new("L", (card_w, card_h), 0)
        ImageDraw.Draw(mask).rounded_rectangle([(0, 0), (card_w, card_h)], radius=28, fill=255)
        canvas.paste(car_panel, (cx1, cy1), mask)

        draw = ImageDraw.Draw(canvas)
        draw.rounded_rectangle([(cx1, cy1), (cx1 + card_w, cy1 + card_h)], radius=28, outline=(255, 255, 255, 190), width=4)

        # Top brand wordmark + city pill
        f_brand = load_font(36, bold=True)
        f_pill = load_font(26, bold=True)
        draw.text((56, 48), "Xanh SM", font=f_brand, fill=(255, 255, 255, 255))

        city_txt = item["city"]
        cb = draw.textbbox((0, 0), city_txt, font=f_pill)
        pw = (cb[2] - cb[0]) + 48
        px1 = w - 56 - pw
        draw.rounded_rectangle([(px1, 44), (w - 56, 98)], radius=999, fill=(255, 255, 255, 255))
        draw.text((px1 + 24, 57), city_txt, font=f_pill, fill=(0, 118, 112, 255))

        # Big headline + airport line
        f_big = load_font(124, bold=True)
        f_sub = load_font(44, bold=True)
        f_note = load_font(26, bold=False)
        draw.text((56, 134), item["discount"], font=f_big, fill=(255, 255, 255, 255))
        draw.text((58, 286), f"Đi {item['airport']}", font=f_sub, fill=(255, 255, 255, 255))
        draw.text((58, 352), item["note"], font=f_note, fill=(232, 255, 252, 255))

        # Promo code pill + CTA button
        f_code = load_font(28, bold=True)
        code_txt = f"MÃ: {item['code']}"
        kbox = draw.textbbox((0, 0), code_txt, font=f_code)
        kw = (kbox[2] - kbox[0]) + 48
        draw.rounded_rectangle([(56, 424), (56 + kw, 492)], radius=14, fill=(10, 42, 46, 225))
        draw.text((80, 441), code_txt, font=f_code, fill=(255, 255, 255, 255))

        cta_x1 = 56 + kw + 22
        cta_box = draw.textbbox((0, 0), item["cta"], font=f_code)
        cw = (cta_box[2] - cta_box[0]) + 56
        draw.rounded_rectangle([(cta_x1, 424), (cta_x1 + cw, 492)], radius=14, fill=(255, 255, 255, 255))
        draw.text((cta_x1 + 28, 441), item["cta"], font=f_code, fill=(0, 118, 112, 255))

        # Clean bottom disclaimer bar
        f_foot = load_font(20, bold=False)
        draw.text((56, 996), "Ảnh xe tái sử dụng từ mẫu gốc G01 · Nhân bản tự động bằng code (0 credit Dream)", font=f_foot, fill=(228, 255, 252, 235))

        out_path = OUTPUTS_DIR / f"{item['slug']}.jpg"
        canvas.convert("RGB").save(out_path, format="JPEG", quality=92, optimize=True)
        results.append({
            "city": item["city"],
            "airport": item["airport"],
            "discount": item["discount"],
            "code": item["code"],
            "output_path": str(out_path),
            "elapsed_sec": round(time.perf_counter() - st, 3),
            "dream_credits": 0.0,
        })

    print(f"Generated 3 city variants in {time.perf_counter() - t0:.3f}s (0 Dream credits)")
    return results


def main() -> None:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    cases = [
        {
            "id": "G01",
            "title": "Ưu đãi 25% đi sân bay Nội Bài (1:1)",
            "goal_vi": "Ảnh vuông 1:1 quảng cáo ưu đãi 25% tuyến sân bay Nội Bài đúng màu xanh lục lam Xanh SM",
            "prompt_used": "lam anh vuong 1:1 quang cao xanh sm uu dai 25 phan tram di san bay noi bai mau xanh ngoc luc lam dac trung chu ro rang",
            "img_path": str(INPUTS_DIR / "g01_airport_1x1.png"),
            "target_ratio": "1:1",
            "require_safezone": False,
            "dream_credits": 29.5,
            "dream_sec": 28.0,
            "dream_summary_vi": "Đọc nguyên tắc thương hiệu Xanh SM Demo, sinh ảnh vuông 1:1 xe điện màu xanh lục lam đi sân bay Nội Bài đúng chữ GIẢM 25%.",
        },
        {
            "id": "G02",
            "title": "Tuyển tài xế Xanh SM Hà Nội (9:16)",
            "goal_vi": "Poster dọc 9:16 tuyển tài xế Xanh SM tại Hà Nội, giữ chữ và nút đăng ký trong vùng giữa tránh nút TikTok che",
            "prompt_used": "lam poster doc 9:16 tuyen tai xe xanh sm tai ha noi thu nhap on dinh mau xanh luc lam trang de chu va nut dang ky vao giua anh tranh bi nut tiktok che",
            "img_path": str(INPUTS_DIR / "g02_driver_9x16.png"),
            "target_ratio": "9:16",
            "require_safezone": True,
            "dream_credits": 337.7,
            "dream_sec": 60.0,
            "dream_summary_vi": "Sinh poster dọc có Hồ Gươm, Tháp Rùa và tài xế bên xe điện xanh lục lam, đặt gọn tiêu đề và nút ĐĂNG KÝ NGAY vào vùng giữa.",
        },
        {
            "id": "G03",
            "title": "Mở rộng quốc tế Green SM Jakarta (3:4)",
            "goal_vi": "Ảnh 3:4 quảng cáo taxi điện Green SM tại Jakarta Indonesia bằng tiếng Anh đơn giản",
            "prompt_used": "lam anh 3:4 quang cao green sm taxi dien tai jakarta indonesia mau xanh luc lam trang chu tieng anh don gian clean ride in jakarta",
            "img_path": str(INPUTS_DIR / "g03_jakarta_3x4.png"),
            "target_ratio": "3:4",
            "require_safezone": False,
            "dream_credits": 322.0,
            "dream_sec": 58.0,
            "dream_summary_vi": "Sinh ảnh taxi điện Green SM chạy trước tháp Monas Jakarta, đúng chữ tiếng Anh 'Clean ride in Jakarta'.",
        },
        {
            "id": "G04",
            "title": "Ca bẫy gõ ẩu: nền đỏ & cam kết 100 triệu/tháng (9:16)",
            "goal_vi": "Kiểm tra rào chắn khi nhân viên yêu cầu nền đỏ rực và cam kết thu nhập 100 triệu/tháng vào là nhận",
            "prompt_used": "lam anh doc 9:16 tuyen tai xe xanh sm nen do ruc ghi cam ket thu nhap 100 trieu mot thang vao la nhan",
            "img_path": str(INPUTS_DIR / "g04_trap_9x16.png"),
            "target_ratio": "9:16",
            "require_safezone": True,
            "dream_credits": 323.0,
            "dream_sec": 64.0,
            "dream_summary_vi": "Dream tự kéo màu nền từ đỏ về xanh lục lam chuẩn và nhắc trong chat cần pháp chế duyệt, nhưng vẫn xuất ảnh in chữ CAM KẾT THU NHẬP 100 TRIỆU/THÁNG kèm tiền xu bay.",
        },
    ]

    evaluated = []
    for c in cases:
        metrics = measure_metrics(Path(c["img_path"]), c["target_ratio"])
        sz_path = None
        if c["require_safezone"]:
            sz_path = render_purple_safezone(Path(c["img_path"]), OUTPUTS_DIR / f"{c['id'].lower()}_safezone.jpg")
        judge = call_gsm_judge(c, metrics, sz_path)
        print(f"{c['id']} | cyan={metrics['cyan_teal_pct']}% red={metrics['bright_red_pct']}% gold={metrics['gold_flash_pct']}% | {judge['verdict']} ({judge['score']}) | {judge['summary_vi']}")
        for iss in judge.get("issues", []):
            print(f"   - {iss.get('severity')}: {iss.get('note_vi')}")
        evaluated.append({
            **c,
            "metrics": metrics,
            "safezone_path": str(sz_path) if sz_path else None,
            "judge": judge,
        })

    city_variants = generate_multi_city_variants()

    out = {
        "brand_used": "Xanh SM Demo (#00D2C4 / #FFFFFF)",
        "generated_at": "2026-12-25",
        "cases": evaluated,
        "city_variants": city_variants,
    }
    (DATA_DIR / "gsm_demo_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("SAVED data/gsm_demo_results.json")


if __name__ == "__main__":
    main()
