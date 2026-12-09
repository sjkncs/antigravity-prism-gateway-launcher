# Antigravity gateway for Windows and macOS

## 从自己的 fork 安装 Prism、桌面入口和 TokenEconomizer

用 `git clone --recurse-submodules <你的 fork 地址>` 下载。已有克隆运行 `git submodule update --init`。首次配置用 Python 3.10+，并安装 Antigravity App 和 CLI（agy）。

1. 安装固定版本的 [Obsidian Prism 1.0.8](https://github.com/RMvdesi/obsidian-prism/releases/tag/v1.0.8)。Windows x64 运行该版安装程序。Intel Mac 和 Apple Silicon Mac 使用 universal DMG，将 Obsidian Prism.app 拖进 Applications 并打开一次，以注册用户登录后台服务。
2. 按下节执行 `connect.py --test-all`，网关地址、自己的 API Key 和模型目录将保存在用户配置中。直接连接 HTTPS 网关的用户重开电脑后只需要恢复网络和 VPN。
3. Windows 运行 `py -3 desktop.py`。自定义安装路径使用 `--app "完整的 Antigravity.exe 路径"`，已有配套路由启动器使用 `--launcher "完整的 Start-Prism.ps1 路径"`。Mac 运行 `python3 desktop.py`。桌面入口直接引用本机安装位置，移动仓库后仍可使用。首次切换入口时保存工作，完全退出 Agent，再从新入口打开。
4. 随仓库提供的 [Microsoft TokenEconomizer 源码与 MIT 许可](vendor/TokenEconomizer) 由 Git 子模块固定版本。Windows 运行 `py -3 token_skills.py --install`，Mac 运行 `python3 token_skills.py --install`。脚本构建并验证 agy 插件，安装包保存在用户目录。运行一次新会话后，在 Mac 用 `~/.tokeneconomizer/bin/te --host antigravity status` 检查记录。在 Windows，从 `%USERPROFILE%\.local\share\antigravity-prism-gateway\bundles\TokenEconomizer-7993da53\scripts` 运行 `.\te.cmd --host antigravity status`。按需用同一命令把 `status` 换为 `config set microskills=envfacts` 启用环境知识学习。上游对 agy 的支持标记为实验性。核对桌面会话的实际触发情况时，发送新消息后检查该时间段的处理记录。

复核持久化时，可重启电脑并恢复 VPN，从新桌面入口打开 Agent，确认 Prism 看板出现，选择配置好的模型发送消息，然后查看 TokenEconomizer 状态。各 fork 使用同一份安装代码，每人的模型可用性和用量取决于自己的供应商账户。

## Windows、Intel Mac 和 Apple Silicon Mac

从 [Google 官方下载页](https://antigravity.google/download/) 安装对应芯片的 Antigravity App。Mac 选择 Intel 或 Apple Silicon 安装包，按当前发行版要求使用 macOS 13 或更高版本。准备 Python 3.9+ 和支持 OpenAI 兼容模型目录及聊天接口的网关。在仓库目录运行适合自己平台的命令。

macOS 终端（Intel 和 Apple Silicon 共用）

```sh
python3 connect.py --test-all
```

写入成功后，保存工作，按 Command-Q 完全退出，再运行 `open -a Antigravity`。配置默认保存在当前用户的 `~/.gemini/config/config.json`。在新会话打开模型栏，选择刚验证的模型，发送一条消息核对回复。

Windows PowerShell

```powershell
py -3 connect.py --test-all
```

输入服务商的网关地址（域名或以 /v1 结尾的 HTTPS 地址）和自己的 API Key。脚本会读取该 Key 可见的模型目录，并给每个 ID 发送一次可能计费的简短对话。成功返回文字的模型将写入用户的模型菜单，终端会列出失败的 ID。保存工作，完全退出并重新打开 Agent，在输入框下方展开模型列表，选一个模型发送消息。Prism 可沿用已有安装。直连模式下，模型请求直接发往填写的网关。

若目录很大，运行 `py -3 connect.py --model 指定模型ID` 可只测试一个模型并导入整个目录，包括供应商列出的非聊天模型。使用 `--check-only` 可先验证连接。每次重新运行都会重新拉取目录。配置和同目录的恢复备份含有访问密钥，请保存在自己的用户目录。使用代理的电脑应让 Python 和 Agent 都能访问供应商的同一地址。

## 原安装的本地转发路径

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
