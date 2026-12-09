# -*- coding: utf-8 -*-
"""
实验二 第三阶段：MySQL 数据存储
读取第二阶段保存的 data/houseinfo.csv，批量写入 smartpark_lab.houseinfo。
不重新采集网页；再次运行时按 8 个字段判重，只插入库里还没有的记录。
"""

import csv
import os
import pymysql

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "data", "houseinfo.csv")

# 8 个字段的固定顺序：CSV 表头、INSERT 字段、参数顺序三者必须一致
FIELDS = ["title", "house", "address", "struct", "area", "floor", "maketime", "price"]

DB_CONFIG = {
    "host": "mysql",              # 课程 JupyterLab 容器内的数据库服务名
    "port": 3306,
    "user": "student",
    "password": "123456",
    "database": "smartpark_lab",
    "charset": "utf8mb4",
    "autocommit": False,          # 事务由程序自己 commit / rollback
}

INSERT_SQL = """
INSERT INTO houseinfo
    (title, house, address, struct, area, floor, maketime, price)
VALUES
    (%s, %s, %s, %s, %s, %s, %s, %s)
"""


def load_csv():
    """读取 CSV，返回按 FIELDS 顺序排列的元组列表"""
    with open(CSV_PATH, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            raise ValueError("CSV 表头与 8 个字段不一致：%s" % reader.fieldnames)
        rows = list(reader)
    return [tuple(r[k] for k in FIELDS) for r in rows]


def main():
    records = load_csv()
    print("CSV 读入记录数：%d" % len(records))
    print("每条记录字段数：%d" % len(records[0]))

    conn = None
    cur = None
    try:
        # ① 连接数据库
        conn = pymysql.connect(**DB_CONFIG)
        cur = conn.cursor()

        # ② 先查一条，确认连接正常
        cur.execute("SELECT VERSION()")
        print("已连接 MySQL：%s，库：smartpark_lab" % cur.fetchone()[0])

        # ③ 读出库内已有的记录，用于判重
        cur.execute("SELECT title, house, address, struct, area, floor, maketime, price "
                    "FROM houseinfo")
        existed = set(cur.fetchall())

        cur.execute("SELECT COUNT(*) FROM houseinfo")
        before = cur.fetchone()[0]
        print("入库前条数：%d" % before)

        # ④ 只保留库里还没有的记录（同批次内的重复也只留第一条）
        to_insert = []
        seen = set(existed)
        for rec in records:
            if rec in seen:
                continue
            seen.add(rec)
            to_insert.append(rec)
        print("待插入：%d 条，跳过重复：%d 条"
              % (len(to_insert), len(records) - len(to_insert)))

        if not to_insert:
            print("库内已是最新，本次不写入任何数据")
            cur.execute("SELECT COUNT(*) FROM houseinfo")
            print("当前条数：%d" % cur.fetchone()[0])
            return

        # ⑤ 批量写入，成功后提交
        affected = cur.executemany(INSERT_SQL, to_insert)
        conn.commit()
        print("executemany 影响行数：%d" % affected)

        # ⑥ 提交后再查，确认真的落库
        cur.execute("SELECT COUNT(*) FROM houseinfo")
        after = cur.fetchone()[0]
        print("入库后条数：%d，本次新增：%d" % (after, after - before))

    except Exception as e:
        # ⑦ 出错回滚，不让半批数据留在库里
        if conn is not None:
            conn.rollback()
            print("写入出错，已回滚：%r" % e)
        raise
    finally:
        # ⑧ 无论成功失败都释放资源
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()
        print("游标与连接已关闭")


if __name__ == "__main__":
    main()
