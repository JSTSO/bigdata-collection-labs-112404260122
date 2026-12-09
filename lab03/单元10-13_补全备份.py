# lab03 单元10~13 补全备份（2026-12-02）
# 这不是可直接整体运行的脚本！请在 JupyterLab 里按「单元」分别复制进对应单元格。
#
# ===== 本阶段最大的坑：正文在 shadow DOM 里 =====
# QQ 邮箱新版 wx.mail.qq.com 把邮件正文渲染在 shadow DOM 中：
#   .xmail-html-render-shadow-wrap > div  是 shadow host（空 div，无 class）
#   host.shadowRoot.querySelector('.xmail-html-render-content').innerText  才是真正文（实测 1117 字）
#   host.innerText / host.textContent / .mail-detail-content 全部是 0
#   Selenium 的 By.CSS_SELECTOR 不穿透 shadow root，get_attribute("innerText") 直接读会拿到空串。
# 因此单元10 用 mirror_body() 把 shadow 内的可见文字复制到主文档的 #xmail_body_mirror，
# BODY_CSS 指向它，模板里的 EC.presence_of_element_located + get_attribute 就能原样用。
#
# ===== BACK（返回控件）=====
# 详情页工具栏是写死文字 "Back" 的 .xmail-ui-btn（class 里没有 back 字样，.gg-back-btn 为 0 个）。
# 用 XPath 按文字 + @data-a11y='button' 定位，中英文界面都兼容；实测命中 1 个可见按钮，点击可返回列表。
#
# ===== 单元11 报 ElementClickInterceptedException 的坑（2026-12-02 实测）=====
# 报错：element click intercepted ... Other element would receive the click:
#       <div class="xmail-cmp-account-basic-info">   （联系人名片浮层）
# 原因：单元4 read_list_mail() 最后悬停发件人读邮箱，函数返回时鼠标仍停在发件人上，
#       名片浮层没关；parse_batch 紧接着调 read_detail() 点主题，名片正好盖住主题。
#       实测 hover 后主题中心点命中 .xmail-cmp-account-basic-info（hitInCard=true），
#       所以 Selenium 判定点击会被名片接走，抛 ElementClickInterceptedException。
# 修复：read_detail() 点主题前先把鼠标移到本行 TIME_CSS 上，等 EMAIL_CSS 名片消失，
#       再 click；万一还被拦，用 JS arguments[0].click() 兜底（React 能收到，实测可进详情）。
#       两条路径都已用 CDP 真鼠标事件实测通过。
#
# ===== 选做单元13 =====
# 当前收件箱没有可实测的附件邮件（滚动 5 批只在一封 Microsoft 邮件里扫到 attach 字样，
# 点开详情后附件区域为 NONE），所以 ATTACH_CSS / DOWNLOAD 给的是 QQ 邮箱新版常见写法，
# 属于选做，未实测。不做选做时整个单元13 都不要运行；DOWNLOAD_ATTACHMENTS 保持 False。
# 函数里 cards 为空会直接 return ""，不会误下载，正文照常保存。

# ======================= 单元10 =======================
# 单元10：补全正文处理函数
# QQ邮箱把邮件正文渲染在 shadow DOM 里，Selenium 的 CSS 选择器读不到；
# 先用 mirror_body() 把 shadow 内的可见文字复制到主文档，再由 BODY_CSS 读取。
import time
from selenium.common.exceptions import ElementClickInterceptedException

BODY_CSS = "#xmail_body_mirror"      # 正文镜像节点（由 mirror_body() 写入）
BACK = (By.XPATH,
        '//*[normalize-space(text())="Back" or normalize-space(text())="返回"]'
        '/ancestor-or-self::*[@data-a11y="button"][1]')
DOWNLOAD_ATTACHMENTS = False  # 必做先保持False；选做补全后才开启。
wait._timeout = 20            # 单元7曾缩到5秒，详情渲染需要更长等待


def mirror_body():
    # 把 shadow DOM 里的正文可见文字复制到主文档，供 BODY_CSS 读取。
    return wd.execute_script("""
    var wrap = document.querySelector('.xmail-html-render-shadow-wrap');
    var host = wrap && wrap.firstElementChild;
    var sr = host && host.shadowRoot;
    var inner = sr && (sr.querySelector('.xmail-html-render-content') || sr.lastElementChild);
    var text = inner ? (inner.innerText || '').trim() : '';
    var box = document.getElementById('xmail_body_mirror');
    if (!box) {
        box = document.createElement('div');
        box.id = 'xmail_body_mirror';
        box.style.cssText = 'position:fixed;left:-99999px;top:0;width:700px;';
        document.body.appendChild(box);
    }
    box.textContent = text || '（纯图片邮件，正文无可见文字）';
    return text.length;
    """)


def read_detail(mail_id):
    top = wd.execute_script("return arguments[0].scrollTop", get_box())
    row = get_row(mail_id)
    # 单元4读邮箱时鼠标停在发件人上，弹出的联系人名片会盖住主题，
    # 直接点主题会报 ElementClickInterceptedException。先把鼠标移到时间列，
    # 等名片收起，再点主题。
    ActionChains(wd).move_to_element(
        row.find_element(By.CSS_SELECTOR, TIME_CSS)
    ).perform()
    wait.until(EC.invisibility_of_element_located(
        (By.CSS_SELECTOR, EMAIL_CSS)
    ))
    subject = row.find_element(By.CSS_SELECTOR, SUBJECT_CSS)
    try:
        subject.click()
    except ElementClickInterceptedException:
        # 浮层没退干净时，用 JS 点击主题（React 能收到，实测可进入详情）。
        wd.execute_script("arguments[0].click()", subject)
    try:
        # 等详情页出现，再等 shadow 正文渲染（纯图片邮件最多等3秒后继续）
        wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, ".mail-detail-content"))
        for _ in range(10):
            if mirror_body() > 0:
                break
            time.sleep(0.3)
        body_node = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, BODY_CSS)))
        body = body_node.get_attribute("innerText").strip()
        files = ""
        if DOWNLOAD_ATTACHMENTS:
            # 可选函数在单元13定义，关闭时不会调用。
            files = download_attachments(mail_id)
        return {"正文": body, "附件文件": files}
    finally:
        # 无论正文处理是否成功，都尝试返回列表。
        wd.find_element(*BACK).click()
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, SCROLL_CSS)))
        wd.execute_script("arguments[0].scrollTop = arguments[1]", get_box(), top)
        wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, f'{ROW_CSS}[data-mailid="{mail_id}"]')
        ))

# ======================= 单元11 =======================
# 单元11：先试3封
DETAIL_COLUMNS = PAGE_COLUMNS + ["正文", "附件文件"]

# 先验证3封：进入详情、读正文、返回后继续。
trial_records, _ = collect_batches(include_details=True, max_mails=3)
trial_path = save_records(trial_records, "mail_details_trial.csv", DETAIL_COLUMNS)
trial_df = read_records(trial_path)
print(trial_df[["邮件ID", "正文"]].assign(正文长度=trial_df["正文"].str.len()))

# ======================= 单元12 =======================
# 单元12：正式采集3批并保存
detail_records, _ = collect_batches(include_details=True)
detail_path = save_records(detail_records, "mail_details.csv", DETAIL_COLUMNS)
detail_df = read_records(detail_path)
print("正文CSV记录数：", len(detail_df))
print("重复ID数：", detail_df["邮件ID"].duplicated().sum())

# ======================= 单元13（选做）=======================
# 单元13：选做附件下载框架
# 选做：不做就【整个单元格都不要运行】；运行会执行末尾的3封试采。
# 当前收件箱没有找到可实测的附件邮件，下面两个选择器按QQ邮箱新版常见DOM给出，
# 若确实要下载附件，请先在开发者工具里核对附件卡片与"下载"控件后替换。
ATTACH_CSS = ".mail-detail-attach-item"        # 附件卡片
DOWNLOAD = (By.XPATH,
            ".//*[contains(@class,'download') or contains(.,'Download') or contains(.,'下载')]")  # 卡片内"下载"控件


def download_attachments(mail_id):
    cards = wd.find_elements(By.CSS_SELECTOR, ATTACH_CSS)
    if not cards:
        return ""
    folder = PRIVATE / "attachments" / mail_id
    folder.mkdir(parents=True, exist_ok=True)
    wd.execute_cdp_cmd("Browser.setDownloadBehavior", {
        "behavior": "allow", "downloadPath": str(folder.resolve())
    })
    files = []
    for card in cards:
        before = set(folder.iterdir())
        card.find_element(*DOWNLOAD).click()

        def completed(d):
            added = set(folder.iterdir()) - before
            if added and all(p.is_file() and p.suffix != ".crdownload"
                             and p.stat().st_size > 0 for p in added):
                return added
            return False

        added = WebDriverWait(wd, 90).until(completed)
        files.extend(str(p.relative_to(PRIVATE)) for p in added)
    return "\n".join(files)


# 只验证3封；不会覆盖上面的正式正文CSV。
DOWNLOAD_ATTACHMENTS = True
attachment_records, _ = collect_batches(include_details=True, max_mails=3)
attachment_path = save_records(
    attachment_records, "mail_attachments_trial.csv", DETAIL_COLUMNS
)
print(read_records(attachment_path)[["邮件ID", "附件文件"]])
DOWNLOAD_ATTACHMENTS = False

# ======================= 填空答案速查 =======================
# 单元10：
#   BODY_CSS = "#xmail_body_mirror"   （shadow 正文镜像节点，见 mirror_body）
#   BACK = (By.XPATH, '//*[normalize-space(text())="Back" or ...]/ancestor-or-self::*[@data-a11y="button"][1]')
#   row.find_element(...).click()                    -> click
#   EC.presence_of_element_located(...)             -> presence_of_element_located
#   body_node.get_attribute("innerText")            -> get_attribute
#   wd.find_element(*BACK).click()                  -> click
#   wd.execute_script(..., get_box(), top)          -> top（恢复进入详情前的滚动位置）
# 单元11：collect_batches(include_details=True, max_mails=3) / save_records / read_records / .str.len()
# 单元12：collect_batches(include_details=True) / save_records / read_records / .duplicated()
# 单元13：ATTACH_CSS（附件卡片 class）、DOWNLOAD=(By.XPATH, ".//...Download...")、card.find_element(*DOWNLOAD).click()
#
# 预期完成证据：
#   单元11 打印 3 行「邮件ID / 正文 / 正文长度」，正文是详情全文（几百~上千字）而不是列表摘要；
#   单元12 打印 3 行「第N批」日志、正文CSV记录数 21 左右、重复ID数 0；
#   CSV 在 lab03/private_data/mail_details.csv，共 7 列（邮件ID/发件人/邮箱/主题/时间/正文/附件文件）。
