# Định dạng dữ liệu (`<site>/data/`)

Ba file JSON, UTF-8. `scripts/build.py` chỉ đọc 3 file này, nên mọi chữ trên web nằm ở đây. Sửa chữ = sửa JSON rồi build lại, không sửa tay file HTML.

Đường dẫn ảnh luôn viết dạng `/assets/img/<tên>.jpg`. Ảnh phải có sẵn trong `<site>/assets/img/`. Link nội bộ và ảnh trong JSON luôn bắt đầu bằng `/`; build tự đổi thành đường dẫn tương đối để mở thẳng file HTML không cần server.

## site.json

```json
{
  "domain": "https://web-ve-tinh.example",
  "site_name": "Học Lái Xe ABC",
  "brand": "Trường Đào Tạo Lái Xe ABC",
  "main_site": "https://web-chinh.example",
  "main_site_label": "Website chính ABC",
  "primary": "#0B4DA2",
  "font": "Be Vietnam Pro",
  "layout": "a",
  "steps_title": "Lộ trình 4 bước nhận bằng (chỉ layout b)",
  "steps": [{ "title": "Nộp hồ sơ", "time": "1–3 ngày", "text": "1 câu" }],
  "read_title": "Nên đọc trước khi đăng ký (layout b)",
  "fees": { "title": "Học phí tham khảo (layout b)", "head": ["Hạng", "Thời gian", "Học phí"], "rows": [["B số sàn", "2–3 tháng", "18,6 triệu"]], "note_html": "Ghi chú, có thể chứa link" },
  "gallery_title": "Hình ảnh thực tế (layout b)",
  "gallery": [{ "src": "/assets/img/anh-....jpg", "alt": "Mô tả ảnh thật" }],
  "logo": "/assets/img/logo.png",
  "favicon": "/assets/img/logo.png",
  "og_image": "/assets/img/anh-chia-se.jpg",
  "slogan": "ABC – Vững tay lái, hướng tương lai!",
  "notice": "Tuyển sinh A1, A, B, C1 mỗi tháng tại TP.HCM",
  "description": "1–2 câu: site viết về gì, cho ai. Dùng ở footer và trang tin tức.",
  "hotline": "0900.000.000",
  "extra_phones": [{ "label": "Tuyển dụng", "number": "0900.000.001" }],
  "zalo": "https://zalo.me/0900000000",
  "email": "lienhe@web-ve-tinh.example",
  "addresses": [
    { "label": "Trụ sở chính", "text": "1 Đường Mẫu, Phường Mẫu, TP. Hồ Chí Minh",
      "map": "https://maps.app.goo.gl/...", "map_query": "Tên địa điểm đúng trên Google Maps, địa chỉ" },
    { "label": "Cơ sở 2", "text": "2 Đường Mẫu, Phường Mẫu, TP. Hồ Chí Minh", "map": "" }
  ],
  "author": { "name": "Ban biên tập ABC", "bio": "1–2 câu về người viết: kinh nghiệm, chuyên môn (E-E-A-T)." },
  "form_topics": ["Bằng B tự động", "Bằng B số sàn", "Bằng A1"],

  "home_title": "≤ 60 ký tự, có từ khóa chủ đề",
  "home_description": "140–160 ký tự",
  "home_h1": "H1 trang chủ: chủ đề của site, không phải tên công ty",
  "home_intro": "1–2 câu dưới H1",
  "faq": [{ "q": "Câu hỏi", "a": "Trả lời 1–3 câu" }],
  "cta_title": "Cần tư vấn lộ trình học?",
  "cta_text": "1 câu",

  "news_title": "Tin tức & kinh nghiệm học lái xe | Học Lái Xe ABC",
  "news_description": "140–160 ký tự",
  "news_h1": "Tin tức & kinh nghiệm",
  "news_intro": "1–2 câu",

  "about_title": "...", "about_description": "...", "about_h1": "...",
  "about_html": "<p>...</p><h2>...</h2><p>...</p>",
  "contact_title": "...", "contact_description": "...", "contact_h1": "Liên hệ", "contact_intro": "1–2 câu"
}
```

- `addresses`: thứ tự trong mảng là thứ tự hiển thị ở mọi nơi. Địa chỉ đầu tiên là địa chỉ chính và được nhúng bản đồ ở trang Liên hệ (dùng `map_query` nếu có, nếu không thì dùng `text`).
- `layout`: `a` (mặc định, trang tin: khối nổi bật, lưới 4, khối từng chuyên mục, bài viết có sidebar) hoặc `b` (sổ tay lộ trình: không topbar, menu nền màu chủ đạo, góc vuông, hero kèm các bước `steps`, danh sách "Nên đọc" kèm form, cột chuyên mục, bảng `fees`, `gallery` ảnh thật; bài viết có dải tiêu đề nền xám, mục lục và form ở sidebar; footer sáng). Các web vệ tinh cùng thương hiệu nên dùng layout khác nhau.
- `layout` `e` (blog): header logo bên trái, ô hotline + email bên phải, nút tìm kiếm, menu dạng tab trên nền xám (mục đang xem nền trắng, viền trên màu chủ đạo); trang chủ là tiêu đề căn giữa + chip, khối bài viết (1 bài lớn 16:9 + lưới 2 cột) kèm sidebar (giới thiệu, chuyên mục, form, đọc nhiều), ô chuyên mục, FAQ dạng ô đánh số 2 cột; bài viết có tiêu đề căn giữa + dòng tác giả, ảnh rộng, sapo viền trái, sidebar mục lục + ô gọi; liên hệ có khung màu chủ đạo (hotline, email, số phụ, Zalo) cạnh form, danh sách văn phòng đánh số cạnh bản đồ. Không dùng `steps`, `fees`, `gallery`, `stats`, `quotes`.
- `layout` `f` (thanh bên): máy tính có cột trái cố định 264px (logo, slogan, ô tìm kiếm, menu dọc, khối hotline + Zalo + địa chỉ đầu tiên nền màu chủ đạo); dưới 1025px thành thanh trên (logo, tìm, gọi, Menu) và thanh Gọi/Zalo dính đáy. Trang chủ: H1 + mục lục chuyên mục đánh số (đếm bài), 1 bài ngang lớn + lưới 3, "Bảng tin cập nhật" (ngày | chuyên mục | tiêu đề, bài 5–10), lưới chuyên mục 3 cột (ảnh, 3 tiêu đề, "Xem N bài") kèm ô gọi màu chủ đạo, hỏi đáp mở sẵn 2 cột. Bài viết có sidebar phải 320px (học phí rút gọn từ `price_table` kèm nút gọi, bài mới, chuyên mục, form; chỉ form dính khi cuộn), cuối bài có khung gọi. Danh sách: lưới 2 cột (số bài lẻ thì bài đầu nằm ngang cả hàng). Footer: dải màu chủ đạo (hotline lớn, mọi văn phòng, chuyên mục, giới thiệu). Bảng học phí trang chủ (layout f) lấy từ `price_table`: `title`, `updated`, `note`, `detail_label`, `detail_url` (mặc định web chính), `zalo_label`, `rows` [{`name`, `text`, `price`, `tag`, `featured`}]; bỏ trống thì không hiện. Dùng `cta_title`, `cta_text`, `notice`, `faq`; không dùng `steps`, `fees`, `gallery`, `stats`, `quotes`.
- `extra_phones`, `zalo`, `faq`, `form_topics`, `main_site` là tuỳ chọn: bỏ đi thì phần tương ứng tự ẩn.

## categories.json

```json
[
  { "slug": "kinh-nghiem-thi", "name": "Kinh nghiệm thi",
    "description": "100–250 chữ mô tả chuyên mục, hiện dưới H1 trang chuyên mục.",
    "seo_title": "tuỳ chọn", "seo_description": "tuỳ chọn, 140–160 ký tự" }
]
```

Nên có 3–6 chuyên mục, mỗi chuyên mục ít nhất 2 bài. 5 chuyên mục đầu sẽ lên menu.

## posts.json

```json
[
  {
    "slug": "meo-thi-sa-hinh-hang-b",
    "title": "Tiêu đề bài (H1)",
    "seo_title": "tuỳ chọn, ≤ 60 ký tự, có từ khóa chính",
    "description": "Meta description 140–160 ký tự, cũng là mô tả trên card",
    "sapo": "1–2 câu mở bài, có từ khóa chính",
    "category": "kinh-nghiem-thi",
    "tags": ["thi sa hình", "bằng B"],
    "date": "2026-11-20",
    "modified": "2026-12-01",
    "image": "/assets/img/anh-meo-thi-sa-hinh-hang-b.jpg",
    "image_alt": "Mô tả đúng nội dung ảnh",
    "image_caption": "tuỳ chọn",
    "content": "<p>...</p><h2>...</h2><p>...</p><ul><li>...</li></ul><h3>...</h3><table>...</table>",
    "takeaways": ["Ý chính 1", "Ý chính 2", "Ý chính 3"],
    "faq": [{ "q": "...", "a": "..." }]
  }
]
```

- `content` không chứa H1 (nếu có, build tự đổi thành H2). H2/H3 tự có `id` và tự lên mục lục.
- Link nội bộ trong `content` viết dạng `/tin-tuc/<slug>/` hoặc `/chuyen-muc/<slug>/`. `check.py` báo lỗi nếu link không tồn tại.
- Ảnh trong `content` cũng viết `/assets/img/...`. Build tự thêm `loading="lazy"` và kích thước.
- `modified` là tuỳ chọn, mặc định bằng `date`.

Layout `c` (báo/tạp chí): masthead logo giữa, menu chữ in hoa kẻ đôi, trang chủ chia 3 cột có vạch ngăn (2 bài | bài lớn | "Đọc nhiều"), dải số liệu nền tối, mỗi chuyên mục một hàng (tiêu đề trái, bài phải), trích dẫn học viên, FAQ chia đôi, CTA nền tối, footer màu chủ đạo; bài viết căn giữa tiêu đề, mục lục và form ở cột trái. Trường thêm:
  "stats": [{ "num": "5", "label": "văn phòng tuyển sinh" }],
  "quotes_title": "Học viên nói gì",
  "quotes": [{ "text": "Câu nói thật của học viên", "name": "Chị A", "role": "học viên lớp B" }]

Layout `d`: thanh thông báo mỏng màu chủ đạo + header một hàng dính trên đầu (logo, menu ngang, nút tìm kiếm, hotline); trang chủ dạng trang tin: H1 nhỏ kẻ vạch, 1 bài nổi bật lớn + 4 bài ngang, "Theo chủ đề" (mỗi chuyên mục một ô danh sách tiêu đề), "Dòng thời gian bài viết" có ô ngày, FAQ; bài viết có đầu bài chia đôi (chữ | ảnh đủ khung), sidebar mục lục + ô gọi tư vấn. Dưới 1180px menu gom vào nút Menu.
