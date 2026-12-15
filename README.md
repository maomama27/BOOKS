# BOOKS

个人读书笔记仓库（一本书一个文件夹）。

## 书单

| 书名 | 作者 | 笔记 |
|---|---|---|
| [Make Your Kid a Money Genius (Even If You're Not)](Make-Your-Kid-A-Money-Genius/README.md) | Beth Kobliner | [总览](Make-Your-Kid-A-Money-Genius/00-全书总览.md) · [要点提炼](Make-Your-Kid-A-Money-Genius/要点提炼.md) · [延伸洞察](Make-Your-Kid-A-Money-Genius/延伸洞察.md) |

## 目录结构

```text
BOOKS/
├── README.md                         # 总书单（第1部分）
└── <书名>/                            # 每本书一个文件夹（第2部分）
    ├── README.md                     # 本书索引
    ├── 00-全书总览.md
    ├── 01-..-NN 章节笔记.md
    ├── 要点提炼.md
    └── 延伸洞察.md
```

## 在线阅读（网页）

- 在线（GitHub Pages 开启后）：`https://maomama27.github.io/BOOKS/`
- 本地预览：在本目录运行 `python -m http.server 8000`，然后打开 `http://localhost:8000/`

> 首次使用需在 GitHub 仓库 `Settings -> Pages` 将 Source 设为 `Deploy from a branch`，Branch 选 `main` / `(root)`。

## 说明

- `library/`（EPUB 转换中间产物）与本地工具仅保留在本机，不上传。
