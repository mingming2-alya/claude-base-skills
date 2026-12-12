"""讀回產生出來的 HTML，用瀏覽器同一套規則解析屬性，抓「PIL 預覽看不到、瀏覽器會丟掉」的錯。

起因（2026-12-12 顧問驗證頁）：行內 style 裡的字型名用了雙引號，把 style="…" 提早結束，
瀏覽器丟掉字級、字型、顏色，字全部變成 16px；PIL 預覽照程式裡的資料畫，看起來都對。
用法：from htmlcheck import check; check(html_text)（有錯就 raise）。
"""
from html.parser import HTMLParser

import re

# 真的屬性名只會是小寫字母、數字、- 和 :；被引號弄壞時會冒出帶引號、逗號、括號的「屬性」。
NAME = re.compile(r"^[a-z][a-z0-9:_-]*$")


def check(text, need_font_size_on=()):
    errs = []

    class P(HTMLParser):
        def handle_starttag(self, tag, attrs):
            names = [k for k, _ in attrs]
            junk = [k for k in names if not NAME.match(k)]
            if junk:
                errs.append(f"<{tag}> 多出奇怪的屬性 {junk[:3]}（多半是引號把屬性提早結束）")
            st = dict(attrs).get("style")
            if tag in need_font_size_on and st is not None and "font-size" not in st:
                errs.append(f"<{tag}> 的 style 沒有 font-size：{st[:60]}")

    P().feed(text)
    if errs:
        raise AssertionError(f"HTML 讀回檢查有 {len(errs)} 個錯，例如：\n" + "\n".join(errs[:5]))
    return True
