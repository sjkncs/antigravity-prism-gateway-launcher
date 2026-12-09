# Antigravity + Obsidian Prism on Windows

这份仓库记录一套已经在 Windows 桌面运行过的配置。Antigravity 负责对话和模型选择，用户账户下的本地转发服务负责供应商认证，Obsidian Prism 提供桌面界面增强。复现需要已安装的兼容 Agent、Prism 和已获授权的模型网关。

## 认证与请求路径

Agent 的模型网关由用户目录中的 `.gemini/config/config.json` 配置。将示例中的 gateway 和 models 字段合并到现有配置，保留插件和其他用户设置。示例名称与令牌需要替换为自己的值。

```text
Agent → 127.0.0.1:39863/v1/chat/completions → HTTPS provider → model
```

该安装的 language server 含有 GatewayAuthClient、企业网关登录状态处理和模型发现实现。观察到的配置启用了 gateway，选择 openai 协议，并提供本地 Bearer 令牌。转发器核验令牌，按模型名选择供应商凭据，再转发流式响应。原安装中 Claude、GPT 使用当前 Windows 用户的加密凭据，Gemini 使用用户在 CC Switch 中选择的提供方配置。Prism 和 ChatGPT 均不位于上游模型请求路径。

## 唤起已有安装

在已安装 Prism 启动器的 Windows 用户会话中打开 PowerShell，传入实际脚本路径。

```powershell
.\Start-Agent.ps1 -PrismLauncher 'F:\AntigravityStudio\Start-Prism.ps1'
```

原启动器首先检查本地模型目录，必要时启动 Windows 用户计划任务 `Antigravity Local Model Router`。该任务启动 Node 转发器，然后启动器打开 Agent 并连接 Prism 后台。仓库中的包装脚本复用这个入口，随后单独输出网关模型数量。只检查接口可以运行 `.\Test-Gateway.ps1`。

## 复核记录

| 日期 | 观察点 | 结果 |
| --- | --- | --- |
| 2026-12-06 | 独立退出监测 | ChatGPT 窗口关闭、Codex 进程退出后，原 Agent 和 IDE 窗口仍响应。本地目录返回 11 个模型，路由收到 Sonnet 回复。 |
| 2026-12-06 | IDE 界面测试 | ChatGPT 可见窗口数降到零后，从 IDE 发送短消息并在界面读到预期回复。该轮仍有后台进程。 |
| 2026-12-09 | 再次调用原 Prism 入口 | Windows UI Automation 发现可响应的 Antigravity 顶层窗口。匿名目录请求返回 401，带本地令牌的请求返回 200 和 11 个模型。 |

目录返回 200 说明本地认证和模型清单可用。验证某个上游模型时，在新对话选择该模型并检查实际回复。端口连接失败时检查计划任务和监听服务。收到上游余额错误时核对该模型对应的供应商账户。首次安装的登录界面是否受当前发行版或组织配置约束，请以该版本的初始化流程为准。
