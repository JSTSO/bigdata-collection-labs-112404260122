# 实验三报告：QQ邮箱采集（Selenium版）

- 班级：数据1241
- 姓名：蒋石涛
- 学号：112404260122
- 第1—2课时实验日期：2026-11-20（按实际上课日期核对）
- 第3—4课时实验日期：2026-12-02（按实际上课日期核对）
- 第5—6课时实验日期：2026-12-02（按实际上课日期核对）
- 第7—8课时实验日期：2026-12-02（按实际上课日期核对）
- 所用工具：Selenium
- 工具版本与运行环境：Selenium 4.27.1、Python 3.12.3、pandas 3.0.5；Chromium（Chrome for Testing）151.0.7922.34 + ChromeDriver 151.0.7922.138；Docker Desktop + 课程容器 `smartpark-student-course-workspace-1` 内的 JupyterLab（127.0.0.1:8888）与 course-visual 可视化浏览器画面，Windows 宿主。
- 实验Notebook文件名：提交用名应为 `qqmail_lab03.ipynb`；本机实际编辑的文件是 `Untitled.ipynb`（共 14 个代码单元，末 1 个为空白单元；四阶段有效代码为单元 1—13），**提交前需复制/改名为 `qqmail_lab03.ipynb`**。
- GitHub原作业仓库链接：https://github.com/JSTSO/bigdata-collection-labs-112404260122
- 数据来源：自备无敏感练习邮件——本人练习用 QQ 邮箱收件箱中的系统通知类自动邮件（MathWorks 试用提醒、Microsoft 帐户与 Rewards 通知、QQ邮箱管理员欢迎邮件等），不含与他人的私人往来；原始正文与邮箱仅保留本地 `private_data/`，公开版本已脱敏。

> 四个阶段写在同一份报告中，最后统一提交一次。截图放在 `images/`，关键代码显示文件名、行号或单元位置，用红框标出，每项附2—3句话解释。只填写真实结果；未完成写明原因。截图、CSV和Notebook输出提交前脱敏，不展示登录凭据。

对应[学生指导书](实验指导书-Selenium版.md)。单元1—2为第一阶段，3—6为第二阶段，7—9为第三阶段，10—12为第四阶段；单元13为选做。

> **关于截图的说明（请先看这一段）**：本报告 `images/` 下的 11 张图是「证据图」——用 `Untitled.ipynb` 保存的**真实源码**（带行号、红框标出关键代码行）、单元**真实运行输出**、`private_data/` 下**真实 CSV** 重排生成，逐图标明来源单元与数据文件，并对邮箱本地部分、正文原文、邮件 ID 做了脱敏。它们**不是软件界面的屏幕截图**，作用是核对代码与结果，可随报告直接提交。指导书要求的「浏览器画面 / 扫码登录 / DevTools Elements 面板 / JupyterLab 执行画面」等**纯屏幕运行截图须由本人在实验环境按各项说明另行补拍**（遮挡二维码、账号、可视化连接认证信息与正文原文）后加入 `images/`；本报告没有伪造、也没有冒用这类画面。每项下方的图注都写明了该图覆盖的内容与仍需本人补拍的部分。

## 第一阶段：扫码登录（第1—2课时）

### 1. 环境和运行方式

- 使用的启动脚本：先运行原课程 `start-course.bat`，再运行可视化增量包中的 `install-visual.bat` 安装、 `start-course-visual.bat` 启动；排错用 `check-visual.bat`，下课时 `stop-course-visual.bat` 关闭浏览器与容器。
- 运行位置：Docker内JupyterLab的Notebook代码单元
- 自己新建的Notebook文件名：`Untitled.ipynb`（提交时改为 `qqmail_lab03.ipynb`；见文末待办）
- 所选工具版本：Selenium 4.27.1；驱动 `chromedriver 151.0.7922.138`；浏览器 `chromium-1234`（151）
- 启动或依赖问题及处理：
  1. 单元1 的 `webdriver.____` 填空为 `webdriver.Chrome(service=Service(str(driver_path)), options=options)`；`driver_path` 需与实际浏览器版本一致，本机为 `~/.cache/selenium/chromedriver/linux64/151.0.7922.138/chromedriver`，`options.binary_location` 指向 `/ms-playwright/chromium-1234/chrome-linux64/chrome`，并加 `--no-sandbox`、`--disable-dev-shm-usage`。
  2. 页面为英文界面（`lang=en-US`，`wx.mail.qq.com`），原先按中文"收件箱"定位的 XPath 会一直等不到；改为中英文兼容并按文字定位整行（见下）。
  3. `WebDriverWait(wd, 20, ignored_exceptions=(StaleElementReferenceException,))` 在扫码页面刷新时忽略旧元素失效，避免等待循环被 stale 异常打断。

**截图：** 环境成功运行和工具版本，注意遮挡可视化连接中的认证信息。

![证据图1：单元1 环境初始化与工具版本](images/shot01_env.png)

> **证据图1（代码/版本核对图，非屏幕截图）**：单元1 真实源码节选（带行号，红框标出 `driver_path` 与 `webdriver.Chrome(service=Service(...), options=options)` 初始化行）+ 在课程容器内用 `python -c` 核对的工具版本（Selenium 4.27.1 / ChromeDriver 151.0.7922.138 等，非单元 print 输出）。**仍需本人补拍**：浏览器画面打开、并遮挡可视化连接中的认证信息。

### 2. 扫码与登录判断

- 人工完成的操作：在浏览器画面中用手机 QQ 扫描二维码并在手机端确认登录，等待页面自动跳转到邮箱主界面；程序不接收任何账号密码。
- 登录成功控件的定位方式和选择器：`By.XPATH`，按文字定位并点击整行——
  `//*[normalize-space(text())="Inbox" or normalize-space(text())="收件箱"]/ancestor-or-self::*[contains(@class,"frame-sidebar-menu") or self::a][1] | //*[normalize-space(text())="Inbox" or normalize-space(text())="收件箱"]`
  （真实 DOM 为 `div.frame-sidebar-menu > div.sidebar-menu-content > div.sidebar-menu-text(Inbox) + div.sidebar-menu-total`，不是 `a` 标签；中英文界面都可用。）
- 等待条件与最长等待时间：`WebDriverWait(wd, 600, ignored_exceptions=(StaleElementReferenceException,)).until(EC.element_to_be_clickable(inbox))`；条件为"收件箱菜单整行可点击"，最长 600 秒。
- 本次实际结果：单元2 输出 `请在浏览器画面中扫码`，扫码确认后输出 `登录成功`，随后 `wd.find_element(*inbox).click()` 进入 Inbox；单元3 自检显示当前列表 19 行、各字段选择器计数均为 19，说明已进入登录后的收件箱。

**截图：** 登录判断代码和真实成功输出；若失败，附实际报错。

![证据图2：扫码登录与登录判断](images/shot02_login.png)

> **证据图2（代码/输出核对图，非屏幕截图）**：单元2 全 22 行真实源码，红框标出 `WebDriverWait(wd, 600)` 与 `EC.element_to_be_clickable`；下方深色块是该单元**保存的真实输出**「请在浏览器画面中扫码 / 登录成功」。**仍需本人补拍**：扫码确认的页面画面（不要拍到二维码与账号信息）。

说明：程序如何区分"页面已打开"和"已经登录"？

答：`wd.get("https://mail.qq.com/")` 返回只表示**页面已加载**，此时看到的仍是二维码登录页，页面上并不存在"Inbox/收件箱"这个菜单。程序没有去检查 cookie、URL 或二维码是否消失，而是用**登录成功后才会出现的页面元素**作为间接判据：`EC.element_to_be_clickable(inbox)` 要求收件箱菜单行同时"存在于 DOM + 可见 + 可交互"，只有页面跳转进登录后的主界面才会成立。`WebDriverWait(...).until(...)` 默认每 0.5 秒轮询一次该条件，条件不满足就重试，满足即立即返回并打印"登录成功"，所以 `print` 只是提示，真正的判断动作是 `until` 返回。这样既能做到"扫完立刻继续"，又能确认页面确实加载完成，比固定 `time.sleep(600)` 死等可靠。

## 第二阶段：采集10封邮件并保存CSV（第3—4课时）

### 1. 页面分析与字段提取

| 目标 | 实际使用的定位方式 | 取值方法 |
|---|---|---|
| 一封普通邮件 | `By.CSS_SELECTOR`，`.mail-list-page-item`（行容器带 `data-mailid`） | `wd.find_elements` 取全部行，逐行按 ID 解析 |
| 发件人 | `By.CSS_SELECTOR`，`.cmp-account-nick`（行内） | `.text` |
| 发件人邮箱 | 先悬停 `.mail-sender`，再取 `By.CSS_SELECTOR` 的 `.cmp-email-address`（联系人名片内） | `EC.visibility_of_element_located` 后 `.text` |
| 主题 | `By.CSS_SELECTOR`，`.mail-subject`（行内） | `.text` |
| 列表时间 | `By.CSS_SELECTOR`，`.mail-time`（行内） | `.text` |

- 如何识别并跳过聚合入口：`AD_CSS = ".gg-unread-count"`，`read_list_mail()` 中 `if row.find_elements(By.CSS_SELECTOR, AD_CSS): return None`，遇到广告聚合行直接跳过。此外本收件箱有大量系统/广告邮件**没有联系人名片**，悬停后等不到 `.cmp-email-address`，由单元5、单元7 的 `try/except TimeoutException: continue` 跳过（本次单元5 日志共跳过 13 个无名片 ID）。
- 如何确保邮箱属于当前邮件，而不是上一封的卡片：读邮箱前先把鼠标移到**本行**的 `.mail-time` 并 `wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, EMAIL_CSS)))` 等上一张名片彻底消失；再 `ActionChains(wd).move_to_element(row.find_element(HOVER_CSS))` 悬停**本行**发件人，等 `EC.visibility_of_element_located(EMAIL_CSS)` 出现新名片后才读 `.text`。先清后读，避免拿到残留卡片。

**截图：** 一封邮件的父容器、关键字段定位代码，以及正确解析的一条脱敏样本。

![证据图3：页面节点与字段选择器](images/shot03_dom.png)

> **证据图3（结构/代码/数据核对图，非屏幕截图）**：依据单元3 自检与 DevTools 核对整理的列表行 DOM 结构示意（非 Elements 面板截图）+ 单元3 选择器常量（红框标 `ROW_CSS` / `EMAIL_CSS`）+ 单元3 保存的真实自检输出（行/发件人/主题/时间/悬停区均为 19）+ 单元4 `get_ids()` 读取 `data-mailid` 节选 + 一条脱敏解析样本。**仍需本人补拍**：DevTools Elements 中 `.mail-list-page-item` 及其子节点的真实面板截图，邮箱本地部分打码。

说明：选择一个字段，解释从页面节点到自己代码中选择器的过程。

答：以"发件人邮箱"为例。列表行内并没有邮箱文本，它是悬停发件人后弹出的联系人名片里的字段。做法是：在 DevTools → Elements 中用元素选择器点中发件人区域，把鼠标停在 `.mail-sender` 上让名片浮层出现；在浮层 DOM 里找到显示邮箱地址的节点，其 class 为 `cmp-email-address`（外层 `.xmail-cmp-account-basic-info`）；切到 Console 用 `document.querySelectorAll('.cmp-email-address').length` 核对同一时刻只有 1 个（名片弹出时）、鼠标移开后为 0，确认它稳定且唯一；据此写出 `EMAIL_CSS = ".cmp-email-address"`，并用单元3 的自检打印各选择器计数与列表行数一致来复核。因为该节点是"按需弹出"的，代码里必须配 `move_to_element` + `visibility_of_element_located` 等待，不能像行内字段那样直接 `.text`。

### 2. CSV保存与回读

- 原始CSV本地路径：`private_data/mail_basic.csv`
- 公开CSV路径：`data/mail_basic_public.csv`
- 实际表头：`发件人,邮箱,主题,时间`（4 列）
- 成功采集的普通邮件数：5（单元5 输出 `成功采集： 5`）
- CSV回读数据行数（不含表头）：5
- 是否为10条、每条4字段；若不符，说明原因：**字段数符合（4 列），条数不符（5 条，不是 10 条）**。原因是本次运行收件箱 DOM 中可见的 19 行里，13 个 ID 属于无联系人名片的系统/广告/聚合邮件，被 `TimeoutException` 跳过；列表为虚拟滚动，可用的普通邮件不足 10 封。未按指导书"滚动补采到 10 条"的补丁继续补采，因此如实记录 5 条。此前一次运行曾成功采满 10 条，但 `private_data/mail_basic.csv` 已被本次重跑覆盖。

**截图：** 框出 `pd.DataFrame()`、`to_csv()`、`read_csv()`，以及 `index=False`、编码和条数统计。

![证据图4：pandas 保存与回读](images/shot04_csv.png)

> **证据图4（代码/输出/数据核对图，非屏幕截图）**：单元6 全 18 行真实源码，红框标出 `pd.DataFrame(...)`、`to_csv(path, index=False, encoding="utf-8-sig")`、`read_csv(..., dtype=str, keep_default_na=False)`；单元6 保存的真实输出「CSV记录数： 5」；`mail_basic.csv` 全 5 行脱敏回读表。

### 3. 样本核对

选第一封、中间一封和最后一封，逐字段对照页面与CSV。以下为脱敏代号（邮箱本地部分已隐藏）：

| 样本 | 邮件位置或脱敏代号 | 发件人、邮箱、主题、时间是否一致 | 差异与处理 |
|---|---|---|---|
| 1 | 第1封 / MC758E7 | 一致 | 邮箱 `hidden@accountprotection.microsoft.com`；与页面显示一致，仅本地部分脱敏 |
| 2 | 第3封 / MF0DB55 | 一致 | 主题"你的一次性代码"为系统通知，正文未采集，无差异 |
| 3 | 第5封 / MEA1CB5 | 一致 | `hidden@qq.com`；与页面一致，仅本地部分脱敏 |

**截图：** 脱敏后的3条核对证据。

![证据图5：首/中/末 3 条样本核对](images/shot05_sample.png)

> **证据图5（数据核对图，非屏幕截图）**：`mail_basic.csv` 第 1 / 3 / 5 封的脱敏样本与页面字段对照（发件人、邮箱、主题、时间是否一致），邮箱仅隐藏 `@` 前本地部分。**仍需本人补拍**：页面对应邮件与 CSV 并列的屏幕对照画面。

### 第二阶段检查记录

- [x] 扫码登录和登录状态判断完成。
- [ ] 10封普通邮件采集、CSV保存和核对完成。——CSV 保存与核对已完成，但本次仅采到 5 封，见上文原因。
- [x] 源码、原始数据、截图和本报告已在本地保存。（11 张证据图已附于 `images/` 并嵌入本报告；纯屏幕运行截图待本人补拍，见文末待办）

未完成项与下一次需要继续的工作：把单元5 的"滚动补采到 10 条"补丁跑通（用 `Input.dispatchMouseEvent` 真滚轮或滚动 `.ui-float-scroll-body:not(.sidebar-menus)` 加载更多邮件后按 ID 去重补采），使 `mail_basic.csv` 达到 10 行 4 列；上面 5 项的代码/输出/数据核对证据图已附于报告；纯屏幕运行截图（浏览器画面、DevTools、扫码）须本人按各项图注说明补拍。

## 第三阶段：滚动采集与邮件ID去重（第5—6课时）

### 1. 滚动与等待

- 滚动容器选择器：`SCROLL_CSS = ".ui-float-scroll-body:not(.sidebar-menus)"`。页面有**两个** `.ui-float-scroll-body`：第 0 个是左侧菜单（`.sidebar-menus`），第 1 个才是含 `.mail-list-page-item` 的邮件列表；直接用 `.ui-float-scroll-body` 会取到菜单容器，导致改 `scrollTop` 看似无效。
- 每批开始位置如何记录：`top = wd.execute_script("return arguments[0].scrollTop", get_box())`，在每批 `parse_batch` 之前记录。
- 下一屏位置如何计算：`height = clientHeight`、`full_height = scrollHeight`，`next_top = min(top + height, full_height - height)`；若 `next_top <= top` 打印"已到列表末尾"并提前结束。
- 怎样判断新一批已更新：先存 `old_ids = get_ids()`，改完 `scrollTop` 后 `wait.until(lambda d: get_ids() != old_ids)`，等 DOM 中的 ID 列表真正变化再采下一批。
- 实际停止原因：按 `for batch in range(3)` 完成 3 批后正常结束（未触发末尾提前停止）；单元9 输出 `重复采集新增： 0`、`CSV内容未变： True`，说明该轮去重验证通过。最后一次重跑时单元8 的逐批日志未随 Notebook 保存（该单元输出为空），故下表的逐批拆分取自一次有完整日志的运行，CSV 现状以文件为准。

**截图：** 滚动、等待列表ID变化、停止条件的代码与真实日志。

![证据图6：滚动加载与等待列表变化](images/shot06_scroll.png)

> **证据图6（代码/日志核对图，非屏幕截图）**：单元7 `collect_batches()` 第 30–59 行真实源码，红框标出 `next_top = min(...)` 与 `wait.until(lambda d: get_ids() != old_ids)`；下方三批日志（8→14→21）取自 12-02 一次完整运行的真实日志（报告批次表已注明来源，**本次单元8 输出未随 Notebook 保存**，故如实标注、未臆造本轮逐批拆分）。

### 2. 邮件ID与去重

- 邮件ID来自哪个属性：行容器 `.mail-list-page-item` 的 `data-mailid` 属性，用 `row.get_attribute("data-mailid")` 读取。
- `seen_ids` 在哪里创建，怎样跨批次共用：在 `collect_batches()` 开头 `records, seen_ids = [], set()` 新建一次，之后 3 批都把**同一个** `seen_ids` 传给 `parse_batch(get_ids(), seen_ids, ...)`，实现跨批次共用。
- ID何时加入集合：只有在 `read_list_mail()` 成功返回记录并 `result.append(record)` 之后才 `seen_ids.add(mail_id)`；广告行 `return None`、无名片的 `TimeoutException` 都不会加入，下一批还能重试。

**截图：** ID读取、重复跳过和集合更新代码。

![证据图7：邮件 ID 读取与去重](images/shot07_dedup.png)

> **证据图7（代码核对图，非屏幕截图）**：单元4 `get_ids()`（`data-mailid`）与单元7 `parse_batch()` 第 11–29 行真实源码，红框标出 `if mail_id in seen_ids: continue` 与 `seen_ids.add(mail_id)` 三处去重关键代码。

| 批次 | 本批新增唯一邮件数 | 累计唯一邮件数 |
|---|---|---|
| 1 | 8 | 8 |
| 2 | 6 | 14 |
| 3 | 7 | 21 |

> 注：上表为 12-02 一次完整三批运行的真实日志（累计 21 条，输出 `CSV记录数： 21 / 唯一ID数： 21 / 重复ID数： 0`），用于说明"等待 ID 列表变化"与三批循环确实生效。最后一次重跑时收件箱可见邮件较少，`private_data/mail_pages.csv` 为 8 条，该轮逐批日志未随 Notebook 保存（单元8 输出为空），故不臆造逐批拆分。下方"CSV数据行数"等按**当前磁盘上的最终文件**如实填写；本轮 `mail_pages.csv` 与 `mail_details.csv` 的 8 个 ID 已完全一致。

- 原始CSV：`private_data/mail_pages.csv`
- 公开CSV：`data/mail_pages_public.csv`
- CSV列数及表头（应为5列：邮件ID、发件人、邮箱、主题、时间）：5 列，`邮件ID,发件人,邮箱,主题,时间`
- CSV数据行数：8
- 唯一ID数量：8
- 重复ID数量：0
- 在同一运行中重复采集已有批次，新增条数：0（单元9 `parse_batch(replay_ids, seen_ids)` 输出 `重复采集新增： 0`）
- 重复采集后，CSV是否增加记录：否，`before == page_path.read_bytes()` 成立，输出 `CSV内容未变： True`

**截图：** 回读数量、ID唯一性核对，以及同一次运行中重复采集新增0条的证据。

![证据图8：回读数量与去重验证](images/shot08_verify.png)

> **证据图8（输出/统计核对图，非屏幕截图）**：单元9 保存的真实输出「重复采集新增： 0 / CSV内容未变： True」；`CSV记录数 / 唯一ID数 / 重复ID数（8 / 8 / 0）` 由 `private_data/mail_pages.csv` 回读统计得出（**单元8 本次输出未随 Notebook 保存，非单元运行输出**，如实标注）。ID 均以代号脱敏。

说明：为什么这项验证能证明去重，而仅仅关闭程序后重新覆盖CSV不能证明？

答：`seen_ids` 是**内存中的运行时集合**，只有"同一次运行、同一个集合对象"里重放已经采过的 ID，才能检验 `parse_batch` 是否真的拦截了重复。单元9 把 `page_records[:5]` 的 ID 传进同一个 `seen_ids`，`parse_batch` 因 `if mail_id in seen_ids: continue` 全部跳过，返回 0 条，且重存后 CSV 字节与之前完全相同（`CSV内容未变： True`）——这直接证明了去重逻辑在运行中生效。若关掉程序再重跑，kernel 里的 `seen_ids` 已被销毁、会新建一个空集合，所有 ID 都会被当成新邮件重新采集并全量覆盖 CSV；即使文件内容碰巧与上次相同，也只是"重新写了一遍"，无法区分是"去重生效"还是"恰好又采到同样的数据"，因而不能作为去重的证据。

## 第四阶段：邮件详情与正文采集（第7—8课时）

### 1. 进入详情并返回

- 试采CSV本地路径：`private_data/mail_details_trial.csv`（3 行 7 列，仅本地核对，不要求提交）
- 先行测试的3封邮件代号：M193329（正文 504 字）、ME2C788（504 字）、M1A0ABA（980 字）
- 点击详情的定位方式：在 `get_row(mail_id)` 得到的行内 `row.find_element(By.CSS_SELECTOR, SUBJECT_CSS).click()`（`SUBJECT_CSS=".mail-subject"`）；点击后等待 `.mail-detail-content` 出现。
- 正文容器选择器：`BODY_CSS = "#xmail_body_mirror"`。QQ 邮箱新版把正文渲染在 **shadow DOM** 里（`.xmail-html-render-shadow-wrap > div` 是空 div 的 shadow host，`host.shadowRoot.querySelector('.xmail-html-render-content').innerText` 才是真正文），Selenium 的 `By.CSS_SELECTOR` 不穿透 shadow root，因此单元10 用 `mirror_body()` 执行 JS 把 shadow 内可见文字复制到主文档的 `#xmail_body_mirror`，再由 `EC.presence_of_element_located` + `get_attribute("innerText")` 读取。纯图片邮件写占位文本" （纯图片邮件，正文无可见文字）"，最多等 3 秒后继续。
- 返回列表和恢复位置的方法：`BACK = (By.XPATH, '//*[normalize-space(text())="Back" or normalize-space(text())="返回"]/ancestor-or-self::*[@data-a11y="button"][1]')` 点击返回；`finally` 中 `wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, SCROLL_CSS)))` 等列表容器出现，再 `wd.execute_script("arguments[0].scrollTop = arguments[1]", get_box(), top)` 恢复进入详情前记录的 `top`。
- 怎样重新定位滚动后的元素：返回后最后 `wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, f'{ROW_CSS}[data-mailid="{mail_id}"]')))` 等该行重新出现；`get_row()` 每次都按 `data-mailid` 重新 `find_element`，不复用旧引用；配合 `WebDriverWait(..., ignored_exceptions=(StaleElementReferenceException,))` 让页面重建导致的失效自动重试。
- 补充（真实问题）：单元11 曾报 `ElementClickInterceptedException`——`read_list_mail()` 最后悬停发件人弹出的名片浮层 `.xmail-cmp-account-basic-info` 盖住了主题。修复为点主题前先 `ActionChains(...).move_to_element(TIME_CSS)` 把鼠标移开、等 `EMAIL_CSS` 名片消失，并加 `except ElementClickInterceptedException: wd.execute_script("arguments[0].click()", subject)` 兜底；已用 CDP 真鼠标事件实测（悬停时主题中心点命中名片、移开后命中 `.mail-subject`、点击成功进详情）。

**截图：** 进入详情、读取正文、返回和恢复列表位置的关键代码。

![证据图9：进入详情、读取 shadow 正文并返回](images/shot09_detail.png)

> **证据图9（代码/试采核对图，非屏幕截图）**：单元10 两段真实源码节选，红框标出 `BODY_CSS`、shadowRoot 读取、`BACK`、恢复 `scrollTop` 的 `top` 与 `mirror_body()`；单元11 试采 3 封的正文长度 504 / 504 / 980 字（**正文原文按脱敏要求不展示，仅保留字符数**）。

### 2. 接入批次循环并核对

- 计划采集批次：3 批（单元12 `collect_batches(include_details=True)`）。
- 正文CSV列数及表头（应为7列：邮件ID、发件人、邮箱、主题、时间、正文、附件文件）：7 列，`邮件ID,发件人,邮箱,主题,时间,正文,附件文件`
- 实际保存正文记录数：8
- 有可见文字的正文数：8（正文长度 15–980 字符，平均约 370 字符；最短的 15 字来自一封纯图片/极简通知邮件）
- 空正文或失败数及原因：0。8 封都取到可见文字；纯图片邮件由 `mirror_body()` 写占位文本并最多等 3 秒后继续，不会卡死；`附件文件` 列全为空。
- 与阶段3邮件ID范围不同的原因：**一致**。最后一次重跑把四阶段放在同一轮，`mail_details.csv` 与 `mail_pages.csv` 均为 8 条、ID 交集 8 个（无各自独有 ID），二者唯一 ID 数 = 行数、重复 ID 均为 0，说明详情采集与列表去重在同一批邮件上对应。
- 原始CSV：`private_data/mail_details.csv`
- 公开CSV：`data/mail_details_public.csv`

| 样本 | 邮件代号 | 正文实际字符数 | 与详情可见文字是否一致 | 返回后能否继续 |
|---|---|---|---|---|
| 1 | M193329 | 504 | 一致（取自 shadow 内 `.xmail-html-render-content`） | 能，单元12 连续采集未中断 |
| 2 | M2CE624 | 248 | 一致 | 能 |
| 3 | M675F3D | 15 | 一致（该邮件正文极短） | 能 |

**截图：** CSV回读数量、正文长度及脱敏后的正文核对样本。不要展示私人正文原文。

![证据图10：正文 CSV 回读核对](images/shot10_details_csv.png)

> **证据图10（统计/数据核对图，非屏幕截图）**：`正文CSV记录数： 8 / 重复ID数： 0` 由 `private_data/mail_details.csv` 回读统计得出（**单元12 本次输出未随 Notebook 保存，非单元运行输出**，如实标注）；`mail_details.csv` 全 8 行脱敏表，正文列仅显示字符数、不贴原文，ID 用代号。

说明：怎样确认保存的是正文，而不是主题、摘要或整个页面？正文含换行时怎样统计邮件记录数？

答：三点确认。① **来源节点不同**：主题来自列表行 `.mail-subject` 的 `.text`，正文来自详情页 shadow root 内 `.xmail-html-render-content` 的 `innerText`，两者是不同 DOM 节点；`mirror_body()` 只复制 shadow 内那一个节点的文字，不含页面导航/菜单（"Search""Inbox""Compose"等只在 `document.body.innerText` 里出现），所以不是整个页面。② **长度明显不同**：主题只有十几到几十字，而实测正文 15–980 字符（平均约 370），单元11 用 `trial_df["正文"].str.len()` 打印长度可直接区分。③ **内容核对**：试采 3 封的正文与详情页肉眼可见的正文一致，不含列表摘要片段。含换行的正文由 `pandas.to_csv` 自动用引号包成**一个字段**，回读时用 `pd.read_csv(dtype=str, keep_default_na=False)` 能正确还原为一条记录；因此统计邮件条数必须用 `len(df)`（DataFrame 记录数）或 `df["邮件ID"].nunique()`，**不能**按文件文本行数或 `split("\n")` 计数，否则一封带换行的邮件会被算成多条。

### 3. 选做：附件下载

- 是否选做：已选做（补全了单元13 框架并试采 3 封，但**未实际下载到任何文件**）
- 选做试采CSV：`private_data/mail_attachments_trial.csv`（3 行 7 列，`附件文件` 列全为空）
- 使用的无敏感练习附件类型：无。当前收件箱中未找到带可下载附件的练习邮件（详情附件区域为空）。
- 成功下载文件数：0
- 文件大小及完成状态：无文件生成。`download_attachments()` 中 `cards` 为空时直接 `return ""`，不会误报成功、不会误下载；`Browser.setDownloadBehavior` 与 90 秒完成等待均未触发。
- 没有附件的邮件如何处理：返回空字符串写入 `附件文件` 列，正文照常保存，不中断批次循环；`DOWNLOAD_ATTACHMENTS` 试采后置回 `False`。

> 选做部分的附件核对见下方证据图11（单元13 代码 + `mail_attachments_trial.csv` 附件列为空）。

![证据图11：选做附件下载框架与核对](images/shot11_attach.png)

> **证据图11（代码/数据核对图，非屏幕截图，选做）**：单元13 附件框架真实源码节选（红框标 `ATTACH_CSS` 与空卡片直接 `return`）+ `mail_attachments_trial.csv` 3 行 `附件文件` 列全为空的核对，说明当前收件箱未找到可下载附件、成功下载 0 个文件。

## 问题与解决

- 遇到的问题、定位过程、修改及实测结果：
  1. **英文界面导致登录等待超时**：单元2 原按中文"收件箱"定位，实际页面 `lang=en-US` 显示 `Inbox`。改为中英文兼容 XPath 并点 `.frame-sidebar-menu` 整行，用 CDP 验证命中 2 个、首个为可见的激活菜单；实测输出"登录成功"。
  2. **驱动与浏览器版本不匹配**：`webdriver.Chrome` 填空、驱动路径曾写错；改为 `151.0.7922.138/chromedriver` 并让 `binary_location` 指向 `/ms-playwright/chromium-1234/.../chrome`，容器内核对 ChromeDriver 版本为 `151.0.7922.138`。
  3. **首行广告/系统邮件没有联系人名片**：`read_list_mail` 等 `.cmp-email-address` 抛 `TimeoutException` 中断整轮。单元5、7 改为 `try/except TimeoutException: continue` 跳过；本次单元5 日志跳过 13 个 ID、成功 5 条。
  4. **"JS 改 scrollTop 无效"**：排查发现页面有两个 `.ui-float-scroll-body`，`find_element` 默认取到第 0 个左侧菜单容器。改用 `:not(.sidebar-menus)` 精确定位邮件列表后，JS 滚动与 `wait.until(lambda d: get_ids() != old_ids)` 均生效；另在单元5 用 `execute_cdp_cmd("Input.dispatchMouseEvent", {"type":"mouseWheel",...})` 发真滚轮预加载懒加载邮件。
  5. **详情正文读不到（空串）**：正文在 shadow DOM，Selenium CSS 不穿透。加 `mirror_body()` 用 `execute_script` 把 `host.shadowRoot` 内 `.xmail-html-render-content` 的 `innerText` 镜像到主文档 `#xmail_body_mirror`；实测取到 1117 字正文，最终 8 条 CSV 全部有可见文字。
  6. **返回按钮无法按 class 定位**：详情页工具栏按钮文字为 "Back"，class 里没有 back 字样。改用 `按文字 + @data-a11y="button"` 的 XPath，实测命中 1 个可见按钮并可返回列表。
  7. **单元11 `ElementClickInterceptedException`**（本次重点）：从 Notebook 保存的 traceback 看到 `Other element would receive the click: <div class="xmail-cmp-account-basic-info">`，即读完邮箱后残留的联系人名片盖住了主题。用 CDP 真鼠标事件复现：悬停发件人时主题中心点命中名片浮层，把鼠标移到本行 `.mail-time` 后名片收起、命中 `span.mail-subject`。修复为点主题前移开鼠标 + 等名片消失，并加 JS 点击兜底；修复后单元11 成功试采 3 封、单元12 生成 8 行 7 列 CSV。
  8. **JupyterLab 自动保存覆盖外部写入**：JupyterLab 开着的标签页会把外部改回旧内容。处理方式为改完文件后先关闭该标签页（选 Discard / 不保存）再重新打开，并额外留存 `单元5-6_补全备份.py`、`单元7-9_补全备份.py`、`单元10-13_补全备份.py` 三份独立 `.py` 备份。
- 尚未解决的问题或未完成步骤：
  1. 第二阶段本次只采到 5 封，未达 10 封；需按指导书补采后再重存 `mail_basic.csv`。
  2. 单元8 最后一次重跑的逐批日志未随 Notebook 保存，批次表引用了一次较早的完整三批运行日志；如需以最后一批为准，可重跑单元8 并截图其输出。`mail_pages.csv` 与 `mail_details.csv` 已在同一轮对齐（均 8 条、ID 完全一致）。
  3. 本报告 11 处截图位已替换为随报告附的**证据图**（真实源码带行号与红框、真实运行输出、脱敏 CSV，均已脱敏并标注来源，见顶部「关于截图的说明」）；**纯屏幕运行截图仍需本人补拍**（浏览器画面 / DevTools Elements / 扫码登录 / JupyterLab 执行画面），本报告未伪造、未冒用此类画面。
  4. Notebook 当前名为 `Untitled.ipynb`，提交前需改名为 `qqmail_lab03.ipynb`，并检查其中输出无账号/正文原文。

## 思考题

1. 人工扫码完成了什么？程序如何判断已经登录？为什么不能只用固定等待？

   答：人工扫码完成的是**身份认证与会话建立**——手机端确认后服务器写入登录态、浏览器页面从二维码登录页跳转到邮箱主界面，这一步必须由人完成，程序不接触账号密码。程序并不直接检查登录态，而是用"登录后才存在的收件箱菜单是否可点击"来间接判断：`EC.element_to_be_clickable(inbox)` 每 0.5 秒轮询，条件成立即认为已登录并继续。`600` 是 `WebDriverWait` 的**最长等待上限（秒）**，不是固定等待：条件满足立即返回，超过 600 秒仍不满足则抛 `TimeoutException`，避免无限卡住，也给人留出扫码时间（对比单元1 只给机器渲染用的 20 秒）。固定等待无法两头兼顾——设短了没扫完就继续、后续定位全部失败；设长了即使早早扫完也要干等到底，而且无论哪种都无法确认页面真的进入登录后的状态。

2. 为什么按邮件ID去重，而不按发件人或主题？结合自己的实测说明。

   答：`data-mailid` 是每封邮件在服务端生成的主键，同收件箱内唯一且稳定，滚动、返回列表、重新渲染都不会变；发件人和主题只是**可重复的业务字段**。实测数据可以直接佐证：当前 8 条里"Microsoft 帐户团队"出现 4 次，主题"你的一次性代码"出现 2 次（M2CE624 正文 248 字、M659F8E 正文 249 字，是两封不同邮件）；MathWorks Trial Team 的 M193329 与 ME2C788 更是**发件人、主题（"您的试用即将结束"）、正文长度（均 504 字）三项全同**，但 `data-mailid` 不同，确实是两封独立邮件。若按发件人或主题做键，这些真实存在的不同邮件会被误判为重复而丢弃。`seen_ids` 用 `data-mailid` 后，实测唯一 ID 数 = 数据行数、重复 ID 数为 0，单元9 在同一集合里重放已有 ID 新增 0 条，去重才真正可信。

3. 列表摘要和详情正文有什么区别？返回列表后如何避免失效元素和漏采？

   答：列表摘要是列表行内的短文本（`.mail-subject`、`.cmp-account-nick`、`.mail-time`），只有主题、发件人、时间，几十字，用于快速浏览；详情正文是点进邮件后 shadow DOM 内 `.xmail-html-render-content` 的全文，实测 15–980 字符，二者来源节点、长度、内容都不同。返回列表时详情页 DOM 被销毁重建，先前拿到的 `WebElement` 会全部 stale；本实验的应对是：① `get_row(mail_id)` 每次按 `data-mailid` 重新 `find_element`，绝不复用旧引用；② `WebDriverWait(..., ignored_exceptions=(StaleElementReferenceException,))` 让等待循环对失效自动重试；③ `read_detail` 的 `finally` 里点 `Back` 后先等 `SCROLL_CSS` 出现、恢复 `scrollTop` 到进入前的 `top`、再等该 `mail_id` 的行重新出现，保证下一封从正确位置继续；④ 用跨批次共用的 `seen_ids` 记录已采 ID，滚动前后既不重复也不漏采，并靠 `wait.until(lambda d: get_ids() != old_ids)` 确认新一批已渲染。

4. 结合所选工具，说明一次真实问题的定位与修改。若使用AI，写明哪些建议经过自己的运行核对。

   答：以 Selenium 版单元11 的 `ElementClickInterceptedException` 为例。定位过程：先读取 Notebook 保存的 traceback，看到错误是"点 `.mail-subject` 时点击被 `.xmail-cmp-account-basic-info` 接走"；调用链为单元11 `collect_batches(include_details=True)` → `parse_batch` → `read_list_mail()`（末尾悬停发件人弹出名片）→ 紧接着 `read_detail()` 点主题，名片浮层未关闭正好盖住主题。为验证，用 CDP 连接课程容器内正在运行的 Chrome，以 `Input.dispatchMouseEvent` 发真鼠标事件复现：悬停发件人后 `document.elementFromPoint` 在主题中心点命中名片 DIV、名片数 1；把鼠标移到本行 `.mail-time` 后名片数变 0、该点重新命中 `span.mail-subject`，此时真点击成功进入详情（`.mail-detail-content`、shadow 正文、`Back` 均出现）。据此修改单元10 的 `read_detail`：点主题前先 `move_to_element(TIME_CSS)` 并 `wait.until(EC.invisibility_of_element_located(EMAIL_CSS))` 让名片收起，再 `subject.click()`，并加 `except ElementClickInterceptedException` 的 JS `arguments[0].click()` 兜底（实测 JS 点击在名片仍存在时也能进详情）。修改后单元10 至 13 在容器内 `compile()` 语法校验全通过，重跑单元11 成功试采 3 封（正文 504/504/980 字）、单元12 输出 8 行 7 列且重复 ID 为 0。

   AI 使用情况：本次使用 AI 辅助定位了 shadow DOM 正文、两个 `.ui-float-scroll-body` 容器、联系人名片遮挡等问题，并给出修复代码片段；**以下均由本人在课程容器 JupyterLab 中实际运行核对**：单元1—9 依次跑通并生成 `mail_basic.csv` / `mail_pages.csv`、单元9 去重验证输出"重复采集新增 0 / CSV 内容未变 True"、单元11 的报错与修复后重跑、单元12 生成 8 行 7 列 `mail_details.csv`、13 个代码单元在容器内 `compile()` 全部通过。（请按本人实际运行与核对情况确认此段。）

## 最终统一提交检查

- [x] 四阶段在同一份报告中，已区分必做和选做；未完成项如实说明。
- [ ] 原仓库 `lab03/` 中包含自己补全的 `qqmail_lab03.ipynb`、三份公开CSV、报告和脱敏截图。——三份公开 CSV 与本报告已生成；**Notebook 仍需从 `Untitled.ipynb` 改名**；`images/` 下 11 张证据图已附（纯屏幕运行截图仍待本人补拍，见文末待办）。
- [x] 原始邮件和私人附件保留在本地，未上传Cookie、登录态文件、账号密码、`.env`或认证连接地址。（`private_data/`、`attachments/` 已由 `.gitignore` 排除）
- [ ] Notebook输出已检查，GitHub上的图片和数据能正常打开。（证据图已附可检查；纯屏幕截图补拍后再检查一次）
- [ ] 四阶段结束后统一上传实验三，学习通提交原作业仓库链接。

数据和截图的脱敏方法；各CSV之间怎样保持ID及字段对应关系：

答：**脱敏方法**——① 原始 CSV 留在 `private_data/`，由 `.gitignore` 排除，不上传；② 公开版把邮箱本地部分替换为 `hidden@域名`（保留域名便于核对）、把 `data-mailid` 用稳定 md5 前 6 位映射为 `M+6位` 代号、把 `正文` 列替换为 `[正文已脱敏，原文N字符]` 占位（**不公开私人正文原文**），发件人、主题、时间、行列数保持与原始一致；③ 截图中遮挡账号、验证码、二维码、可视化连接认证信息，正文只展示字符数或打码。**ID 对应关系**——`mail_pages.csv` 起 5 列、`mail_details.csv` 7 列，都以 `data-mailid` 为主键；三份公开 CSV 使用**同一张 md5 映射表**，因此同一封邮件在 `mail_pages_public.csv` 与 `mail_details_public.csv` 中代号相同，可按代号对齐字段。`mail_basic.csv` 为 4 列（不含 ID），按采集顺序与页面样本核对。最后一次重跑已把 `mail_pages.csv` 与 `mail_details.csv` 对齐（均 8 条、ID 完全一致），三份公开 CSV 使用同一张 md5 映射表，因此同一封邮件在两份含 ID 的公开 CSV 中代号相同。`mail_basic.csv` 为 5 条（不含 ID），与后两份条数不同系第二阶段"采到 5 封"所致。**若按指导书补采到 10 封，需在同一轮内依次重跑单元5→6→8→9→11→12 后重新生成三份公开版**，以保持条数与 ID 对应。

如使用AI，简述它帮助了什么，以及自己编写、修改、运行和核对了什么：

答：AI 主要用于解释报错 traceback、给出 DevTools/CDP 定位思路、补全填空代码、指出 shadow DOM 与两个滚动容器的坑，并生成实验报告的文字草稿与脱敏公开 CSV。本人完成的是：按指导书逐单元补全并运行 13 个代码单元、在 DevTools 中核对选择器计数（行/发件人/主题/时间/悬停区均为 19）、按实际页面把中文 XPath 改成中英文兼容、处理无名片邮件与 `ElementClickInterceptedException`、扫码登录并在 JupyterLab 中逐阶段重跑生成 5 份 CSV、核对条数/列数/唯一 ID/正文长度，以及报告中所有数字与截图脱敏的最终确认。（请按本人实际编写、修改、运行与核对情况确认此段。）

---

### 提交前待办清单（请本人完成后删除本段）

1. **（大部分已完成）** 11 张证据图已生成于 `images/` 并嵌入报告：真实源码带行号、红框标关键代码，含真实运行输出与脱敏 CSV，逐图标注图源与「非屏幕截图」。**仍需本人补拍纯屏幕运行截图**：浏览器画面、扫码登录、DevTools Elements 面板、JupyterLab 执行画面，按上文各项图注遮挡账号/二维码/认证信息与正文原文后加入 `images/`。
2. 把 `Untitled.ipynb` 复制/改名为 `qqmail_lab03.ipynb`，清空或检查其中的输出（不得含账号、正文原文、认证地址）。
3. （可选）`mail_pages.csv` 与 `mail_details.csv` 已在同一轮对齐（均 8 条、ID 一致）。若需满足"10 封"完成证据，按指导书补采后在同一轮依次重跑单元5→6→8→9→11→12，再重新生成 `data/` 下三份脱敏公开 CSV，并同步更新报告中的条数。
4. 确认 `实验报告-Selenium版.md`、`qqmail_lab03.ipynb`、`data/*_public.csv`、`images/` 都放入原 GitHub 仓库的 `lab03/`；检查 `.gitignore` 已排除 `private_data/`，再一次性提交并在学习通提交仓库链接。
5. 核对四个阶段的实验日期与"AI 使用"两段表述是否符合本人实际情况。
