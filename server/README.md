# Knowledge Studio 版本服务

需要 Python 3.10 或更新版本。依赖均为标准库。复制 .env.example 到部署目录的 .env，为每个账户配置独立的随机令牌。在 Linux 或 macOS 下运行以下命令。

```sh
set -a
. ./.env
set +a
python3 server.py
```

默认监听 127.0.0.1:8787。跨设备部署时，用 HTTPS 反向代理转发到该地址，并限制请求体和连接超时。设置 KS_WEB_ROOT 可在同一来源提供网页生产目录。网页中的「可移植知识包与格式迁移 → 服务器版本」可读取版本、上传本地包及下载导入。手机的「同步」入口接受 HTTPS 地址和令牌。用户及权限依服务端环境变量配置。

所有 API 请求需要 Authorization Bearer 令牌。服务端以令牌对应的账户划分存储空间。版本记录不可覆盖，恢复旧版时下载历史版本，再以最新版本号为基准上传。SQLite 数据库使用 WAL。在线备份可使用 SQLite backup API。

| 方法和路径 | 作用 |
| --- | --- |
| GET /v1/changes?after=N | 自游标 N 之后最多 256 项已提交版本变更，返回继续查询的 after。只读本账户。 |
| GET /v1/packages | 列出本账户的 ID 与最新 revision |
| GET /v1/packages/{id} | 下载最新 .kspkg，ETag 为带双引号的版本号 |
| GET /v1/packages/{id}?revision=N | 下载历史版本 |
| PUT /v1/packages/{id} | 请求体为包字节，If-Match 为带引号的基准版本，新建填 "0"。成功返回 201，并发冲突返回 409，损坏返回 422 |
| POST /v1/packages/{id}/uploads | Upload-Length 指定总字节数，If-Match 指定基准版本。返回 upload 会话 ID |
| GET /v1/uploads/{upload} | 获取已持久保存的 offset 和 size |
| PATCH /v1/uploads/{upload} | Upload-Offset 须等于当前偏移，每次最多 4 MiB。最后一块触发包验证和版本提交 |
| DELETE /v1/uploads/{upload} | 放弃未完成的上传并清理分块 |

服务使用本地 SQLite BLOB 存储。此版本支持整包和分块上传、完整版本下载。公共分享链接、第三方身份提供商、跨设备字段级合并、远程计算和外部对象存储适配仍待实现。
