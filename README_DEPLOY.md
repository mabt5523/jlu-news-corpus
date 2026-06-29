# 吉林大学新闻价值观语料库检索系统

这是一个 Flask 网站，包含页面、静态资源和 `outputWEB_translated` 语料数据。

## PythonAnywhere

如果 Render 免费服务要求绑卡，可以改用 PythonAnywhere。

1. 注册并登录 PythonAnywhere。
2. 打开 `Consoles`，新建一个 `Bash` 控制台。
3. 在 Bash 里执行：

```bash
git clone https://github.com/mabt5523/jlu-news-corpus.git
cd jlu-news-corpus
mkvirtualenv --python=/usr/bin/python3.11 jlu-news-corpus-venv
pip install -r requirements.txt
```

如果 `/usr/bin/python3.11` 不可用，就在 PythonAnywhere 创建 Web App 时选择页面里显示的 Python 版本，并把这里改成同一个版本。

4. 打开 `Web` 页面，点击 `Add a new web app`。
5. 选择 `Manual configuration`，Python 版本选择和虚拟环境一致的版本。
6. 在 `Virtualenv` 一栏填：

```text
/home/YOUR_PYTHONANYWHERE_USERNAME/.virtualenvs/jlu-news-corpus-venv
```

7. 点击页面上的 WSGI 配置文件链接，把里面内容替换为：

```python
import os
import sys

project_home = "/home/YOUR_PYTHONANYWHERE_USERNAME/jlu-news-corpus"
if project_home not in sys.path:
    sys.path.insert(0, project_home)

os.chdir(project_home)

from app import app as application
```

把 `YOUR_PYTHONANYWHERE_USERNAME` 改成你的 PythonAnywhere 用户名。

8. 在 `Static files` 里添加：

```text
URL: /static/
Directory: /home/YOUR_PYTHONANYWHERE_USERNAME/jlu-news-corpus/static
```

9. 点击绿色 `Reload`，网站地址一般是：

```text
https://YOUR_PYTHONANYWHERE_USERNAME.pythonanywhere.com
```

## Render

1. 新建 Web Service。
2. 连接 GitHub 仓库。
3. 环境选择 Python。
4. Build Command:

```bash
pip install -r requirements.txt
```

5. Start Command:

```bash
gunicorn app:app
```

## 本地运行

```bash
pip install -r requirements.txt
python app.py
```

然后访问：

```text
http://127.0.0.1:5000
```
