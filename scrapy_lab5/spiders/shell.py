# -*- coding: utf-8 -*-
"""
实验5 案例1：贝壳网房源信息爬取（教材 7.4 节 P178）

目标站点：http://www.bspider.top/fangke/pg1 ~ pg100（重庆新房楼盘列表）
运行方式（在 lab5-scrapy 目录下执行）：scrapy crawl shell
输出文件：output/fangke.csv（由 CsvExportPipeline 写入）

XPath 路径说明：
    //ul[@class="resblock-list-wrapper"]/li
        定位楼盘列表，每个 li 是一张楼盘卡片
    .//div[contains(@class,"resblock-name")]/a[contains(@class,"name")]/text()
        楼盘名称：div.resblock-name 下 a.name 的文本
    .//a[contains(@class,"resblock-location")]//text()
        楼盘地址：a.resblock-location 内的文本（如 巴南/龙洲湾/龙洲湾隧道入口旁）
    string(.//div[contains(@class,"resblock-price")]/div[contains(@class,"main-price")])
        房价：div.main-price 内 span.number（数字）与 span.desc（单位）拼接后的文本
"""
import re

import scrapy

from scrapy_lab5.items import ShellsItem


class ShellsSpider(scrapy.Spider):
    """贝壳网房源爬虫：继承 scrapy.Spider，爬虫名称 name = 'shell'。"""

    name = "shell"
    allowed_domains = ["www.bspider.top", "bspider.top"]

    # 列表页地址：镜像站 data-total-count=1000，实测 pg1~pg100 为有效数据，
    # 从 pg101 起返回的是第 100 页的重复内容，所以 start_urls 只取前 100 页。
    start_urls = [f"http://www.bspider.top/fangke/pg{i}" for i in range(1, 101)]

    def parse(self, response):
        # 第一步：用 XPath 定位列表页中所有房源卡片 li
        rows = response.xpath('//ul[@class="resblock-list-wrapper"]/li')
        self.logger.info("page=%s 匹配到 %d 个 li 节点", response.url, len(rows))

        for row in rows:
            # 第二步：在每一条 li 内用 XPath 提取楼盘名称
            house = row.xpath(
                './/div[contains(@class,"resblock-name")]/a[contains(@class,"name")]/text()'
            ).get(default="").strip()

            # 提取楼盘地址（a.resblock-location 的文本），并清理空白字符
            address_text = row.xpath(
                './/a[contains(@class,"resblock-location")]//text()'
            ).getall()
            address = re.sub(r"\s+", " ", "".join(address_text)).strip()

            # 提取房价：string() 把 main-price 下的数字和单位拼成一个字符串，
            # 例如 “10000 元/㎡(均价)”，再去掉空白得到 “10000元/㎡(均价)”
            price_raw = row.xpath(
                'string(.//div[contains(@class,"resblock-price")]'
                '/div[contains(@class,"main-price")])'
            ).get(default="")
            price = re.sub(r"\s+", "", price_raw) or "价格待定"

            # 广告位或结构不完整的 li 没有楼盘名称/地址，直接跳过
            if not house or not address:
                continue

            # 把解析结果封装到 Item 对象中并交给引擎（后续进入 Pipeline）
            item = ShellsItem()
            item["house"] = house
            item["address"] = address
            item["price"] = price
            yield item
