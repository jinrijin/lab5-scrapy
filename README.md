# lab5-scrapy

大数据采集与处理 · 实验5「Scrapy 框架实践」实验代码。

使用 **Scrapy** 爬虫框架完成两个案例：通过 `scrapy startproject` 创建项目、`scrapy genspider`
生成爬虫文件，在 `items.py` 中定义 Item、`spiders/` 中编写 Spider 并用 XPath 解析页面，
最后由 `pipelines.py` 中的 CSV 管道把数据保存为 CSV 文件。

## 目录结构

```
lab5-scrapy/
├── README.md                     项目说明与运行方法
├── requirements.txt              第三方库清单
├── scrapy.cfg                    Scrapy 项目入口配置
├── show_output.py                查看 output 目录下 CSV 的统计与样例
├── output/
│   ├── fangke.csv                案例1 贝壳网房源数据（1337 条）
│   └── tangshi.csv               案例2 古诗文网唐诗数据（320 首）
├── scrapy_lab5/
│   ├── __init__.py
│   ├── items.py                  ShellsItem、TangshiItem 数据实体类
│   ├── middlewares.py            中间件（Scrapy 自动生成，未改动）
│   ├── pipelines.py              CsvExportPipeline：保存 CSV + 去重
│   ├── settings.py               并发、延迟、请求头、ITEM_PIPELINES 等配置
│   └── spiders/
│       ├── __init__.py
│       ├── shell.py              案例1 贝壳网房源爬虫（name = 'shell'）
│       └── tangshi.py            案例2 古诗文网唐诗三百首爬虫（name = 'tangshi'）
├── docs/screenshots/             运行截图
└── .gitignore
```

## 环境要求

- Python 3.13.9（Python 3.8 及以上均可）
- Scrapy 2.13.3
- itemadapter 0.12.1、lxml 5.3.0（安装 Scrapy 时自动安装）

安装依赖：

```bash
pip install -r requirements.txt
```

## 快速开始

以下命令均在 `lab5-scrapy` 目录下执行：

```bash
# 查看项目中有哪些爬虫（爬虫名称必须与 Spider 类的 name 属性一致）
scrapy list

# 案例1：贝壳网房源信息爬取
scrapy crawl shell

# 案例2：古诗文网唐诗三百首爬取
scrapy crawl tangshi

# 查看输出的 CSV 文件统计与样例
python show_output.py
```

项目创建过程（已执行，无需重复执行）：

```bash
scrapy startproject scrapy_lab5 lab5-scrapy
cd lab5-scrapy
scrapy genspider shell www.bspider.top
scrapy genspider tangshi www.bspider.top
```

## 案例1：贝壳网房源信息爬取（教材 7.4 节 P178）

- 目标网页：`http://www.bspider.top/fangke/pg1` ～ `pg100`（重庆新房楼盘列表）
- 爬虫文件：`scrapy_lab5/spiders/shell.py`，爬虫名称 `name = 'shell'`
- Item 类：`ShellsItem`（`house` 楼盘名称、`address` 楼盘地址、`price` 房价）
- 输出文件：`output/fangke.csv`
- 运行命令：`scrapy crawl shell`
- 采集结果：**爬取 100 个列表页，解析 1805 条原始记录，去重后写入 1337 个楼盘**

XPath 路径说明：

| XPath 表达式 | 提取内容 |
| --- | --- |
| `//ul[@class="resblock-list-wrapper"]/li` | 楼盘列表中的每一张房源卡片 |
| `.//div[contains(@class,"resblock-name")]/a[contains(@class,"name")]/text()` | 楼盘名称（如“华南城巴南华府”） |
| `.//a[contains(@class,"resblock-location")]//text()` | 楼盘地址（如“巴南/龙洲湾/龙洲湾隧道入口旁”） |
| `string(.//div[contains(@class,"resblock-price")]/div[contains(@class,"main-price")])` | 房价（如“10000元/㎡(均价)”，无报价时为“价格待定”） |

实现要点：

1. `start_urls` 使用列表推导式生成 `pg1`～`pg100` 共 100 个列表页地址；镜像站 `data-total-count=1000`，
   实测第 101 页起返回的是第 100 页的重复内容，因此只采集前 100 页；
2. 列表页 `<li>` 中存在广告位或结构不完整的节点（没有楼盘名称/地址），解析时直接跳过；
3. 房价区域先判断 `div.main-price` 是否存在，缺失时统一记为“价格待定”，避免 `None` 引发异常；
4. `CsvExportPipeline` 按“楼盘名称 + 地址”去重：第 1 页约 10 条、部分页面含推广重复卡片，
   1805 条原始记录去重后得到 1337 个楼盘；
5. 列表页 URL 会 301 跳转到带斜杠的地址（如 `/fangke/pg1/`），由 Scrapy 重定向中间件自动处理。

![项目结构与爬虫列表](docs/screenshots/01_project_tree.png)

![scrapy crawl shell 运行结果](docs/screenshots/02_shell_crawl.png)

![贝壳房源 CSV 数据](docs/screenshots/03_fangke_csv.png)

## 案例2：古诗文网唐诗三百首爬取（教材 7.5 节 P185）

- 目标网页：`http://www.bspider.top/gushiwen/ts/`
- 爬虫文件：`scrapy_lab5/spiders/tangshi.py`，爬虫名称 `name = 'tangshi'`
- Item 类：`TangshiItem`（`name` 诗名、`author` 作者、`content` 诗文正文）
- 输出文件：`output/tangshi.csv`
- 运行命令：`scrapy crawl tangshi`
- 采集结果：**列表页解析出 320 首诗，进入详情页采集诗文，写入 320 条记录**

XPath 路径说明：

| XPath 表达式 | 提取内容 |
| --- | --- |
| `//div[@class="typecont"]/span` | 列表页每首诗（五言绝句、七言绝句等 7 个分区共 320 首） |
| `./a/@href` | 详情页相对链接（`response.follow()` 自动补全域名） |
| `./a/text()` | 诗名（如“行宫”） |
| `./text()` | 作者，如“(元稹)”，去掉括号与空白后得到“元稹” |
| `//div[@id="sonsyuanwen"]//div[@class="contson"]` 的 `string(.)` | 详情页诗文正文（`<br>` 分隔的诗句合并为一段） |
| `//p[@class="source"]/a[1]/text()` | 列表页没有作者时的详情页补充路径 |

实现要点：

1. 两级请求：`parse()` 解析列表页并通过 `response.follow(href, callback=self.parse_detail, meta={"item": item})`
   把 Item 传给详情页回调；
2. 作者清洗：`re.sub(r"[()（）\s]", "", author_text)` 去掉中文/英文括号，
   列表页缺少作者时从详情页 `p.source` 第一个 `<a>` 补全；
3. 正文清洗：`string(//div[@id="sonsyuanwen"]//div[@class="contson"])` 合并各诗句，
   再用 `re.sub(r"\s+", "", content)` 去掉换行和多余空白；
4. 去重键为“诗名 + 作者 + 正文”：李商隐有两首同名诗《隋宫》，只用“诗名 + 作者”会把
   第二首误判为重复而漏掉，加入正文后 320 首全部写入。

![scrapy crawl tangshi 运行结果](docs/screenshots/04_tangshi_crawl.png)

![唐诗三百首 CSV 数据](docs/screenshots/05_tangshi_csv.png)

## 常见错误：爬虫名称不匹配

运行 `scrapy crawl shells`（多写了一个 s）时，Scrapy 在**爬虫加载阶段**就抛出
`KeyError: 'Spider not found: shells'`，不会发出任何请求。用 `scrapy list` 查看项目中的爬虫名称：

```
shell
tangshi
```

`scrapy crawl` 后面的参数必须与 Spider 类中的 `name` 属性完全一致（`name = 'shell'`），
改为 `scrapy crawl shell` 即可正常运行。该错误属于【爬虫加载阶段错误】，与 `parse()`
中 XPath 写错导致的【网页解析阶段错误】（日志出现 `Spider opened` 之后才报错、数据为 0 条）不同。

![爬虫名称不匹配报错](docs/screenshots/06_spider_not_found.png)

## 说明

- `settings.py` 中开启 `ROBOTSTXT_OBEY = True`（目标站点 `robots.txt` 为 `User-agent: * Allow: /`），
  并设置 `DOWNLOAD_DELAY = 0.25`、`CONCURRENT_REQUESTS = 8`、`RETRY_TIMES = 3` 与浏览器 `User-Agent`；
- CSV 使用 `utf-8-sig` 编码写入，用 Excel 打开中文不乱码；
- 镜像站数据为静态缓存，若页面结构或分页数量发生变化，需要相应调整 XPath 与 `start_urls`。
