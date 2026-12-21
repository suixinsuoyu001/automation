from datetime import datetime

import pyautogui

from games.starRail.action.bt_func import check,windows_title
from func.common import *
import keyboard

c = check(windows_title)

fp = open('games/starRail/data/codes.txt', 'r', encoding='utf-8')
codes = [i.replace('\n', '') for i in fp.readlines()]

phone_position = (29, 57)
yk_position = (1285, 1209)
空白位置 = (1272, 1358)
助战角色替换 = (2274, 758)
选择助战角色 = (127, 339)

# 剧情里「消息标识 -> 关闭消息」这一步的最长重试时间（秒）。原来是死循环
# （没有 sleep 也没有超时），截图一坏就会疯狂点击、卡住任务，见 剧情()。
消息循环超时 = 15

def 输入法切英文():
    """点击输入框后立刻把输入法挡回英文（和原神 ys_action.登录 的做法一致）。

    崩铁登录界面和原神一样是 webview：点一下输入框，游戏自己就会把中文
    输入法重新挂上。所以除了在打字前 ``disable_ime_all()``，还要在
    **点中输入框之后**再挡一次：

      * ``force_english_input()``：解除窗口树与输入法的关联（IMM32）；
      * ``set_input_english()``：把该窗口线程的输入语言临时切成英文
        （对付微软拼音这类 IMM32 管不到的 TSF 输入法）。

    调用方（``Control.click_input`` 的 before_input 回调）保证此时游戏在前台，
    输入框已经拿到焦点。
    """
    c.control.hwnd = get_hwnd(windows_title)
    c.control.force_english_input()
    c.control.set_input_english()


def 登录(zh):
    if type(zh) == int:
        zh = c.zhs[zh]
    login_wait = c.waits(['Enter','登出','登录其他账号'])
    if login_wait == 'Enter':
        while True:
            if c.waits(['Enter','注销']) == '注销':
                break
            c.hold_click(phone_position)
            time.sleep(1)
        c.wait_click('注销')
        c.wait_click('确认')
        c.click_until('登出', '退出')
        c.click_until('退出', '登录其他账号')
    if login_wait == '登出':
        c.click_until('登出','退出')
        c.click_until('退出', '登录其他账号')
    elif login_wait == '登录其他账号':
        pass
    c.wait_click('登录其他账号')
    c.wait_click('账号密码')
    # 输入账号密码前屏蔽输入法，防止游戏内切换成中文输入法
    c.control.hwnd = get_hwnd(windows_title)
    c.control.disable_ime_all()
    # 点中输入框时游戏会把输入法重新挂回来 -> 在 before_input 里再挡一次，
    # 这样账号/密码不会经过中文输入法（同原神 登录() 的 force_english_input）
    c.text_input('输入账号', zh, before_input=输入法切英文)
    c.text_input('输入密码', 'zxc147123', before_input=输入法切英文)
    # 账号密码已打完，立刻把输入法/输入语言还给游戏与系统：
    # 游戏内聊天照常能打中文，游戏外其它程序也不受影响
    c.control.enable_ime_all()
    c.control.restore_input()

    c.wait_click('同意')
    c.wait_click_limit('进入游戏')
    if resolution[0] != 2560:
        资料验证()
    c.wait_click_limit('开始游戏')
    c.wait_click('点击进入')
    while True:
        res = c.waits_limit(['Enter','月卡标识'])
        if res == 'Enter':
            time.sleep(0.5)
            if c.waits(['Enter','月卡标识']) == '月卡标识':
                while True:
                    c.click_point(get_position(yk_position))
                    if c.waits_limit(['Enter'], 0.5):
                        break
            focus = get_focus_window()
            if focus and '星穹铁道' in focus:
                c.control.activate()
            break
        elif res == '月卡标识':
            while True:
                c.click_point(get_position(yk_position))
                if c.waits_limit(['Enter'], 0.5):
                    break
        c.send_key('i')


def 资料验证():
    w = c.g_match.waits(['1920/资料验证','1920/开始游戏','1920/点击进入'])
    if w == '1920/资料验证':
        c.g_match.click('1920/资料验证')
        c.g_match.waits(['1920/同意'])
        time.sleep(1)
        c.g_match.click('1920/同意')
        c.g_match.click('1920/输入名字')
        keyboard.write('郭修传', delay=0.01)
        c.g_match.click('1920/输入身份证')
        keyboard.write('370214199711095557', delay=0.01)
        c.g_match.click('1920/常用登录地')
        c.g_match.move('1920/北京')
        pyautogui.scroll(-400)
        c.g_match.move('1920/上海')
        c.g_match.move('1920/上海')
        c.g_match.click('1920/常用设备')
        c.g_match.click('1920/PC')
        c.g_match.click('1920/PC')
        pyautogui.scroll(-1000)
        c.g_match.click('1920/是否绑定第三方账号')
        c.g_match.click('1920/否')
        c.g_match.click('1920/90天')
        c.g_match.click('1920/否2')
        c.g_match.click('1920/最近一次')
        c.g_match.click('1920/崩铁')
        c.g_match.click('1920/选择日期')
        time.sleep(0.5)
        c.g_match.click('1920/1')
        c.g_match.click('1920/提交')


def 批量账号执行(fun1 = None ,fun2 = None, fun3 = None):
    game_start(windows_title)
    c.control.hwnd = get_hwnd(windows_title)
    for zh in c.zhs:
        登录(zh)
        if fun1:
            fun1()
        if fun2:
            fun2()
        if fun3:
            fun3()
    c.check_stop()

def 邮件领取():
    c.waits(['Enter'])
    time.sleep(0.5)
    c.hold_click(phone_position)
    time.sleep(0.5)
    c.waits(['邮件1', '邮件2'], 0.92)
    if c.waits(['邮件1','邮件2'],0.92) == '邮件1':
        c.wait_click('邮件1')
        if c.waits_limit(['全部领取'],2):
            c.wait_click('全部领取')
            time.sleep(1)
            c.click_point(空白位置)
            time.sleep(0.5)
    返回主界面()

def 巡星之礼领取():
    c.waits(['Enter'])
    c.send_key('f1')
    time.sleep(1)
    c.click('奖励领取标识')
    while c.waits_limit(['领取2'],1):
        c.wait_click('领取2')
        c.wait_click('空白位置')
    返回主界面()

def 返回主界面():
    while not c.waits_limit(['Enter'],0.8):
        c.send_key('esc')
        time.sleep(0.3)
    c.control.activate()

def 抽卡兑换(flag = 1):
    c.waits(['Enter'])
    c.send_key('f3')
    c.wait_click('商店兑换')
    c.wait_click('余烬兑换')
    if c.waits_limit(['星轨专票'],1,0.95):
        c.wait_click('星轨专票')
        c.click('添加到最大')
        c.wait_click('确认')
        c.wait_click('空白位置')
    if flag and c.waits_limit(['星轨通票'],1,0.95):
        c.wait_click('星轨通票')
        c.click('添加到最大')
        c.wait_click('确认')
        c.wait_click('空白位置')
    返回主界面()

def 每月抽卡兑换():
    game_start(windows_title)
    c.control.hwnd = get_hwnd(windows_title)
    for zh in c.zhs:
        登录(zh)
        if '003' in zh or '004' in zh or '008' in zh or '009' in zh:
            抽卡兑换(0)
        else:
            抽卡兑换()
    c.check_stop()


# 1 循环战斗 2 单次战斗 （默认队伍1战斗）
def 战斗循环(flag = 1):
    c.wait_click('挑战')
    def 支援():
        c.wait_click('支援2')
        time.sleep(1)
        c.click_point(get_position(助战角色替换))
        time.sleep(0.5)
        c.click_point(get_position(选择助战角色))
        time.sleep(0.5)
        c.click('确认5')
    if c.waits(['确认', '开始挑战']) == '确认':
        return 返回主界面()
    if flag == 1:
        if c.waits(['队伍1', '队伍1选中']) == '队伍1':
            c.click('队伍1')
    elif flag == 2:
        if c.waits(['队伍7', '队伍7选中','队伍5', '队伍5选中']) == '队伍7':
            c.click('队伍7')
        if c.waits(['队伍7', '队伍7选中','队伍5', '队伍5选中']) == '队伍5':
            c.click('队伍5')
        支援()
    elif flag == 3:
        if c.waits(['队伍1', '队伍1选中']) == '队伍1':
            c.click('队伍1')
        支援()
    c.wait_click('开始挑战')
    while True:
        res = c.waits(['C', '再来一次','开拓力补充'],0.9)
        if res == 'C':
            c.click_point(get_position([2352, 66]))
        elif flag == 2 and res == '再来一次':
            c.click('退出关卡')
            break
        elif res == '再来一次':
            c.click('再来一次')
        elif res == '开拓力补充':
            c.click('取消')
            time.sleep(0.5)
            c.click('退出关卡')
            break
        time.sleep(1)
    返回主界面()


def 遗器(n,flag = 1):
    n = int(n)
    c.waits(['Enter'])
    c.send_key('f4')
    c.click(c.waits(['生存索引1','生存索引2']))
    c.move_click('拟造花萼赤','侵蚀隧洞',0.7)
    c.move_wait('副本标识', f'遗器副本{n}')
    c.click_move_item(f'遗器副本{n}','进入')
    战斗循环(flag)


def 行迹(name,flag = 1):
    c.waits(['Enter'])
    c.send_key('f4')
    c.click(c.waits(['生存索引1','生存索引2']))
    # c.move_click('拟造花萼金','拟造花萼赤',0.7)
    c.click('拟造花萼赤',0.7)
    c.move_wait('副本标识', f'行迹{name}')
    c.click_move_item(f'行迹{name}','进入')
    for i in range(6):
        c.click('+')
    战斗循环(flag)


def 每日助战(sign = None):
    if sign == None:
        sign = '行迹毁灭1'
    c.waits(['Enter'])
    c.send_key('f4')
    c.click(c.waits(['生存索引1','生存索引2']))
    # c.move_click('拟造花萼金','拟造花萼赤',0.7)
    c.click('拟造花萼赤',0.7)
    c.click_move_item(sign, '进入')
    c.waits('+')
    for i in range(6):
        c.click('+')
    战斗循环(2)

def 委托领取():
    c.waits(['Enter'])
    time.sleep(0.5)
    c.hold_click(phone_position)
    c.click('委托')
    time.sleep(0.3)
    if c.waits(['委托_领取奖励','委托_派遣中']) == '委托_领取奖励':
        c.click('委托_领取奖励')
        time.sleep(0.5)
        c.click_point(get_position(空白位置))
    返回主界面()

def 旧委托领取():
    now = datetime.now()
    c.waits(['Enter'])
    time.sleep(0.5)
    c.hold_click(phone_position)
    c.click('委托')
    c.waits('i')
    time.sleep(0.3)
    c.click((c.waits(['委托_专属材料1','委托_专属材料2'])))
    if now.hour >=20:
        c.wait_click_limit('领取',0.5)
        c.wait_click_limit('再次派遣',0.5,0.9)
    else:
        c.wait_click_limit('一键领取',0.5)
        c.wait_click_limit('再次派遣',0.5,0.9)
    返回主界面()


def 合成():
    c.waits(['Enter'])
    time.sleep(0.5)
    c.hold_click(phone_position)
    c.click('合成')
    c.click('合成2')
    c.click('确认')
    返回主界面()

def 兑换码():
    c.waits(['Enter'])
    time.sleep(0.5)
    c.hold_click(phone_position)
    for code in codes:
        c.click(c.waits(['点', '点2']))
        c.wait_click('兑换码')
        c.text_input('输入兑换码', code)
        while True:
            c.click('确认')
            w = c.waits_limit(['兑换码已被使用', '确认4'], 1)
            if w == '兑换码已被使用':
                c.wait_click('取消')
                break
            elif w == '确认4':
                c.wait_click('确认4')
                break
    time.sleep(0.5)
    if c.waits(['邮件1','邮件2'],0.92) == '邮件1':
        c.wait_click('邮件1')
        c.wait_click('全部领取')
        c.wait_click('空白位置')
    返回主界面()

def 每日奖励():
    c.waits(['Enter'])
    time.sleep(0.5)
    c.send_key('f4')
    c.click(c.waits(['每日实训1','每日实训2']))

    while c.waits_limit(['领取3'],0.5):
        c.wait_click_limit('领取3',0.5)
        time.sleep(0.2)

    mr_waits = c.waits(['每日奖励','每日奖励2','每日奖励3'])
    if mr_waits == '每日奖励':
        c.click('每日奖励')
    elif mr_waits == '每日奖励2':
        if c.waits(['每日_合成']) == '每日_合成':
            返回主界面()
            合成()
            返回主界面()
            每日奖励()
    返回主界面()

def 无名勋礼():
    返回主界面()
    c.waits(['Enter'])
    time.sleep(0.5)
    c.send_key('f2')
    time.sleep(0.5)
    w1 = c.waits_many(['开启无名勋礼','Enter','无名勋礼任务1', '无名勋礼任务2'])
    if '开启无名勋礼' in w1:
        c.click('开启无名勋礼')
        time.sleep(3)
        c.click_point(空白位置)
        w1 = c.waits_many(['开启无名勋礼', 'Enter', '无名勋礼任务1', '无名勋礼任务2'])

    if 'Enter' in w1:
        return
    if c.waits(['无名勋礼任务1','无名勋礼任务2'],0.95) == '无名勋礼任务2':
        c.click('无名勋礼任务2')
        if c.waits_limit(['一键领取']):
            c.click('一键领取')
            time.sleep(3)
    res = c.waits(['无名勋礼奖励1', '无名勋礼奖励2','无名勋礼奖励3','无名勋礼奖励4'],0.95)
    if res in ['无名勋礼奖励2','无名勋礼奖励3']:
        c.click_until(res,'一键领取2')
        c.click('一键领取2')
    返回主界面()

def 每日(n,type):
    flag = 1
    str = None
    if type.endswith('*'):
        flag = 3
        str = '行迹毁灭特殊'
        type = type[:-1]

    登录(c.zhs[n])
    邮件领取()
    每日助战(str)
    if type.startswith('x'):
        行迹(type.replace('x',''),flag)
    elif type.startswith('y'):
        print(type.replace('y',''),flag)
        遗器(type.replace('y',''),flag)
    委托领取()
    每日奖励()
    无名勋礼()

def 剧情():
    num = 0.85
    while 1:
        other_list = ['L','M','LB','RB','消息标识']
        click_list = ['确认','前往','关闭1','关闭消息','教程翻页','教程翻页2','传送','成就领取','领取','再来一次']
        esc_names = ['空白位置1', '阅读','获得物品']
        res = c.waits_speed(other_list + click_list + esc_names,num)
        if res is None:
            # 这一帧什么都没识别到。原实现直接 continue：一轮要扫十几个模板，
            # 会把一个核烧满，而截图服务 50ms 才出一帧，扫得更快没有意义。
            time.sleep(0.05)
            continue
        log(res+' 识别')
        if res in ['L','M','LB','RB']:
            if c.waits_speed(['确认','对话标识1', '对话标识3', '对话标识2']):
                c.wait_click_limit(c.waits_speed(['确认','对话标识1', '对话标识3', '对话标识2']),0.1)
            else:
                c.click_point(get_position([2090,78]))
                c.click_point(get_position([1942,78]))
                time.sleep(0.3)

        if res in click_list:
            if res == '获得物品':
                c.wait_click_limit(res, 0.05,0.95)
            c.wait_click_limit(res, 0.05,0.8)
        if res in esc_names:
            c.send_key('esc')
        if res == '消息标识':
            # 原实现是 c.click(res) + 「while not 关闭消息: 点(2300,950)」：
            # 既没有 sleep 也没有超时。截图一旦坏掉（画面不再更新，例如窗口
            # 被最小化 / 游戏没响应），「关闭消息」就永远等不到 -> 这里变成
            # 死循环：疯狂点击、每点一次都屏蔽用户输入并抢鼠标（表现就是
            # 任务卡死不再推进、切窗口/切页很卡，游戏窗口也被刷得越来越卡）。
            c.click_speed(res)
            deadline = time.time() + 消息循环超时
            while not c.waits_speed(['关闭消息']):
                if time.time() > deadline:
                    log(f'消息标识：{消息循环超时:g}s 内没等到「关闭消息」，'
                        f'停止点击，交回主循环重试')
                    break
                c.click_point([2300,950])
                time.sleep(0.3)
        time.sleep(0.2)

def 活动():
    while 1:
        num = 0.8
        other_list = []
        click_list = ['ks1','jx1','xyz','qd','sx','zb','kspg','qr','ts']
        esc_names = ['空白位置1', '阅读','获得物品']
        click_list = [f'活动/{i}' for i in click_list]
        res = c.waits_speed(other_list + click_list + esc_names,num)
        if res is None:
            # 同 剧情()：没识别到就小睡，别空转烧一个核
            time.sleep(0.05)
            continue
        log(res+' 识别')
        if res == '活动/s0':
            c.click_point([2300,1250])
        elif res in click_list:
            c.click_speed(res)
        if res in esc_names:
            c.send_key('esc')

    每日助战('行迹毁灭特殊')
if __name__ == '__main__':
    c.save_pic_loc(r'队伍5',0.85)
    log('执行开始')
    c.check_start()
    login_wait = c.waits(['Enter', '登出', '登录其他账号'])
    print(login_wait)
    # 无名勋礼()
    # 委托领取()
    # 行迹('虚无2')
    # 邮件领取()
    # 每日奖励()
    # 无名勋礼()
    # c.control.activate()
    # 活动()
    # 遗器('14')
    # 兑换码()
    c.check_stop()
