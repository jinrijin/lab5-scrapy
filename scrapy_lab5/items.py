# -*- coding: utf-8 -*-
"""
实验5 自定义 Item 实体类：封装爬取到的字段，实现数据结构化存储。

- ShellsItem：案例1 贝壳网房源信息（教材 7.4 节 P178）
- TangshiItem：案例2 古诗文网唐诗三百首（教材 7.5 节 P185）
"""
import scrapy


class ShellsItem(scrapy.Item):
    """贝壳网房源信息：楼盘名称、楼盘地址、房价。"""
    house = scrapy.Field()      # 楼盘名称
    address = scrapy.Field()    # 楼盘地址
    price = scrapy.Field()      # 房价（如 10000元/㎡(均价)、价格待定）


class TangshiItem(scrapy.Item):
    """古诗文网唐诗：诗名、作者、诗文正文。"""
    name = scrapy.Field()       # 诗名
    author = scrapy.Field()     # 作者
    content = scrapy.Field()    # 诗文正文
