import os
import time

import pyautogui
import numpy as np
from PIL import Image
import cv2
from func.common import *

class match():
    def __init__(self,path,num):
        self.path = path
        self.num = num

    def load_image_with_chinese_path(self,path):
        pil_img = Image.open(path).convert('RGB')
        return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

    def find_image_on_screen(self,name, threshold=0.8):
        template_path =  f"{self.path}{name}.png"
        if not os.path.exists(template_path):
            raise FileNotFoundError(f"文件不存在: {os.path.abspath(template_path)}")
        try:
            template = self.load_image_with_chinese_path(template_path)
        except Exception as e:
            raise ValueError(f"读取图片失败: {e}")
        h, w = template.shape[:2]
        screenshot = pyautogui.screenshot()
        screenshot_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        # screenshot_cv = cv2.resize(screenshot_cv, (2560, 1440), interpolation=cv2.INTER_AREA)
        result = cv2.matchTemplate(screenshot_cv, template, cv2.TM_CCOEFF_NORMED)
        yloc, xloc = np.where(result >= threshold)
        rectangles = []
        for (x, y) in zip(xloc, yloc):
            rectangles.append([int(x), int(y), int(w), int(h)])
            rectangles.append([int(x), int(y), int(w), int(h)])  # 为 groupRectangles 提供两次重复输入

        rectangles, _ = cv2.groupRectangles(rectangles, groupThreshold=1, eps=0.5)
        centers = []
        for (x, y, w, h) in rectangles:
            centers.append((int(x + w // 2), int(y + h // 2)))

        return centers

    def click(self,name,num = None, timeout = None):
        """点击屏幕上匹配到的第一个模板图。

        timeout=None（默认）时一直找，找到才返回 —— 老行为不变；
        给了秒数则超时返回 False，交给调用方决定后面怎么办，
        避免「图标永远不出现」时任务一直死等（例如点桌面游戏图标时
        图标被别的窗口挡住、或者根本没显示在当前显示器上）。

        :return: 是否点到了（超时返回 False）
        """
        log(f'click:{name} 开始捕获',level=2)
        if num is None:
            num = self.num
        deadline = time.time() + timeout if timeout else None
        while True:
            matches = self.find_image_on_screen(name,num)
            if matches:
                pyautogui.click(matches[0])
                log(f'click:{name} 已捕获并点击')
                return True
            if deadline is not None and time.time() >= deadline:
                log(f'click:{name} {timeout}s 内未找到，已放弃')
                return False
                break

    def move(self,name,num = None):
        log(f'move:{name} 开始捕获',level=2)
        if num is None:
            num = self.num
        while True:
            matches = self.find_image_on_screen(name,num)
            if matches:
                pyautogui.click(matches[0])
                log(f'move:{name} 已捕获并移动',level=2)
                break

    def wait(self,name,num = None):
        if num is None:
            num = self.num
        while True:
            matches = self.find_image_on_screen(name,num)
            if matches:
                break

    def waits(self,names, num=None):
        log(f'waits:{names} 开始捕获',level=2)
        if num is None:
            num = self.num
        while True:
            for name in names:
                matches = self.find_image_on_screen(name,num)
                if matches:
                    time.sleep(0.2)
                    log(f'wait: {name} 已找到',level=2)
                    return name

    def waits_limit(self,names,t = 3, num=None):
        log(f'waits:{names} 开始捕获',level=2)
        if num is None:
            num = self.num
        start_time = time.time()
        while True:
            for name in names:
                matches = self.find_image_on_screen(name,num)
                if matches:
                    time.sleep(0.2)
                    log(f'wait: {name} 已找到')
                    return name
                if time.time() - start_time > t:
                    log(f'waits_limit:{name} 未捕获，超时取消')
                    return None

    def click_num(self,name,n):
        while True:
            matches = self.find_image_on_screen(name)
            if matches:
                pyautogui.click(matches[n])
                break


if __name__ == '__main__':
    # time.sleep(2)
    # path = 'E:\python\pythonAuto\games/mc/image/'
    # g_match = match(path,0.9)
    #
    # g_match.click('账号标识')
    pyautogui.moveTo([1042, 85])