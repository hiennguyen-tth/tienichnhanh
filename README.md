# Tiện Ích Nhanh

Web tĩnh: công cụ tính toán cho người Việt + game trí tuệ, kiếm tiền bằng Google AdSense.

- `site.json` — tên web, địa chỉ web, email liên hệ, mã AdSense
- `src/pages/*.html` — mỗi file là một trang (header JSON ở dòng đầu)
- `public/assets/` — CSS, JS dùng chung
- `python3 build.py` — sinh toàn bộ trang + sitemap.xml, robots.txt, ads.txt vào `public/`

Vercel tự chạy `python3 build.py` mỗi khi có commit mới (xem `vercel.json`).
Thêm công cụ mới: tạo 1 file trong `src/pages/`, commit, xong.
