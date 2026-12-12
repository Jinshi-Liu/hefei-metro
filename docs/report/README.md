# 项目报告排版

[阅读 PDF](项目报告.pdf) · [浏览 Markdown](项目报告.md)

正文、表格、配图说明和参考链接位于 `项目报告.md`，用 HTML 注释标记分页和页眉。每段正文只维护一份。PDF 为 A4 纵向，正文可以搜索和复制，仓库及数据来源可点击。

## 从 Markdown 生成 PDF

在仓库根目录执行。使用 Python 3.10+、微软雅黑字体及 Chromium；这些工具仅供排版，和实验运行环境分开。

```sh
python -m pip install markdown-it-py playwright
python -m playwright install chromium
python docs/report/render.py
python docs/report/print_pdf.py
```

`render.py` 读取 Markdown 和样式表，生成中间文件 `print.html`。`print_pdf.py` 打开本地 `results/flow_map.html`，选择 08:00 的换乘中断情景并截图，检查逐页高度后打印。修改正文后也请核对第 2 页的索引。

## 更新配图

已提交静态配图。实验结果改变时，先按照仓库 README 复算实验并更新答辩图表，再安装 PyMuPDF 和仓库 requirements.txt 中的依赖，运行 `python docs/report/make_charts.py`。它使用 CSV 及已有的单站图、线网和实验图生成报告图片。表格与正文中的数值需随数据核对，然后重新执行上面的排版命令。
