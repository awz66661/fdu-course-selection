# 复旦大学研究生辅助选课程序 - 使用说明


## 使用步骤

1. **安装依赖**：
   ```
   pip install -r requirements.txt
   ```

2. **配置信息**：
   - 打开`config.json`文件
   - 设置你的Cookie信息（获取方法见下方说明）
   - 配置课程信息、开始时间和结束时间

3. **运行程序**：
   - 双击`run.bat`文件，或
   - 在命令行中运行：`python course_improved.py`

## Cookie获取方法

1. 在电脑浏览器中登录你的选课账号
2. 按下"F12"或鼠标右键后点击"检查"，打开开发者工具
3. 点击"Network"（网络）标签
4. 按下"F5"刷新页面
5. 在左下侧出现的请求列表中随便点击一个
6. 在右侧的"Request Headers"中找到"Cookie"对应的完整内容
7. 将Cookie内容复制到config.json文件的cookie字段中

## 配置文件说明

```json
{
  "cookie": "",                     // 你的Cookie信息
  "course_info": [                  // 课程信息
    ["公共选修课", "2025202601GEEC10314.04"],
    ["专业选修课", "2025202601CS50034.01"]
  ],
  "if_start_now": false,            // 是否立即开始抢课，true为立即开始，false为等待start_time时间
  "start_time": "12:57:30",         // 抢课开始时间
  "end_time": "13:10:30",           // 抢课结束时间
  "target": "yjsxk.fudan.sh.cn"     // 目标域名
}
```

## 注意事项

1. 请在每次使用前重新获取Cookie（有效期约3小时）
2. 请勿将包含个人信息的config.json文件分享给他人或上传到公开仓库
3. 建议提前5分钟设置好程序，但不要提前太早，防止学校服务器压力过大
4. 成功提交选课后，程序会自动提示对应的课程ID