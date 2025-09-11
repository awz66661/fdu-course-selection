"""
复旦大学研究生抢课程序 - 2024.8
"""
import requests
import threading
import time
import datetime
import re
import json
import os
import logging
from typing import List, Tuple, Optional, Dict, Any
import json


# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)


# 全局计数器，使用锁保护
cnt = 0
cnt_lock = threading.Lock()


def load_config(config_path: str = "config.json") -> Dict[str, Any]:
    """
    从配置文件加载设置
    
    Args:
        config_path: 配置文件路径
        
    Returns:
        Dict[str, Any]: 配置信息
    """
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        logging.error(f"配置文件 {config_path} 未找到")
        raise
    except json.JSONDecodeError:
        logging.error(f"配置文件 {config_path} 格式错误")
        raise


def request(ck: str, classification: str, course_ids: List[str], csrf_token: str, target: str, 
            course_classification_dict: Dict[str, int]) -> Tuple[int, Optional[str]]:
    """
    发送选课请求
    
    Args:
        ck: Cookie字符串
        classification: 课程分类
        course_ids: 课程ID列表
        csrf_token: CSRF令牌
        target: 目标域名
        course_classification_dict: 课程分类字典
        
    Returns:
        Tuple[int, Optional[str]]: (状态码, 课程ID)
    """
    global cnt
    for course_id in course_ids:
        try:
            url = "http://" + target + "/yjsxkapp/sys/xsxkappfudan/xsxkCourse/choiceCourse.do?_=" + str(
                int(time.time() * 1000))

            headers = {
                "Cookie": ck.replace("\n", "").strip(),
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36",
                "Content-Type": "application/x-www-form-urlencoded"
            }

            data = {
                "bjdm": course_id,
                "lx": str(course_classification_dict[classification]),
                "bqmc": classification,
                "csrfToken": csrf_token
            }

            response = requests.post(url, headers=headers, data=data)
            response.raise_for_status()  # 检查HTTP错误

            try:
                response_data = json.loads(response.text)
                if response_data["code"] == 0:
                    with cnt_lock:
                        cnt += 1
                        current_cnt = cnt
                    # print("选课id：{}，状态：{}".format(course_id, data["msg"]))
                    if current_cnt % 20 == 0:
                        print(".", end="")
                    if current_cnt % 1000 == 0:
                        print("")
                else:
                    print("\n选课id：{}，提交选课成功，请查看课表，提交时间：{}".format(course_id,
                                                                      datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
                    print("继续抢课", end="")
                    return response_data["code"], course_id
            except json.JSONDecodeError as e:
                logging.error(f"JSON解析错误: {e}")
                return 0, course_id
        except requests.RequestException as e:
            logging.error(f"网络请求错误: {e}")
            return 0, course_id
        except Exception as e:
            logging.error(f"请求处理错误: {e}")
            return 0, course_id
    return 0, None


def convert_seconds(s: float) -> Tuple[int, int, int]:
    """
    将秒数转换为小时、分钟、秒
    
    Args:
        s: 秒数
        
    Returns:
        Tuple[int, int, int]: (小时, 分钟, 秒)
    """
    h = int(s // 3600)  # 获取小时数
    m = int((s % 3600) // 60)  # 获取剩余的分钟数
    s = int(s % 60)  # 获取剩余的秒数
    return h, m, s


def wait_until(target_time: datetime.datetime) -> None:
    """
    等待到指定时间
    
    Args:
        target_time: 目标时间
    """
    now = datetime.datetime.now()
    if now > target_time:
        target_time += datetime.timedelta(days=1)

    wait_seconds = (target_time - now).total_seconds()
    hours, minutes, seconds = convert_seconds(wait_seconds)
    print("当前时间：{}, ".format(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")), end="")
    print(f"将在 {hours}小时 {minutes}分 {seconds}秒 后开始抢课")
    time.sleep(wait_seconds)


def get_csrf_token(ck: str, target: str) -> Optional[str]:
    """
    获取CSRF令牌
    
    Args:
        ck: Cookie字符串
        target: 目标域名
        
    Returns:
        Optional[str]: CSRF令牌
    """
    url_token = "http://" + target + "/yjsxkapp/sys/xsxkappfudan/xsxkHome/gotoChooseCourse.do"
    headers = {
        "Cookie": ck.replace("\n", "").strip(),
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36",
        "Content-Type": "application/x-www-form-urlencoded"
    }
    
    try:
        response_token = requests.get(url_token, headers=headers)
        response_token.raise_for_status()
        match = re.search(r'id="csrfToken" value=\'([a-f0-9]{32})\'', response_token.text)
        # 获取匹配到的csrfToken值
        csrf_token = match.group(1) if match else None

        if csrf_token is None or csrf_token == "":
            logging.error("无法获取CSRF令牌，可能cookies已过期")
            return None
        return csrf_token
    except requests.RequestException as e:
        logging.error(f"获取CSRF令牌时网络错误: {e}")
        return None
    except Exception as e:
        logging.error(f"获取CSRF令牌时发生错误: {e}")
        return None


def check_ck(ck: str, target: str) -> None:
    """
    定期检查Cookie有效性
    
    Args:
        ck: Cookie字符串
        target: 目标域名
    """
    while True:
        get_csrf_token(ck, target)
        time.sleep(60)


def killer(deadline: datetime.datetime) -> None:
    """
    在指定时间结束后终止程序
    
    Args:
        deadline: 截止时间
    """
    now = datetime.datetime.now()
    if now > deadline:
        deadline += datetime.timedelta(days=1)
    while datetime.datetime.now() < deadline:
        try:
            # 这里应该传入ck和target参数
            # get_csrf_token(ck, target)
            pass
        except Exception as e:
            print("{}, {}".format(e.__str__(), datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            os._exit(0)
        time.sleep(5)
    print("\n抢课结束，当前时间：{}".format(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    os._exit(0)


def main(ck: str, classification_and_course_ids: List[List[str]], start_time: datetime.datetime, 
         end_time: datetime.datetime, target: str, course_classification_dict: Dict[str, int],
         if_start_now: bool = False) -> None:
    """
    主函数
    
    Args:
        ck: Cookie字符串
        classification_and_course_ids: 课程分类和ID列表
        start_time: 开始时间
        end_time: 结束时间
        target: 目标域名
        course_classification_dict: 课程分类字典
        if_start_now: 是否立即开始抢课
    """
    if if_start_now:
        print("立即开始抢课，当前时间：{}".format(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    else:
        wait_until(start_time)
    print("开始抢课，当前时间：{}".format(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

    while True:
        csrf_token = get_csrf_token(ck, target)

        if csrf_token is None:
            raise RuntimeError("cookies过期")

        for classification_and_course_id in classification_and_course_ids:
            if len(classification_and_course_id) == 1:
                continue
            classification = classification_and_course_id[0]
            course_ids = classification_and_course_id[1:]
            code, course_id = request(ck, classification, course_ids, csrf_token, target, course_classification_dict)
            if code == 1:
                # 提交成功
                classification_and_course_id.remove(course_id)
            if len(classification_and_course_id) == 1:
                break
        if all(len(sublist) == 1 for sublist in classification_and_course_ids):
            print("\n抢课结束，当前时间：{}".format(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            break


if __name__ == "__main__":
    # 从配置文件加载设置
    config = load_config()
    
    # 提取的Cookies，有效期约3小时
    ck = config["cookie"]
    
    # 检查Cookie是否为空
    if not ck or ck.strip() == "":
        logging.error("请在config.json中设置有效的Cookie")
        exit(1)
    
    # 以下课程信息需要手动填入, 第一个课程类别可在以下course_classification_dict变量中找到，后面为课程代码
    classification_and_course_ids = config["course_info"]

    # 解析开始和结束时间
    try:
        start_time_parts = config["start_time"].split(":")
        end_time_parts = config["end_time"].split(":")

        if_start_now = config.get("if_start_now", False)
        
        # 确保if_start_now是一个布尔值
        if not isinstance(if_start_now, bool):
            logging.error("if_start_now必须是布尔值(true或false)")
            exit(1)
        
        start_time = datetime.datetime.now().replace(
            hour=int(start_time_parts[0]), 
            minute=int(start_time_parts[1]), 
            second=int(start_time_parts[2]), 
            microsecond=0
        )
        end_time = datetime.datetime.now().replace(
            hour=int(end_time_parts[0]), 
            minute=int(end_time_parts[1]), 
            second=int(end_time_parts[2]), 
            microsecond=0
        )
    except (ValueError, IndexError):
        logging.error("时间格式错误，请检查config.json中的start_time和end_time")
        exit(1)

    # 请求的域名会变动，如果发现启动脚本时报cookie过期，那么可以尝试换域名
    target = config["target"]

    # 以下信息无需改动，改动上面的信息即可
    course_classification_dict = {
        "学位基础课": 8, 
        "专业选修课": 8, 
        "学位专业课": 8, 
        "公共选修课": 9, 
        "第一外国语": 7,
        "政治理论课": 7, 
        "专业外语": 7
    }

    # 启动killer线程
    threading.Thread(target=killer, args=(end_time,), daemon=True).start()
    
    # 运行主程序
    try:
        main(ck, classification_and_course_ids, start_time, end_time, target, course_classification_dict, if_start_now)
    except KeyboardInterrupt:
        print("\n程序被用户中断")
    except Exception as e:
        logging.error(f"程序运行出错: {e}")
    finally:
        print("\n程序结束")