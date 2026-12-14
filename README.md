# 接口 Bot 备用部署（GitHub Actions）

主服务跑在 Muse VM 上（systemd `telegram-interface-bot`）。这个仓库是备用：
主服务挂了时，在 Actions 里启用 `bot.yml` 里注释掉的 schedule（每 5 分钟跑一次），
或手动 Run workflow。

注意：
- 两个轮询不能同时跑，会互相抢消息。启用备用前先确认主服务已停。
- Actions 定时最小间隔 5 分钟，所以备用模式下回复最多延迟约 5 分钟，
  不是主服务的秒回。回复后仍会在 5 秒后删除。
- Token 放在仓库 Settings → Secrets and variables → Actions → `TG_BOT_TOKEN`，
  不要写进代码。
