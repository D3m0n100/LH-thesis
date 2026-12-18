# 面向电液伺服系统的全集成组态平台核心技术研究与实现（硕士学位论文归档）

本仓库为硕士学位论文**《面向电液伺服系统的全集成组态平台核心技术研究与实现》**的撰写规划、全章文稿、实验基准、插图矢量资源与自动化排版校验工具链归档。

## 目录结构

| 路径 | 说明 |
| :--- | :--- |
| `01_*.md` – `06_*.md` | 论文学术定调、全书大纲与图表蓝图、GB/T 7714-2015 核验文献库、Suite A 实测基准汇总、术语表与百倍跃升规划 |
| `draft/` | `Ch00`–`Ch07` 分章 Markdown 原稿，以及统一合成的 `*_送审优化版.docx` 与 `*_送审优化版.pdf`（含正文目录、图目录、表目录与 14 组原生 OMML 公式） |
| `figures/` | 全书 24 幅 600 DPI 论文插图及 `figures/vector/` 下 5 幅核心架构/状态机 SVG 矢量图 |
| `benchmarks/` | 第 6 章 DSL 编译消融、下载/SQLite WAL 消融、30 分钟（1800 s）500 通道压测及 SIL 闭环仿真脚本与原始 JSON/CSV 结果 |
| `projects/LevelingLoop/` | 贯穿第 2–6 章的脱敏轨交调平闭环控制示例工程及真实编译产物（`.lh` / `.code` / `.list` / `.typ` / `.rep`） |
| `tools/` | 文献重排（`reorder_refs_by_appearance.py`）、Word 自动组装（`build_full_thesis_docx.py`）、Word COM 域更新与 PDF 导出（`finalize_word_and_pdf.ps1`）、全项审计（`audit_thesis.py`）与绘图脚本 |

## 本地复现与校验

1. **重新组装 Word 文稿**：
   ```powershell
   python tools/build_full_thesis_docx.py
   ```
2. **更新目录域（正文/图/表目录）并导出 PDF**（需本机安装 Microsoft Word）：
   ```powershell
   powershell -ExecutionPolicy Bypass -File tools/finalize_word_and_pdf.ps1
   ```
3. **运行全项规范与一致性校验**：
   ```powershell
   python tools/audit_thesis.py
   ```

> **说明**：为符合 GitHub 单文件体积限制，`.gitignore` 已自动排除 30 分钟长时压测产生的 `history.db`（约 388 MB）等 SQLite 数据库文件及 `.exe` 编译二进制产物；对应的统计汇总结果保留在 `benchmarks/` 的 `result.json` 与 `04b_SuiteA实测基准数据汇总.md` 中。
