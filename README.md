# html-web-ve-tinh

Skill Claude Code tạo bộ HTML tĩnh cho web vệ tinh dạng trang tin, chuẩn SEO, có 6 layout. Bộ HTML mở thẳng bằng cách bấm đúp `index.html`, không cần server.

## Cài đặt

```bash
git clone https://github.com/TanDat24/html-web-ve-tinh.git ~/.claude/skills/html-web-ve-tinh
```

Cần Python 3.12 trở lên, không cần thư viện ngoài. Trong Claude Code, gõ `/html-web-ve-tinh`.

## Chạy tay

```bash
python scripts/build.py <site>   # dựng HTML từ <site>/data/*.json
python scripts/check.py <site>   # kiểm tra giao diện, SEO, link hỏng
```

Định dạng dữ liệu: [references/data-format.md](references/data-format.md).
