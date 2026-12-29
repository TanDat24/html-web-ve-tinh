"""Đổi link gốc (/tin-tuc/x/) thành link tương đối (../../tin-tuc/x/index.html) để mở thẳng bằng file:///, không cần server.
build.py tự gọi khi ghi từng trang. Chỉ chạy tay cho bộ HTML cũ không còn thư mục data/ để build lại.

usage: python relative.py <site-dir>
"""
import os
import re
import sys

ATTR = re.compile(r'''\b(href|src|action)=(["'])(/(?!/).*?)\2''')


def rel(url, prefix):
    path, tail = re.match(r'([^?#]*)(.*)', url).groups()
    path = path.lstrip('/')
    if path == '' or path.endswith('/'):
        path += 'index.html'
    return prefix + path + tail


def relativize(text, depth):
    """depth = số thư mục tính từ gốc site tới file (index.html = 0, tin-tuc/x/index.html = 2)."""
    prefix = '../' * depth
    return ATTR.sub(lambda m: f'{m.group(1)}={m.group(2)}{rel(m.group(3), prefix)}{m.group(2)}', text)


def main(site):
    n = 0
    for root, _, files in os.walk(site):
        sub = os.path.relpath(root, site)
        depth = 0 if sub == '.' else len(sub.split(os.sep))
        for f in files:
            if not f.endswith('.html'):
                continue
            p = os.path.join(root, f)
            s = open(p, encoding='utf-8').read()
            t = relativize(s, depth)
            if t != s:
                open(p, 'w', encoding='utf-8', newline='\n').write(t)
                n += 1
    print(f'{n} files rewritten to relative links')


if __name__ == '__main__':
    main(sys.argv[1])
