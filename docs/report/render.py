"""Markdown → 印刷版 HTML。表格、章节标题与配图说明均来自同一份项目报告。"""
from pathlib import Path
import re
from markdown_it import MarkdownIt

HERE = Path(__file__).resolve().parent
md = MarkdownIt("commonmark").enable("table")
raw = (HERE / "项目报告.md").read_text(encoding="utf-8")
parts = re.split(r"<!-- page: (.*?) -->", raw)
pages = list(zip(parts[1::2], parts[2::2]))
html = ['<!doctype html><html lang="zh-CN"><meta charset="UTF-8">',
        '<title>合肥轨道交通的换乘可达性｜第 2 组项目报告</title>',
        '<link rel="stylesheet" href="report.css"><body>']
for n, (topic, content) in enumerate(pages, 1):
    body = md.render(content)
    body = re.sub(r'<p><img src="([^"]+)" alt="([^"]+)"\s*/?></p>',
                  r'<figure><img src="\1" alt="\2"><figcaption>\2</figcaption></figure>', body)
    if n == 1:
        html.append(f'<section class="cover"><div class="mark">USTC　 /　 复杂系统分析　 ·　 第 2 组</div>'
                    f'<div class="covertext">{body}</div></section>')
        continue
    html.append(f'<section id="p{n}"><header><b>合肥轨道交通的换乘可达性</b><span>{topic}</span></header>'
                f'<article>{body}</article><footer>中国科学技术大学　 /　 复杂系统分析　 ·　 第 2 组'
                f'<span>{n:02}　/　{len(pages):02}</span></footer></section>')
html.append('</body></html>')
(HERE/"print.html").write_text("\n".join(html),encoding="utf-8")
