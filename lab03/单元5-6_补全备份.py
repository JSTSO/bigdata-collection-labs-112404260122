# lab03 单元5、单元6 补全代码备份
# 用途：JupyterLab 标签页自动保存会把外部写入的内容覆盖掉。
#       万一 Untitled.ipynb 又被覆盖，选中对应单元格，把下面两段分别整段粘贴进去即可。
# 顺序：先跑单元1~4（导入/登录/选择器/解析函数），再跑单元5、单元6。
#
# 2026-12-02 更新：单元5 换成「稳健版」，解决原来跑不通的两个问题：
#   ① 列表第1行是「广告邮件」，没有联系人名片，悬停后等 .cmp-email-address 会超时；
#      AD_CSS(.gg-unread-count) 在当前页面为0个，没能挡住它 → 改为超时就跳过这封。
#   ② 列表是懒加载，DOM 里只有9行 → 用真实滚轮事件(CDP mouseWheel)预加载更多邮件。
#      JS 直接改 scrollTop 无效，必须用真滚轮。


# ==================== 单元5：采集10封（稳健版，跑通用） ====================
# 单元5：采集10封
import time
from selenium.common.exceptions import TimeoutException

# ① 列表是懒加载：用真实滚轮事件把更多邮件加载进 DOM（JS 改 scrollTop 无效）
for _ in range(3):
    wd.execute_cdp_cmd("Input.dispatchMouseEvent", {
        "type": "mouseWheel", "x": 600, "y": 400,
        "deltaX": 0, "deltaY": 500, "buttons": 0,
    })
    time.sleep(0.8)

# ② 采集10封。广告/系统邮件没有联系人名片，等不到就跳过这一封。
wait._timeout = 5          # 临时把等待缩到5秒，避免每封都等20秒
basic_records = []
try:
    for mail_id in get_ids():
        if len(basic_records) == 10:
            break
        try:
            record = read_list_mail(mail_id)
        except TimeoutException:
            print("跳过（无邮箱名片）:", mail_id)
            continue
        if record is None:
            continue
        basic_records.append(record)
finally:
    wait._timeout = 20     # 跑完恢复，后面的单元还要用
print("成功采集：", len(basic_records))


# ==================== 单元6：用pandas保存和回读 ====================
# 单元6：用pandas保存和回读（定义一次，后三种结果都用这两个函数）
def save_records(records, filename, columns):
    df = pd.DataFrame(records, columns=columns)
    path = PRIVATE / filename
    df.to_csv(path, index=False, encoding="utf-8-sig")
    return path


def read_records(path):
    # dtype=str按文字读取；空字段保留为空字符串。
    return pd.read_csv(path, dtype=str, keep_default_na=False)


BASIC_COLUMNS = ["发件人", "邮箱", "主题", "时间"]
basic_path = save_records(basic_records, "mail_basic.csv", BASIC_COLUMNS)
basic_df = read_records(basic_path)
print("CSV记录数：", len(basic_df))
basic_df.head(10)


# ============ 单元5 的原始模板版（对填空答案用，不用跑） ============
# 填空答案就两个：basic_records.append(record) 和 == 10
# 上面稳健版保留了这两处，只是外面加了「滚轮预加载 + 超时跳过」。
#
# basic_records = []
# for mail_id in get_ids():
#     record = read_list_mail(mail_id)
#     if record is None:
#         continue
#     basic_records.append(record)
#     if len(basic_records) == 10:
#         break
# print("成功采集：", len(basic_records))
