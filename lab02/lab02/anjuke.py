# -*- coding: utf-8 -*-
"""
实验二 第二阶段：房源采集与 CSV 数据存储
采集教学站 http://www.bspider.top/anjuke/ 的房源信息，保存为 data/houseinfo.csv
"""

import csv
import time
import os
import sys
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

# ---------------------------------------------------------------
# 0. 基本设置
# ---------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
HTML_DIR = os.path.join(BASE_DIR, "html")
CSV_PATH = os.path.join(DATA_DIR, "houseinfo.csv")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(HTML_DIR, exist_ok=True)

START_URL = "http://www.bspider.top/anjuke/"
PREFIX_OK = "http://www.bspider.top/anjuke"      # 地址不能越出教学站
MAX_PAGES = 30                                    # 安全页数上限，防止无限循环
FIELDS = ["title", "house", "address", "struct", "area", "floor", "maketime", "price"]

# 完整浏览器请求头：只带 User-Agent 时会被站点判为抓取工具，返回“访问验证”页
HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Accept-Encoding": "gzip, deflate",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "Referer": "https://chongqing.anjuke.com/",
}


RUN_LOG = os.path.join(BASE_DIR, "run_log.txt")


def log(msg):
    print(msg, flush=True)
    with open(RUN_LOG, "a", encoding="utf-8") as f:      # 同时写入日志文件，便于截图取证
        f.write(msg + "\n")


# ---------------------------------------------------------------
# 1. 请求一页并生成 BeautifulSoup 对象
# ---------------------------------------------------------------
def get_soup(url, retries=5):
    last_err = None
    for i in range(retries):
        try:
            # 教学站响应较慢，连接超时 10 秒、读取超时 60 秒
            r = requests.get(url, headers=HEADERS, timeout=(10, 60))
            r.raise_for_status()              # HTTP 错误直接暴露，不静默跳过
            r.encoding = r.apparent_encoding  # 按网页声明设置编码，避免中文乱码
            return BeautifulSoup(r.text, "html.parser"), r.text, r.status_code
        except requests.RequestException as e:
            last_err = e
            log("        请求失败（第 %d 次）：%r，等待后重试" % (i + 1, e))
            time.sleep(5)
    raise last_err


# ---------------------------------------------------------------
# 2. 解析一条房源的 8 个字段
# ---------------------------------------------------------------
def parse_property(row):
    # --- 标题：房源卖点标题 ---
    node = row.select_one("h3.property-content-title-name")
    title = node.get_text(strip=True) if node else ""

    # --- 楼盘：小区名称 ---
    node = row.select_one("p.property-content-info-comm-name")
    house = node.get_text(strip=True) if node else ""

    # --- 地址：文字分散在多个 <span> 中，get_text 一次取完整 ---
    node = row.select_one("p.property-content-info-comm-address")
    address = node.get_text(strip=True) if node else ""

    # --- 户型：3室2厅1卫，同样由多个 <span> 拼成 ---
    node = row.select_one("p.property-content-info-attribute")
    struct = node.get_text(strip=True) if node else ""

    # --- 面积 / 楼层 / 建造年代：按顺序不可靠，按内容特征判断 ---
    area, floor, maketime = "", "", ""
    info = row.select_one("div.property-content-info")
    if info:
        for p in info.select("p.property-content-info-text"):
            t = p.get_text(strip=True)
            if not t:
                continue
            if not area and "㎡" in t:          # 建筑面积，保留单位
                area = t
            elif not floor and "层" in t:        # 楼层，含“层”字，不是朝向
                floor = t
            elif not maketime and "年建造" in t:  # 建造年代，缺失时保持空字符串
                maketime = t

    # --- 单价：每平方米价格，取 average 而不是 total(总价，万元) ---
    node = row.select_one("p.property-price-average")
    price = node.get_text(strip=True) if node else ""

    return {
        "title": title, "house": house, "address": address, "struct": struct,
        "area": area, "floor": floor, "maketime": maketime, "price": price,
    }


# ---------------------------------------------------------------
# 3. 分页采集：当前页 → 解析 → 找下一页 → 补全地址 → 再请求
# ---------------------------------------------------------------
def crawl():
    out_list = []                 # 结果列表放在函数内部，不用全局变量
    seen_urls = set()             # 记录已请求地址，防止重复采集
    current_url = START_URL
    page_no = 1

    while page_no <= MAX_PAGES:
        if current_url in seen_urls:
            log("发现重复地址，中止：%s" % current_url)
            break
        seen_urls.add(current_url)

        soup, html, status = get_soup(current_url)
        log("第 %-2d 页  status=%s  URL=%s" % (page_no, status, current_url))

        # 保存本页 HTML，便于事后核对与离线回放
        with open(os.path.join(HTML_DIR, "page_%02d.html" % page_no), "w", encoding="utf-8") as f:
            f.write(html)

        # 分页区域必须存在，否则记为结构异常
        if soup.select_one("div.pagination") is None:
            log("分页区域不存在，记为结构异常，不能算采集完成")
            break

        rows = soup.select("div.property")
        if not rows:
            log("本页房源列表为空，中止")
            break

        for row in rows:
            out_list.append(parse_property(row))

        log("        本页条数=%d  累计条数=%d" % (len(rows), len(out_list)))

        # 活动的“下一页”按钮：a.next.next-active；末页没有 next-active，且 href='#'
        next_a = soup.select_one("a.next.next-active")
        if next_a is None:
            log("下一页按钮已禁用（未找到 a.next.next-active），到达末页，采集结束")
            break

        href = next_a.get("href")
        log("        下一页 href=%r" % href)
        if not href or href == "#":
            log("下一页 href 为空或 #，到达末页，采集结束")
            break

        next_url = urljoin(current_url, href)
        log("        urljoin 补全后=%s" % next_url)
        if not next_url.startswith(PREFIX_OK):
            log("补全后的地址越出教学站，中止：%s" % next_url)
            break

        current_url = next_url
        page_no += 1
        time.sleep(1.2)           # 至少等待 1 秒再请求下一页

    else:
        log("达到安全页数上限 %d，记为中止，不能算采集完成" % MAX_PAGES)

    return out_list, page_no


# ---------------------------------------------------------------
# 4. 保存 CSV（utf-8-sig / newline="" / csv.writer）
# ---------------------------------------------------------------
def save_csv(records):
    with open(CSV_PATH, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(FIELDS)                       # 表头
        for rec in records:
            writer.writerow([rec[k] for k in FIELDS])  # 每条记录恰好 8 项
    log("已保存 CSV：%s" % CSV_PATH)


# ---------------------------------------------------------------
# 5. 回读核对
# ---------------------------------------------------------------
def read_back():
    with open(CSV_PATH, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return rows


# ---------------------------------------------------------------
# 主流程
# ---------------------------------------------------------------
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    open(RUN_LOG, "w", encoding="utf-8").close()          # 开始新一轮采集，清空旧日志

    log("=" * 60)
    log("第二阶段：房源采集与 CSV 数据存储")
    log("=" * 60)

    records, pages = crawl()
    log("-" * 60)
    log("成功采集页数：%d" % pages)
    log("采集记录数：%d" % len(records))

    # 统计 8 个字段完全相同的重复记录（只统计，本次全部保存，不做去重）
    seen = set()
    dup = 0
    for rec in records:
        key = tuple(rec[k] for k in FIELDS)
        if key in seen:
            dup += 1
        else:
            seen.add(key)
    log("完全相同的重复记录数：%d（本次全部保存，未做去重）" % dup)

    save_csv(records)

    rows = read_back()
    log("-" * 60)
    log("CSV数据行数（不含表头）：%d" % len(rows))
    log("表头：%s" % ",".join(FIELDS))
    log("样本1（第一条）：")
    for k in FIELDS:
        log("    %-9s = %s" % (k, rows[0][k]))
    log("样本2（跨页：第 2 页第 1 条，即第 61 条）：")
    for k in FIELDS:
        log("    %-9s = %s" % (k, rows[60][k]))
    log("样本3（最后一条）：")
    for k in FIELDS:
        log("    %-9s = %s" % (k, rows[-1][k]))
