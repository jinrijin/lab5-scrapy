# -*- coding: utf-8 -*-
"""
Scrapy 项目配置文件（settings.py）。

主要配置：爬虫模块路径、robots 协议、并发与下载延迟、超时重试、
浏览器请求头、Item Pipeline 等。
"""

BOT_NAME = "scrapy_lab5"

SPIDER_MODULES = ["scrapy_lab5.spiders"]
NEWSPIDER_MODULE = "scrapy_lab5.spiders"

ADDONS = {}

# 遵守 robots.txt 协议（目标站点 robots.txt 中 User-agent: * 为 Allow: /）
ROBOTSTXT_OBEY = True

# 并发与下载延迟：目标为教学镜像站点，适当控制请求频率，避免给对方服务器造成压力
CONCURRENT_REQUESTS = 8
CONCURRENT_REQUESTS_PER_DOMAIN = 8
DOWNLOAD_DELAY = 0.25
RANDOMIZE_DOWNLOAD_DELAY = True

# 超时与重试设置
DOWNLOAD_TIMEOUT = 20
RETRY_ENABLED = True
RETRY_TIMES = 3

# 模拟浏览器请求头，避免被简单的 User-Agent 过滤拦截
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)
DEFAULT_REQUEST_HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9",
}

# 启用自定义的 CSV 导出管道（数值越小越先执行）
ITEM_PIPELINES = {
    "scrapy_lab5.pipelines.CsvExportPipeline": 300,
}

# 导出与日志编码
FEED_EXPORT_ENCODING = "utf-8-sig"
LOG_LEVEL = "INFO"
