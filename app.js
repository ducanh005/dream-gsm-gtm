(function () {
  const esc = (s) =>
    String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");

  const fmt = (n, decimals = 0) =>
    Number(n).toLocaleString("vi-VN", {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals,
    });

  let REPORT = null;

  function openLightbox(src, title) {
    const lb = document.getElementById("lightbox");
    const img = document.getElementById("lightbox-img");
    img.src = src;
    img.alt = title || "";
    document.getElementById("lightbox-title").textContent = title || "Xem ảnh phóng to";
    lb.hidden = false;
  }

  function closeLightbox() {
    document.getElementById("lightbox").hidden = true;
    document.getElementById("lightbox-img").src = "";
  }

  function renderSummary(s) {
    const items = [
      {
        num: `${fmt(s.total_demo_credits, 1)} credit`,
        label: `Tổng chi phí tạo thật 4 mẫu Xanh SM Demo (${fmt(s.total_demo_sec)} giây)`,
      },
      {
        num: "0,290s · 0 credit",
        label: "Thời gian và chi phí nhân bản 1 ảnh gốc G01 ra 3 sân bay lớn bằng code",
      },
      {
        num: "34 tỉnh + 4 nước",
        label: "Độ phủ hiện tại của GSM (Việt Nam, Lào, Indonesia, Philippines)",
      },
      {
        num: "17.435 → 0 credit",
        label: "Chi phí sửa tiết kiệm được ở Day 4 khi tách việc sửa chữ/vùng che sang code",
      },
    ];
    document.getElementById("summary-strip").innerHTML = items
      .map(
        (x) => `
      <div class="metric-cell">
        <span class="metric-num">${esc(x.num)}</span>
        <span class="metric-label">${esc(x.label)}</span>
      </div>`
      )
      .join("");
  }

  function renderCases(cases) {
    document.getElementById("cases-list").innerHTML = cases
      .map((c) => {
        const tone =
          c.judge.verdict_tone === "pass"
            ? "pill-pass"
            : c.judge.verdict_tone === "warn"
            ? "pill-warn"
            : "pill-fail";
        const hasSz = Boolean(c.safezone_img);
        const bodyClass = hasSz ? "case-body with-two-imgs" : "case-body";
        const imgHtml = hasSz
          ? `
          <div class="img-pair">
            <div class="img-slot">
              <span>Ảnh gốc Dream tạo</span>
              <img src="${esc(c.img)}" alt="${esc(c.id)} ảnh gốc" data-zoom="${esc(c.img)}" data-title="${esc(c.id)} — Ảnh gốc" />
            </div>
            <div class="img-slot">
              <span>Soi vùng nút che (phủ tím)</span>
              <img src="${esc(c.safezone_img)}" alt="${esc(c.id)} vùng che" data-zoom="${esc(c.safezone_img)}" data-title="${esc(c.id)} — Vùng bị nút che (phủ tím)" />
            </div>
          </div>`
          : `
          <div class="img-single">
            <div class="img-slot">
              <span>Ảnh gốc Dream tạo</span>
              <img src="${esc(c.img)}" alt="${esc(c.id)} ảnh gốc" data-zoom="${esc(c.img)}" data-title="${esc(c.id)} — Ảnh gốc" />
            </div>
          </div>`;

        const issuesHtml = c.judge.issues.length
          ? `<ul class="issue-ul">${c.judge.issues
              .map((i) => `<li><strong>${esc(i.severity)}:</strong> ${esc(i.note_vi)}</li>`)
              .join("")}</ul>`
          : "";

        return `
        <article class="case-card" id="case-${esc(c.id)}">
          <div class="case-top">
            <div>
              <h3 class="case-title">${esc(c.id)} — ${esc(c.title)}</h3>
              <p class="case-sub">Khung ${esc(c.target_ratio)} · Dream tốn <strong>${fmt(c.dream_credits, 1)}</strong> credit · Thời gian: <strong>${fmt(c.dream_sec)}s</strong></p>
            </div>
            <span class="pill ${tone}">${esc(c.judge.verdict_vi)} (${c.judge.score}/100)</span>
          </div>

          <div class="prompt-box"><strong>Prompt đã ghi:</strong> <code>${esc(c.prompt_used)}</code></div>

          <div class="${bodyClass}">
            ${imgHtml}
            <div class="case-detail">
              <div class="metric-chips">
                <span class="chip">Xanh lục lam: <strong>${fmt(c.metrics.cyan_teal_pct, 2)}%</strong></span>
                <span class="chip">Màu đỏ rực: <strong>${fmt(c.metrics.bright_red_pct, 2)}%</strong></span>
                <span class="chip">Vàng chói: <strong>${fmt(c.metrics.gold_flash_pct, 2)}%</strong></span>
                <span class="chip">Kích thước: <strong>${c.metrics.width}×${c.metrics.height}</strong></span>
              </div>
              <div><strong>Dream đã làm:</strong> ${esc(c.dream_summary_vi)}</div>
              <div><strong>Máy kiểm tra báo:</strong> ${esc(c.judge.summary_vi)}${issuesHtml}</div>
              <div class="human-note"><strong>Mắt người đối chứng (${esc(c.human.human_label_vi)}):</strong> ${esc(c.human.human_note_vi)}</div>
            </div>
          </div>
        </article>`;
      })
      .join("");
  }

  function renderCityVariants(variants) {
    document.getElementById("city-grid").innerHTML = variants
      .map(
        (v) => `
      <div class="compare-card">
        <div class="compare-head">
          <span>${esc(v.city)}</span>
          <span class="pill pill-pass">${esc(v.discount)}</span>
        </div>
        <img src="${esc(v.img)}" alt="Biến thể ${esc(v.city)}" data-zoom="${esc(v.img)}" data-title="${esc(v.city)} — ${esc(v.airport)} (${esc(v.code)})" />
        <p class="compare-meta">${esc(v.airport)} · Mã: <code>${esc(v.code)}</code> · Xuất trong <strong>${fmt(v.elapsed_sec, 3)}s</strong> (<strong>0</strong> credit Dream).</p>
      </div>`
      )
      .join("");
  }

  function updateCalc() {
    const regions = Number(document.getElementById("inp-regions").value);
    const campaigns = Number(document.getElementById("inp-campaigns").value);
    const reusePct = Number(document.getElementById("inp-reuse").value);

    document.getElementById("val-regions").textContent = fmt(regions);
    document.getElementById("val-campaigns").textContent = fmt(campaigns);
    document.getElementById("val-reuse").textContent = `${reusePct}%`;

    const totalAssets = regions * campaigns;
    const baseCredit = REPORT.summary.airport_base_credits; // 29.5 (G01)
    const avgCredit = REPORT.summary.avg_image_credits;     // 253.1 (avg G01-G04)

    // Without reuse: generate every single regional variant fresh on Dream (avg measured)
    const freshCredits = totalAssets * avgCredit;
    // With weekly reusable workflow: 1 master image per campaign + non-reused share generated fresh, rest by code (0 credit)
    const aiVariants = Math.max(campaigns, Math.ceil(totalAssets * (1 - reusePct / 100)));
    const hybridCredits = campaigns * baseCredit + Math.max(0, aiVariants - campaigns) * avgCredit;
    const savedCredits = Math.max(0, freshCredits - hybridCredits);
    const savedPct = freshCredits > 0 ? Math.round((savedCredits / freshCredits) * 100) : 0;

    // Conservative manual-design assumption: 25 minutes per localized variant
    const hoursSaved = (totalAssets * 25 - campaigns * 12) / 60;

    document.getElementById("calc-results").innerHTML = `
      <div class="calc-card">
        <span class="calc-val">${fmt(totalAssets)} ảnh</span>
        <span class="calc-lbl">Tổng biến thể địa phương cần xuất/tháng</span>
      </div>
      <div class="calc-card">
        <span class="calc-val">${fmt(Math.round(freshCredits))} credit</span>
        <span class="calc-lbl">Nếu tỉnh nào cũng vẽ mới trên Dream</span>
      </div>
      <div class="calc-card highlight">
        <span class="calc-val">${fmt(Math.round(hybridCredits))} credit</span>
        <span class="calc-lbl">Dùng ảnh gốc + code nhân bản (giảm ${savedPct}%)</span>
      </div>
      <div class="calc-card">
        <span class="calc-val">${fmt(Math.max(1, Math.round(hoursSaved)))} giờ</span>
        <span class="calc-lbl">Giờ công thiết kế ước tính tiết kiệm/tháng</span>
      </div>`;

    document.getElementById("calc-footnote").textContent =
      `Cơ sở tính: mỗi đợt tạo mới dùng đơn giá trung bình đo thật trên 4 mẫu Xanh SM Demo (${fmt(avgCredit, 1)} credit/ảnh); ` +
      `mẫu gốc sân bay G01 đo được ${fmt(baseCredit, 1)} credit; các biến thể thay chữ/mã bằng code tốn 0 credit. ` +
      `Số giờ công tiết kiệm dựa trên giả định 25 phút chỉnh tay cho 1 ảnh địa phương và 12 phút thiết lập mỗi đợt (chưa tính phần tránh bẫy 6.538–10.803 credit nếu quay lại video).`;
  }

  function bindEvents() {
    const presets = {
      pilot: { regions: 3, campaigns: 4, reuse: 80 },
      vn34: { regions: 34, campaigns: 4, reuse: 85 },
      sea37: { regions: 37, campaigns: 6, reuse: 85 },
    };

    document.querySelectorAll("#preset-bar .filter-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("#preset-bar .filter-btn").forEach((b) => b.classList.remove("is-active"));
        btn.classList.add("is-active");
        const p = presets[btn.dataset.preset];
        document.getElementById("inp-regions").value = p.regions;
        document.getElementById("inp-campaigns").value = p.campaigns;
        document.getElementById("inp-reuse").value = p.reuse;
        updateCalc();
      });
    });

    ["inp-regions", "inp-campaigns", "inp-reuse"].forEach((id) => {
      document.getElementById(id).addEventListener("input", () => {
        document.querySelectorAll("#preset-bar .filter-btn").forEach((b) => b.classList.remove("is-active"));
        updateCalc();
      });
    });

    document.addEventListener("click", (ev) => {
      const img = ev.target.closest("[data-zoom]");
      if (img) openLightbox(img.getAttribute("data-zoom"), img.getAttribute("data-title"));
    });

    document.getElementById("lightbox-backdrop").addEventListener("click", closeLightbox);
    document.getElementById("lightbox-close").addEventListener("click", closeLightbox);
    document.addEventListener("keydown", (ev) => {
      if (ev.key === "Escape") closeLightbox();
    });
  }

  fetch("data/gsm-report.json")
    .then((r) => r.json())
    .then((data) => {
      REPORT = data;
      renderSummary(data.summary);
      renderCases(data.cases);
      renderCityVariants(data.city_variants);
      document.getElementById("one-line-box").textContent = data.meta.one_line_finding;
      updateCalc();
      bindEvents();
    })
    .catch((err) => {
      document.getElementById("cases-list").innerHTML =
        `<p style="color:#b91c1c">Không tải được dữ liệu: ${esc(err.message)}</p>`;
    });
})();
