# -*- coding: utf-8 -*-
"""
实验5 案例2：古诗文网唐诗三百首爬取（教材 7.5 节 P185）

目标站点：http://www.bspider.top/gushiwen/ts/
运行方式（在 lab5-scrapy 目录下执行）：scrapy crawl tangshi
输出文件：output/tangshi.csv（由 CsvExportPipeline 写入）

思路：先请求唐诗三百首列表页，提取每首诗的详情页链接、诗名和作者；
      再对详情页发起请求，在 parse_detail 中用 XPath 提取诗文正文。

XPath 路径说明：
    //div[@class="typecont"]/span
        列表页每个体裁分区（五言绝句、七言绝句……）下的 span，一个 span 是一首诗
        ./a/@href             详情页相对链接，如 /gushiwen/ts/shiwenv_45c396367f59
        ./a/text()            诗名，如“行宫”
        ./text()              作者，如“(元稹)”，去掉括号和空白后得到“元稹”
    //div[@id="sonsyuanwen"]//div[@class="contson"]
        详情页“原文”区域的正文容器，string(.) 会把 <br> 分隔的诗句合并为一段文本
    //p[@class="source"]/a[1]/text()
        详情页作者信息（列表页没有解析到作者时的补充路径）
"""
import re

import scrapy

from scrapy_lab5.items import TangshiItem


class TangshiSpider(scrapy.Spider):
    """古诗文网唐诗爬虫：继承 scrapy.Spider，爬虫名称 name = 'tangshi'。"""

    name = "tangshi"
    allowed_domains = ["www.bspider.top", "bspider.top"]
    start_urls = ["http://www.bspider.top/gushiwen/ts/"]

    def parse(self, response):
        # 第一步：定位列表页中所有唐诗条目 span（7 个体裁分区共 320 首）
        rows = response.xpath('//div[@class="typecont"]/span')
        self.logger.info("列表页共匹配到 %d 首唐诗", len(rows))

        for row in rows:
            href = row.xpath("./a/@href").get()
            if not href:
                continue

            item = TangshiItem()
            # 诗名：span 内 a 标签的文本
            item["name"] = row.xpath("./a/text()").get(default="").strip()
            # 作者：span 中 a 标签之后的文本，如“(元稹)”，去掉括号和空白
            author_text = "".join(row.xpath("./text()").getall())
            item["author"] = re.sub(r"[()（）\s]", "", author_text)

            # 构造绝对 URL 请求详情页，并把当前 Item 通过 meta 传给回调函数
            yield response.follow(href, callback=self.parse_detail, meta={"item": item})

    def parse_detail(self, response):
        """解析唐诗详情页：补充作者、提取诗文正文。"""
        item = response.meta["item"]

        # 列表页没有拿到作者时，从详情页 p.source 的第一个 a 标签补全
        if not item.get("author"):
            item["author"] = response.xpath(
                '//p[@class="source"]/a[1]/text()'
            ).get(default="").strip()

        # 诗文正文：定位原文容器 div.contson，用 string() 合并各诗句文本
        content = response.xpath(
            'string(//div[@id="sonsyuanwen"]//div[@class="contson"])'
        ).get(default="")
        item["content"] = re.sub(r"\s+", "", content)

        yield item
