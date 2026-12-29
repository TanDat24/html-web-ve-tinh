/* Menu toggle, copy-link button, demo form (replaced by the real form when the set becomes a WordPress theme). */
(function () {
  var btn = document.querySelector('.menu-btn'), nav = document.getElementById('nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }
  document.querySelectorAll('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () {
      navigator.clipboard && navigator.clipboard.writeText(location.href);
      b.textContent = 'Đã sao chép';
    });
  });
  document.querySelectorAll('form[data-lead]').forEach(function (f) {
    f.addEventListener('submit', function (ev) {
      ev.preventDefault();
      if (!f.reportValidity()) return;
      var m = f.querySelector('.form-msg');
      if (m) m.textContent = 'Cảm ơn bạn! Chúng tôi sẽ liên hệ lại sớm.';
      f.reset();
    });
  });
  // static search: filter the pre-rendered cards on /tim-kiem/ by ?s=
  var list = document.querySelector('[data-search-list]');
  if (list) {
    var norm = function (t) { return t.replace(/đ/g, 'd').replace(/Đ/g, 'D').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); };
    var q = (new URLSearchParams(location.search).get('s') || '').trim();
    document.querySelectorAll('input[name="s"]').forEach(function (i) { i.value = q; });
    var words = norm(q).split(/\s+/).filter(Boolean), shown = 0;
    var per = 12, cur = Math.max(1, parseInt(new URLSearchParams(location.search).get('trang'), 10) || 1);
    var hits = [];
    list.querySelectorAll('[data-q]').forEach(function (a) {
      var ok = words.every(function (w) { return a.getAttribute('data-q').indexOf(w) > -1; });
      a.hidden = true; if (ok) hits.push(a);
    });
    shown = hits.length;
    var pages = Math.max(1, Math.ceil(shown / per)); cur = Math.min(cur, pages);
    hits.forEach(function (a, i) { a.hidden = i < (cur - 1) * per || i >= cur * per; });
    // pagination for search results (same markup as the server-built pager)
    var pg = document.querySelector('[data-search-pager]');
    if (pg && pages > 1) {
      var href = function (i) { var u = new URLSearchParams(location.search); u.set('trang', i); return '?' + u.toString(); };
      var nums = [1, pages, cur - 1, cur, cur + 1].filter(function (i, k, arr) { return i >= 1 && i <= pages && arr.indexOf(i) === k; }).sort(function (x, y) { return x - y; });
      var h = cur > 1 ? '<a class="prev page-numbers" rel="prev" href="' + href(cur - 1) + '">«<span> Trang trước</span></a>' : '';
      nums.forEach(function (i, k) {
        if (k && i - nums[k - 1] > 1) h += '<span class="page-numbers dots">…</span>';
        h += i === cur ? '<span aria-current="page" class="page-numbers current">' + i + '</span>' : '<a class="page-numbers" href="' + href(i) + '">' + i + '</a>';
      });
      if (cur < pages) h += '<a class="next page-numbers" rel="next" href="' + href(cur + 1) + '"><span>Trang sau </span>»</a>';
      pg.innerHTML = h;
    }
    var st = document.querySelector('[data-search-status]');
    if (st) st.textContent = q ? (shown ? 'Có ' + shown + ' bài viết cho “' + q + '”.' : 'Không tìm thấy bài viết nào cho “' + q + '”.') : 'Hiện tất cả ' + shown + ' bài viết.';
  }
})();
