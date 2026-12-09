# 截图清单（需本人在浏览器中截取）

报告里要求的 4 张截图必须在**你自己浏览器的 DevTools** 里手动截取。
Network 面板、Elements 面板、"查看网页源代码"视图都属于浏览器自身的 UI，
脚本和自动化工具无法驱动或捕获，因此无法代劳。

请把截好的图片按下面的文件名放进本目录：

| 文件名 | 在哪截 | 必须能看清什么 |
|---|---|---|
| `01_device_api.png` | 打开 `/devices` → `F12` → `Network` → `Fetch/XHR` → 刷新 | 选中 `/api/devices?page=1&page_size=50` 这条请求；右侧 Headers 里的 Request URL 和 Query String Parameters |
| `02_company_source.png` | 打开 `/companies` → 右键 → **查看网页源代码** | 用 `Ctrl+F` 搜索一个真实企业名称（如 `临港精工001有限公司`），源码中能看到该企业记录 |
| `03_company_next.png` | 打开 `/companies` → `F12` → `Elements` | 页面底部"下一页"对应的 `<a>` 元素被选中，能看到它的 `href="/companies?page=2"` |
| `04_validation.png` | JupyterLab 中运行 `lab1_html_api.ipynb` 的验证单元格 | 五个 `print()` 的输出：Company 总数、唯一 company_id 数、Device 总数、唯一 device_id 数、不一致企业数 |

## 小提示

- 前两张要在 **Network / 查看源代码** 视图里截，不是截 Jupyter 代码；
- 裁剪到关键区域即可，不要截整个桌面；
- 截图 4 建议把那几个 `print()` 放在**同一个 Notebook 单元格**里运行后再截，一图看全；
- 放好图片后，`REPORT.md` 里的 `![...](images/...)` 链接就能正常显示。
