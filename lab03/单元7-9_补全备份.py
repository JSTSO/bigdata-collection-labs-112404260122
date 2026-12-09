# lab03 单元7、8、9 补全代码备份
# 用途：JupyterLab 标签页自动保存会覆盖外部写入。万一又被覆盖，选中对应单元格整段粘贴即可。
# 前置：单元1~6 已跑通（单元5 输出「成功采集： 10」、单元6 输出「CSV记录数： 10」）。
#
# 关键发现：页面有两个 .ui-float-scroll-body ——
#   第0个 .ui-float-scroll-body.sidebar-menus（左侧菜单，scrollH≈632，滚动范围仅100）
#   第1个 纯 .ui-float-scroll-body（含 .mail-list-page-item，scrollH≈2772）
# find_element 默认取第0个，滚动会失效且「已到列表末尾」提前 break。
# 必须用 .ui-float-scroll-body:not(.sidebar-menus) 精确定位第1个。

# ==================== 单元7：批次解析和滚动循环 ====================
# 单元7：补全批次解析和滚动循环
from selenium.common.exceptions import TimeoutException

# 页面有两个 .ui-float-scroll-body：第0个是左侧菜单，第1个才是邮件列表。
# 用 :not(.sidebar-menus) 精确定位，否则取到菜单容器会导致滚动无效。
SCROLL_CSS = ".ui-float-scroll-body:not(.sidebar-menus)"
wait._timeout = 5   # 临时缩短等待，避免无名片邮件每封等20秒

def get_box():
    return wd.find_element(By.CSS_SELECTOR, SCROLL_CSS)


def parse_batch(mail_ids, seen_ids, include_details=False, max_mails=0):
    result = []
    for mail_id in mail_ids:
        if max_mails and len(seen_ids) >= max_mails:
            break
        if mail_id in seen_ids:  # 判断这个ID是否已在集合中
            continue
        try:
            record = read_list_mail(mail_id)
        except TimeoutException:
            continue   # 广告/系统邮件没有联系人名片，跳过这一封
        if record is None:
            continue
        if include_details:
            # read_detail在第四阶段定义；本阶段False，不执行这里。
            record.update(read_detail(mail_id))
        result.append(record)
        seen_ids.add(mail_id)
    return result


def collect_batches(include_details=False, max_mails=0):
    # 每次开始这一轮采集，都回到顶部，并新建本轮集合。
    wd.find_element(*inbox).click()
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ROW_CSS)))
    wd.execute_script("arguments[0].scrollTop = 0", get_box())
    records, seen_ids = [], set()

    for batch in range(3):  # 本实验共3批
        top = wd.execute_script("return arguments[0].scrollTop", get_box())
        result = parse_batch(get_ids(), seen_ids, include_details, max_mails)
        records.extend(result)
        print(f"第{batch + 1}批，新增{len(result)}，累计{len(seen_ids)}")
        if batch == 2 or (max_mails and len(seen_ids) >= max_mails):
            break

        # 定位和悬停可能自动滚动，所以仍按本批开始位置计算。
        box = get_box()
        height = wd.execute_script("return arguments[0].clientHeight", box)
        full_height = wd.execute_script("return arguments[0].scrollHeight", box)
        next_top = min(top + height, full_height - height)
        if next_top <= top:
            print("已到列表末尾")
            break
        old_ids = get_ids()
        wd.execute_script("arguments[0].scrollTop = arguments[1]", box, next_top)
        wait.until(lambda d: get_ids() != old_ids)  # 重新取ID列表，等待内容改变
    return records, seen_ids


# ==================== 单元8：执行3批，复用pandas保存函数 ====================
# 单元8：执行3批，复用pandas保存函数
PAGE_COLUMNS = ["邮件ID"] + BASIC_COLUMNS
page_records, seen_ids = collect_batches()
page_path = save_records(page_records, "mail_pages.csv", PAGE_COLUMNS)
page_df = read_records(page_path)
print("CSV记录数：", len(page_df))
print("唯一ID数：", page_df["邮件ID"].nunique())
print("重复ID数：", page_df["邮件ID"].duplicated().sum())


# ==================== 单元9：重放已采集的ID，验证去重 ====================
# 单元9：重放已采集的ID，验证去重
replay_ids = [r["邮件ID"] for r in page_records[:5]]
assert replay_ids, "先成功采集一些邮件，再做重复验证"
before = page_path.read_bytes()
replayed = parse_batch(replay_ids, seen_ids)
print("重复采集新增：", len(replayed))
save_records(page_records + replayed, "mail_pages.csv", PAGE_COLUMNS)
print("CSV内容未变：", before == page_path.read_bytes())


# ==================== 填空答案速查 ====================
# 单元7：
#   SCROLL_CSS            -> ".ui-float-scroll-body:not(.sidebar-menus)"
#   if ____               -> mail_id in seen_ids
#   result.____(record)   -> append
#   seen_ids.____(mail_id)-> add
#   range(____)           -> 3
#   min(____, ...)        -> top + height        （指导书267行明示）
#   lambda d: ____        -> get_ids()
# 单元8：collect_batches / save_records / read_records / nunique
# 单元9：parse_batch / save_records
# 完成证据：3批日志 + CSV记录数=唯一ID数 + 重复ID数=0 + 重复采集新增：0 + CSV内容未变：True
