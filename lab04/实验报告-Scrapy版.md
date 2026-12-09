# 实验四报告：古诗词采集（Scrapy版）

- 班级：数据1241
- 姓名：蒋石涛（第2组；同组：蒋恩姚 112404260128、许宣 112404260126、沈昊辉 112404260123）
- 学号：112404260122
- 实验总学时：4课时（每阶段1课时）
- 第1课时实验日期：2026-12-08
- 第2课时实验日期：2026-12-08
- 第3课时实验日期：2026-12-08
- 第4课时实验日期：2026-12-08
  - 说明：四个阶段在课程环境中同一天连续完成，故四课时日期相同，以各阶段日志时间戳为准。
- Python、Scrapy、MySQL实际版本：Python 3.12.3；Scrapy 2.19.0；MySQL Server 8.4.11
- GitHub原作业仓库链接：https://github.com/JSTSO/bigdata-collection-labs-112404260122

对应[实验指导书](实验指导书-Scrapy版.md)。四阶段填写这一份报告，最后统一提交。截图放入 `images/`，显示文件名或Notebook单元位置，框出关键代码并用2—3句话解释。只填写真实结果；未完成时填写实际报错和原因。连接密码及认证信息打码。

## 第一阶段：建立工程、分析列表（第1课时，单元1—3）

### 1. 环境与工程

- 启动方式：Docker Desktop 启动课程环境 → 运行 `start-course.bat` 打开 JupyterLab → Launcher 新建 Terminal；MySQL 用 `start-mysql.bat` 启动（第四阶段）。全部命令在课程容器 Terminal 中执行，不在 Windows 本机装 Scrapy。
- Terminal中实际工作目录：`/home/pwuser/workspace/lab04/shici`
- `scrapy.cfg` 的位置：`/home/pwuser/workspace/lab04/shici/scrapy.cfg`（工程根目录；内层 `shici/` 是 Python 包）
- 工程名与爬虫名：工程名 `shici`，爬虫名 `tangshi`（`TangshiSpider.name = "tangshi"`）
- `scrapy list` 的结果：`tangshi`

**截图：** 版本、工程目录和爬虫名称。

![单元1 版本、工程目录与 scrapy list](images/01_环境与工程.png)

图 `images/01_环境与工程.png` 显示 `python --version` 为 3.12.3、`scrapy version` 为 2.19.0，`ls` 能看到 `scrapy.cfg`、`data`、`logs`、内层 `shici` 四项；`scrapy list` 输出唯一的爬虫名 `tangshi`。这些信息确认工程建立成功、当前目录正确，Scrapy 能识别到爬虫，是后续所有阶段的前提。

### 2. 网页分析与列表解析

| 目标 | HTML位置或属性 | 实际使用的XPath | 为什么这样写 |
|---|---|---|---|
| 一首诗的节点 | `div.typecont` 容器内的 `span`，每首诗占一个 `span` | `//*[@id='html']/body/div[2]/div/div[2]/div[1]/span`（末尾 `[:10]` 取前10首） | 教学站每首诗是列表容器里的一个 `span`；用浏览器验证的绝对路径稳定命中，切片 `[:10]` 控制采集范围为前10首 |
| 名称 | 当前 `span` 内 `<a>` 的文本 | `./a/text()` | 诗名是 `span` 子节点 `<a>` 的文字；`./` 表示只在当前节点内取，避免取到别的诗 |
| 作者 | 当前 `span` 的直接文本（括号里） | `./text()`，再 `.replace("(","").replace(")","")` | 作者不在 `<a>` 里，而是 `span` 的直接文本节点，形如 `(元稹)`；取到后去掉两侧括号 |
| 详情链接 | 当前 `span` 内 `<a>` 的 `href` 属性 | `./a/@href`，得到相对链接后再拼 `"http://www.bspider.top" + url` | 链接保存在 `<a>` 的 `href` 属性（用 `@href` 读取），值是相对路径，需补域名才能请求 |

- 列表页实际地址、状态或跳转：`http://www.bspider.top/gushiwen/ts`，访问时自动补末尾 `/` 跳转，属正常；本轮实测 HTTP 200，页面约 41KB。
- 本轮找到的节点数：10（`列表节点数： 10`）。
- 为什么作者不能用 `a/text()` 提取：真实节点是 `<a>行宫</a>(元稹)`，作者 `(元稹)` 在 `<a>` 标签**外面**，是 `span` 的直接文本。若用 `a/text()` 只能取到诗名"行宫"，取不到作者；因此作者必须用 `./text()` 从 `span` 的直接文本节点取，再去掉括号。
- 为什么字段提取用 `row.xpath()` 而不是从整张页面重新取第一条：循环里 `row` 是当前这首诗的节点，用 `row.xpath("./...")` 取的是"这一首"的诗名和作者；若每次从整张 `response` 取，会用同一条 XPath 反复取到页面上第一条（行宫），导致10条数据全是同一首诗。`[:10]` 与 `row.xpath()` 配合才能保证每首诗取到各自的数据。

**截图：** 一个真实HTML节点、关键XPath和10组名称作者输出。

![单元2-3 列表分析、XPath 与输出](images/02_列表分析与输出.png)

图 `images/02_列表分析与输出.png` 顶部是浏览器里"行宫"的真实 HTML 节点（红框标出三条关键 XPath），下方是爬虫终端输出：节点数 10，以及10组"诗名 作者"（行宫 元稹、登鹳雀楼 王之涣……哥舒歌 西鄙人）。作者用 `./text()` 而非 `a/text()` 的原因如上表所述；输出与网页逐条一致，说明列表解析正确。

## 第二阶段：列表数据与CSV（第2课时，单元4—6）

### 1. Item与输出

- Item中声明的字段：`name`、`author`、`content`、`url`（均用 `scrapy.Field()` 声明）。
- 本阶段实际赋值的字段：仅 `name`、`author`；`content` 留到第三阶段，`url` 按指导书声明但不填不导出。**声明字段不等于已有值**。
- `yield item` 所在位置：`parse()` 方法内 `for row in rows:` 循环的末尾，每循环一首输出一条 Item。
- 解释 `print()` 和 `yield` 的区别：`print(item)` 只是把内容打印到终端给人看，Scrapy 收不到数据；`yield item` 才会把结构化数据交给 Scrapy 引擎，供 Feed 导出器写入 CSV 或管道处理。`yield` 写在循环里，每次产出一条，不会像 `return` 那样在第一首时就结束整个函数。

**截图：** Item定义和输出代码。

![单元4-5 Item定义与 yield](images/03_Item与yield.png)

图 `images/03_Item与yield.png` 上半部分是 `items.py`：`ShiciItem` 用 `scrapy.Field()` 声明四个字段；下半部分是 `tangshi.py` 里新建 `item = ShiciItem()`、分别填 `name`/`author`，红框标出循环末尾的 `yield item`。这一阶段把第一阶段的 `print()` 换成结构化 Item 输出，为导出 CSV 做准备。

### 2. CSV保存与回读

- 实际运行命令：
  ```bash
  scrapy crawl tangshi -O data/tangshi_list.csv -s FEED_EXPORT_FIELDS=name,author -s FEED_EXPORT_ENCODING=utf-8-sig -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase2.log
  ```
- CSV路径：`/home/pwuser/workspace/lab04/shici/data/tangshi_list.csv`
- 编码与表头顺序：UTF-8 BOM（`utf-8-sig`，便于表格软件识别中文）；表头顺序 `name,author`。
- CSV回读记录数（不含表头）：10。
- 缺失数量与不同名称数量：`name`、`author` 两列缺失数均为 0；不同诗名数量 `nunique() == 10`（无重复）。
- `phase2.log` 的 `item_scraped_count`：`'item_scraped_count': 10`。

| 样本 | 诗名 | 作者 | 与网页是否一致 | 差异与处理 |
|---|---|---|---|---|
| 第一条 | 行宫 | 元稹 | 一致 | 无差异 |
| 中间一条 | 鹿柴 | 王维 | 一致 | 无差异 |
| 最后一条 | 哥舒歌 | 西鄙人 | 一致 | 无差异 |

**截图：** 实际表头、pandas回读结果及统计。

![单元6 CSV导出与回读统计](images/04_CSV回读统计.png)

图 `images/04_CSV回读统计.png` 显示导出命令、`phase2.log` 的 `item_scraped_count: 10`，以及 Notebook"列表CSV核对"单元用 `pd.read_csv(..., encoding="utf-8-sig")` 回读的结果：10行、`name,author` 两列、各列缺失数 `{'name': 0, 'author': 0}`，四条 assert 全部通过。红框强调 `len(list_df) == 10`。抽查首、中、末三条与网页一致。

## 第三阶段：详情请求与正文（第3课时，单元7—9）

### 1. 请求与数据传递

- 一条真实相对链接：`/gushiwen/ts/shiwenv_45c396367f59`（"行宫"的详情链接）。
- 补全后的实际请求地址：`http://www.bspider.top/gushiwen/ts/shiwenv_45c396367f59`。
- Request中meta的键名和保存的对象：键名 `kk`（自定义），保存的是当前这首诗已填好 `name`、`author` 的 `ShiciItem` 对象，即 `meta={"kk": item}`。
- callback指定的方法：`self.parse_detail`（定义在同一个 `TangshiSpider` 类中）。
- 接收Item的位置：`parse_detail()` 方法开头 `item = response.meta["kk"]`。
- 为什么callback后面不加括号：`callback=self.parse_detail` 是把函数**对象**交给 Scrapy，等详情响应回来再由 Scrapy 调用；加括号 `self.parse_detail()` 会立刻执行函数并把返回值当作 callback，语义错误。
- 为什么不能用一个全局变量保存"当前诗名"：10个详情请求是并发发出、异步返回的，完成顺序与列表顺序不一定相同。若用全局变量记录"当前诗名"，响应回来时全局变量可能已被循环改到最后一首，导致诗名与正文错配。让每条 Request 用 `meta` 携带自己的 Item，才能一一对应。
- 本阶段在哪里输出完整Item，列表回调中原有的 `yield item` 怎样处理：完整 Item 只在 `parse_detail()` 末尾输出一次；**删除**第二阶段列表 `parse()` 末尾的 `yield item`，改为 `yield scrapy.Request(...)`。否则会同时输出"只有名称作者"和"含正文"两组共20条记录。

**截图：** 发出Request、传递meta、接收meta及输出Item的代码。

![单元7-8 Request与meta传递](images/05_Request与meta.png)

图 `images/05_Request与meta.png` 红框标出 `parse()` 里 `yield scrapy.Request(url, meta={"kk": item}, callback=self.parse_detail)`，以及 `parse_detail()` 里 `item = response.meta["kk"]` 和末尾 `yield item`。发送时键名 `kk` 与接收时一致，Item 借此从列表页传到详情页；完整 Item 只在详情回调输出一次。

### 2. 正文与JSON核对

- 正文XPath：`string(//div[@class='contson'])`。
- 使用 `string(...)` 的原因：详情页正文里有多个 `div.contson`（含推荐诗词），且诗句被 `<br>` 分成前后两段。若用普通 `//div[@class='contson']/text()` 只能取到 `<br>` 前半段；`string()` 把该节点及其所有后代的文字拼成一个完整字符串，能拿到 `<br>` 前后的完整诗句。实测多个 `contson` 时 `string()` 取第一个，正好是目标诗正文。
- 正文清洗去掉哪些字符，保留哪些内容：用 `.replace("\n","").replace(" ","")` 去掉换行符和空格；保留诗句标点（逗号、句号、问号）和网站提供的异文注释，如"山中送别"的"(明年一作：年年)"，不删去。
- JSON路径：`/home/pwuser/workspace/lab04/shici/data/tangshi_detail.json`。
- 实际记录数、缺失数、不同名称数量：10条完整数据；`name`、`author`、`content` 三列缺失数均为 0；不同诗名数量 10（无重复）。

| 诗名 | 作者是否正确 | 正文是否完整 | `<br>`前后诗句是否都保留 | 差异与处理 |
|---|---|---|---|---|
| 行宫 | 正确（元稹） | 完整：寥落古行宫，宫花寂寞红。白头宫女在，闲坐说玄宗。 | 是，"宫花寂寞红"与"白头宫女在"两句都在 | 无差异 |
| 自选：登鹳雀楼 | 正确（王之涣） | 完整：白日依山尽，黄河入海流。欲穷千里目，更上一层楼。 | 是，四句顺序完整 | 无差异 |
| 自选：山中送别 | 正确（王维） | 完整：山中相送罢，日暮掩柴扉。春草明年绿，王孙归不归？(明年一作：年年) | 是，"春草明年绿"与"王孙归不归"都在，异文注释保留 | 无差异 |

**截图：** 正文HTML、解析代码、统计和3首诗的网页与结果对照。

![单元8-9 正文XPath与JSON核对](images/06_正文与JSON核对.png)

图 `images/06_正文与JSON核对.png` 给出详情页 `contson` 容器的真实 HTML（含 `<br>`）、红框标出的 `string(//div[@class='contson'])` 及清洗代码，并列出抽查的3首诗（行宫、登鹳雀楼、山中送别）的 JSON 正文。可见 `<br>` 前后诗句都保留，"山中送别"的异文注释"(明年一作：年年)"也未被删除，正文是从正文容器而非页面标题或导航取得。

## 第四阶段：MySQL入库与验证（第4课时，单元10—13）

### 1. 连接与建表

| 参数 | 实际值（密码打码） | 含义 |
|---|---|---|
| host | `mysql` | 课程Docker网络中的MySQL服务名 |
| port | `3306` | 容器网络中的MySQL端口 |
| user | `student` | 已有教学账号 |
| password | ****** | 当前课程教学账号密码（已打码，不写入报告明文） |
| database | `smartpark_lab` | 已有教学数据库 |

- 为什么host使用服务名而不是localhost：Docker中 `localhost` 指**当前工作区容器**，MySQL 在**另一个容器**里。同一 Docker 网络内可用服务名 `mysql` 解析到 MySQL 容器（实测解析到 172.18.0.4），所以填 `mysql`；填 `localhost` 会连到工作区容器自身而失败。不使用 Windows 本机 root 账号，也不要求在 Windows 开放 3306 端口。
- 建表执行结果；已有表是否保留：`CREATE TABLE IF NOT EXISTS tangshi (...)` 执行成功，表结构为 `id INT PRIMARY KEY AUTO_INCREMENT, name VARCHAR(100) NOT NULL, author VARCHAR(100) NOT NULL, content TEXT NOT NULL`，字符集 utf8mb4。本轮开始前表为空（0条）；`IF NOT EXISTS` 保证已有表时保留、不清空历史数据。
- 表中id的作用：`id` 是自增主键（`AUTO_INCREMENT`），INSERT 时不用自己填写，由数据库自动编号，用于唯一标识每条诗词记录；核对时按 `ORDER BY id DESC LIMIT 10` 取最后插入的10条，正依赖 id 的自增顺序。

**截图：** 配置（密码打码）、建表及本轮入库前条数。

![单元10-11 数据库配置与建表](images/07_数据库配置与建表.png)

图 `images/07_数据库配置与建表.png` 显示 `settings.py` 的5项连接配置（密码已打码为 `******`），以及"数据库准备"单元用 `runpy.run_path()` 每次读取 `settings.py`、`pymysql.connect(**db_params)` 连接、`CREATE TABLE IF NOT EXISTS` 建表、`fetchone()[0]` 取条数的代码。红框显示 `本轮入库前条数：0`；`IF NOT EXISTS` 保证已有表不被清空。

### 2. 管道与字段对应

- 连接在哪个方法建立：`open_spider()`——爬虫启动时建立一次数据库连接和游标，不为每首诗重新连接；`close_spider()` 在结束时关闭游标和连接。
- 单条数据在哪个方法处理：`process_item()`——每收到一条完整 Item 执行一次入库。
- 管道类怎样在settings.py中启用：把 `ITEM_PIPELINES = {}` 改为 `ITEM_PIPELINES = {"shici.pipelines.MySQLPipeline": 300}`，并在文件末尾保留这一份有效定义，不留覆盖它的空字典；`300` 是执行顺序，不是采集数量。
- `commit()` 和 `return item` 分别有什么作用：`self.db_conn.commit()` 提交本条 INSERT，使写入真正保存到数据库；`return item` 把处理后的 Item 交回 Scrapy，保证后面的 JSON 导出器仍可使用它。

| SQL列名（按顺序） | 对应Item键 | 对应values中第几个值 |
|---|---|---|
| name | `item["name"]` | 第1个（values[0]） |
| author | `item["author"]` | 第2个（values[1]） |
| content | `item["content"]` | 第3个（values[2]） |

**截图：** 管道代码、参数化SQL及启用配置。

![单元12 管道代码与启用](images/08_管道与启用.png)

图 `images/08_管道与启用.png` 给出 `pipelines.py` 的 `MySQLPipeline` 三个方法：`open_spider` 建连接、`process_item` 用 `values = (item["name"], item["author"], item["content"])` 与参数化 SQL `INSERT INTO tangshi(name,author,content) VALUES(%s,%s,%s)` 对应、`commit()` 提交后 `return item`。红框是 `settings.py` 中 `ITEM_PIPELINES = {"shici.pipelines.MySQLPipeline": 300}` 的启用配置。参数化 SQL 避免手动拼接诗词文字。

### 3. 本轮入库核对

- 本轮实际运行命令：
  ```bash
  scrapy crawl tangshi -O data/tangshi_mysql.json -s FEED_EXPORT_FIELDS=name,author,content -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase4.log
  ```
- 入库前条数：0（本轮开始前表为空）。
- 入库后条数：10。
- 本轮新增条数：10。
- 本轮JSON路径和条数：`data/tangshi_mysql.json`，10条。
- 最后10条数据库记录与JSON是否逐字段一致：一致。`SELECT name, author, content FROM tangshi ORDER BY id DESC LIMIT 10` 的结果 `db_rows` 与 JSON 转成的 `json_rows` 排序后 `sorted(db_rows) == sorted(json_rows)` 成立，三字段逐条一致。
- 是否出现ERROR或弃用警告，分别怎样处理：无入库 ERROR（`phase4.log` 中 Spider opened → closed (finished)，`item_scraped_count: 10`）。有 Scrapy 2.19 对管道 `spider` 参数的 `ScrapyDeprecationWarning`（open_spider/process_item/close_spider 各一条），按指导书说明，这是版本接口弃用提示，当前课堂环境仍能运行，警告不等于本轮失败；仍以连接、SQL、字段核对结果为准，本轮三者均正常。
- 若误运行多次、站点变化或未达到10条，如实说明：调试阶段曾多次运行爬虫，因 INSERT 语句不去重，表内一度累计到20条。为保证"本轮新增10条"的证据真实、且交付干净数据，本轮核对前先 `TRUNCATE TABLE tangshi` 清空调试残留（恢复0条），再运行一次标准命令完成整轮入库，得到 before=0 → after=10、新增10条。此处为记录真实过程，未以手工数据冒充采集结果。

**截图：** 前后计数与逐字段比较结果。

![单元13 本轮入库核对](images/09_入库核对结果.png)

图 `images/09_入库核对结果.png` 显示本轮运行命令、`phase4.log` 的 `item_scraped_count: 10` 与 Spider closed (finished)，以及"本轮入库核对"单元的红框输出：`入库前：0 入库后：10`、`本轮新增：10`、`验证通过：本轮新增10条，数据库与JSON逐字段一致`。下方列出数据库 `tangshi` 表10条记录（UTF8MB4），与 `tangshi_mysql.json` 逐字段一致；末行注明弃用警告不影响本轮运行。

## 四个代码理解题

1. 找到获取所有诗词节点和提取名称、作者的代码，解释 `response.xpath()` 与 `row.xpath()` 的区别。

答：`tangshi.py` 中 `rows = response.xpath("//*[@id='html']/body/div[2]/div/div[2]/div[1]/span")[:10]` 用 `response.xpath()` 在**整张响应页面**中定位所有诗词节点，得到节点列表并取前10个；循环内 `name = row.xpath("./a/text()").get()`、`author = row.xpath("./text()").get()` 用 `row.xpath()` 在**当前这一个 `span` 节点内部**继续定位。区别在于作用范围：`response.xpath()` 的上下文是整个页面，`row.xpath("./...")` 的上下文是某一首诗的节点，`./` 明确表示"从当前节点开始"。若在循环里仍用 `response.xpath()`，每次都会从整页取到第一条（行宫），10条数据会重复；用 `row.xpath()` 才能保证每首诗取到各自的诗名和作者。`.get()` 取第一个匹配结果，无匹配返回 `None`。

2. 找到详情Request和回调函数的代码，说明Item怎样从列表页传给详情页，以及完整Item在哪里输出。

答：列表页 `parse()` 中先建 `item = ShiciItem()`、填好 `name` 和 `author`，然后 `yield scrapy.Request(url, meta={"kk": item}, callback=self.parse_detail)` 发出详情请求。Item 通过 `meta={"kk": item}` 附加在 Request 上——`meta` 会随请求一起传到对应的响应，因此详情回调能拿到它；这是必需的，因为多个详情请求并发、异步返回，不能用全局变量保存"当前诗名"（响应顺序与列表顺序不一定一致，会错配）。详情页 `parse_detail()` 用 `item = response.meta["kk"]` 以相同键名 `kk` 取回该 Item，补上 `content`，最后 `yield item` 输出完整 Item。列表回调里第二阶段的 `yield item` 已删除，完整 Item 只在 `parse_detail()` 末尾输出一次，避免产生20条（一半无正文）的记录。`callback=self.parse_detail` 后不加括号，是传函数对象交给 Scrapy 稍后调用。

3. 找到正文XPath和清洗代码，解释为什么使用 `string(...)`，怎样验证没有漏掉后半首诗。

答：正文代码为 `content = response.xpath("string(//div[@class='contson'])").get()`，随后 `content = content.replace("\n", "").replace(" ", "")` 去掉换行和空格，再 `item["content"] = content`。详情页的真实 `contson` 容器里，诗句被 `<br>` 分成两段，如"寥落古行宫，宫花寂寞红。<br>白头宫女在，闲坐说玄宗。"；若用 `//div[@class='contson']/text()` 只能取到 `<br>` 前半段。`string(节点)` 会把该节点及其所有后代的文字合并为一个完整字符串，从而拿到 `<br>` 前后全部诗句。验证没漏后半首的方法：对照浏览器详情页原文与 `tangshi_detail.json`/数据库 `content`，抽查"行宫"（四句齐全）、"登鹳雀楼"（四句齐全）、"山中送别"（含异文注释"(明年一作：年年)"）；三首的 `<br>` 前后诗句都在、正文是纯诗句而非页面标题或导航，说明没有漏掉后半首。清洗只去换行和空格，保留标点与异文注释。

4. 找到INSERT和提交代码，说明三个字段怎样对应SQL占位符；解释为什么重复运行仍可能重复入库，以及 `-O` 是否会清空数据库。

答：`pipelines.py` 的 `process_item()` 中 `values = (item["name"], item["author"], item["content"])` 按顺序列出三个字段值，`sql = "INSERT INTO tangshi(name,author,content) VALUES(%s,%s,%s)"` 有三个 `%s` 占位符，`self.db_cur.execute(sql, values)` 把 values 的第1/2/3个元素依次绑定到 SQL 的第1/2/3个占位符，即 name→name、author→author、content→content；`self.db_conn.commit()` 提交保存，`return item` 交回 Scrapy 供 JSON 导出。三个 `%s` 是参数化占位符，不是 Python 字符串拼接，可避免特殊字符问题。重复运行仍会重复入库，是因为管道用的是无条件 INSERT，Scrapy 一次运行内的请求去重只保证该次不重复请求同一 URL，并不等于 MySQL 跨多次运行自动去重；同一首诗每跑一次就多插一条（调试期曾因此累计到20条）。`-O data/tangshi_mysql.json` 中的 `-O` 只**覆盖同名 JSON 文件**，与数据库无关，**不会清空数据库**；要让"本轮新增"可核对，需在运行前记录 `before_count`，运行后用 `after_count - before_count` 比较，而不是依赖 `-O`。
