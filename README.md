# 空崎日奈 Momotalk 聊天机器人

基于 Flask 的关键词触发式角色聊天机器人，网页版界面。

## 本地运行

```bash
pip install -r requirements.txt
python app.py
```

浏览器打开 http://localhost:5000

## 部署到 Render（免费公网网址）

### 前置准备
- 一个 GitHub 账号
- 一个 Render 账号（用 GitHub 登录即可，免费）

### 第一步：把代码传到 GitHub

1. 登录 GitHub，点右上角 **+** → **New repository**
2. 仓库名随便填（比如 `hina-chat`），选 **Public**，点 **Create repository**
3. 把本项目的所有文件（`app.py`、`requirements.txt`、`render.yaml`）上传到仓库
   - 可以直接在仓库页面点 **Add file** → **Upload files** 拖进去
   - 或者用 git 命令：
     ```bash
     git init
     git add .
     git commit -m "init"
     git branch -M main
     git remote add origin https://github.com/你的用户名/hina-chat.git
     git push -u origin main
     ```

### 第二步：在 Render 上创建服务

1. 打开 https://render.com ，用 GitHub 账号登录
2. 点右上角 **New +** → **Web Service**
3. 找到你刚建的仓库，点 **Connect**
4. 配置页面填写：
   - **Name**：`hina-chat`（这个会变成网址的一部分，如 `hina-chat.onrender.com`）
   - **Region**：选 `Singapore`（新加坡，离国内近，访问快）
   - **Runtime**：`Python 3`
   - **Build Command**：`pip install -r requirements.txt`
   - **Start Command**：`gunicorn app:app`
   - **Instance Type**：选 **Free**（免费）
5. 点 **Deploy Web Service**

### 第三步：等待部署完成

- 部署过程约 2-5 分钟，日志里出现 `Listening at: http://0.0.0.0:10000` 就说明成功了
- 页面顶部会显示你的网址，类似：**https://hina-chat.onrender.com**
- 打开就能用，把这个链接发给别人也能访问

## 注意事项

- **免费版休眠**：15 分钟没人访问会自动休眠，下次打开需要等 10-30 秒唤醒，属正常现象
- **关键词修改**：编辑 `trigger_words.txt` 即可增删触发词，改完重新部署生效
- **台词修改**：直接编辑 `app.py` 里的 `dialogue_lib`，改完 push 到 GitHub，Render 会自动重新部署
- 如需绑定自己的域名（如 `chat.你的域名.com`），在 Render 服务设置里的 **Custom Domains** 添加，然后去域名服务商加一条 CNAME 解析即可
