# 吉林大学新闻价值观语料库检索系统

这是可部署到 Render 或 Railway 的 Flask 版本，包含页面、静态资源和 `outputWEB_translated` 语料数据。

## Render

1. 新建 Web Service。
2. 连接包含本目录文件的 GitHub 仓库。
3. 环境选择 Python。
4. Build Command:
   `pip install -r requirements.txt`
5. Start Command:
   `gunicorn app:app`
6. 部署完成后，Render 会生成一个公开访问链接。

也可以使用 `render.yaml` 作为 Blueprint。

## Railway

1. 新建 Project。
2. 连接包含本目录文件的 GitHub 仓库，或用 Railway CLI 上传。
3. Railway 会读取 `railway.json`。
4. 部署完成后，在 Settings/Networking 里生成公开域名。

## 本地运行

```bash
pip install -r requirements.txt
python app.py
```

然后访问：

`http://127.0.0.1:5000`
