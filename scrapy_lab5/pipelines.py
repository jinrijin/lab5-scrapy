# -*- coding: utf-8 -*-
"""
实验5 Item Pipeline：把爬虫采集到的数据保存到 CSV 文件。

- 爬虫 shell    -> output/fangke.csv   字段：house, address, price
- 爬虫 tangshi  -> output/tangshi.csv  字段：name, author, content

使用 utf-8-sig 编码写文件，用 Excel 直接打开中文不乱码；
同时做简单去重，避免列表页重复推荐的房源或重复请求产生重复记录。
"""
import csv
from pathlib import Path

from itemadapter import ItemAdapter


class CsvExportPipeline:
    """根据 spider.name 选择输出文件和字段，边采集边写入 CSV。"""

    def open_spider(self, spider):
        # __file__ 位于 lab5-scrapy/scrapy_lab5/pipelines.py，输出到 lab5-scrapy/output/
        output_dir = Path(__file__).resolve().parent.parent / "output"
        output_dir.mkdir(exist_ok=True)

        config = {
            "shell": ("fangke.csv", ["house", "address", "price"]),
            "tangshi": ("tangshi.csv", ["name", "author", "content"]),
        }
        filename, fields = config.get(spider.name, (f"{spider.name}.csv", None))

        self.file = open(output_dir / filename, "w", encoding="utf-8-sig", newline="")
        self.writer = csv.DictWriter(self.file, fieldnames=fields)
        self.writer.writeheader()

        self.seen = set()       # 去重集合
        self.written = 0        # 实际写入条数
        self.skipped = 0        # 重复跳过的条数
        spider.logger.info("CSV Pipeline 已打开输出文件：%s", output_dir / filename)

    def process_item(self, item, spider):
        data = ItemAdapter(item).asdict()

        # 贝壳房源按“楼盘名称 + 地址”去重；唐诗按“诗名 + 作者 + 正文”去重
        # （《隋宫》等同名同作者的诗有两首，因此正文也要参与比较，避免误删）
        if spider.name == "shell":
            key = (data.get("house"), data.get("address"))
        else:
            key = (data.get("name"), data.get("author"), data.get("content"))

        if key in self.seen:
            self.skipped += 1
            return item

        self.seen.add(key)
        self.writer.writerow(data)
        self.written += 1
        return item

    def close_spider(self, spider):
        self.file.close()
        spider.logger.info(
            "CSV Pipeline 完成：写入 %d 条记录，去重跳过 %d 条", self.written, self.skipped
        )
