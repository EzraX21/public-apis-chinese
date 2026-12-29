# 参与贡献 public-apis

> 大家提交的大量 pull request 与社区参与令人感激，但其中一些 pull request 专门用于推广提供付费方案的公司 API。这份 API 清单不是营销工具，而是帮助社区快速、轻松地构建应用并使用免费公开 API 的工具。被认定为营销意图的 pull request 将不会被接受。
>
> 请确保你要添加的 API 在提交前拥有完整的免费访问权限，或至少提供免费层级，并且不要求先购买某台设备/服务。会被拒绝的例子：一个用于控制智能插座的 API——API 本身免费，但你必须购买智能设备。
>
> 感谢理解！ :)

## Formatting

当前的 API 条目格式：

| API | 描述 | Auth | HTTPS | CORS | 调用此 API |
| --- | --- | --- | --- | --- | --- |
| API 标题（链接到 API 文档） | API 的描述 | 此 API 是否需要认证？ * | 此 API 是否支持 HTTPS？ | 此 API 是否支持 [CORS](https://developer.mozilla.org/en-US/docs/Web/HTTP/CORS)？ * | [此 API 是否有公开的 Postman Collection？](https://learning.postman.com/docs/publishing-your-api/run-in-postman/creating-run-button/) |

条目示例：

```
| [NASA](https://api.nasa.gov) | NASA data, including imagery | No | Yes | Yes | [Run in Postman Button]
```

\* 目前，`Auth` 字段仅接受以下输入：

* `OAuth` - _该 API 支持 OAuth_
* `apiKey` - _该 API 使用私钥字符串/token 进行认证——请尽量使用正确的参数_
* `X-Mashape-Key` - _可能需要发送的请求头名称_
* `No` - _该 API 无需认证即可使用_
* `User-Agent` - _随请求发送给该 API 的请求头名称_

\* 目前，`CORS` 字段仅接受以下输入：

* `Yes` - _该 API 支持 CORS_
* `No` - _该 API 不支持 CORS_
* `Unknown` - _尚不清楚该 API 是否支持 CORS_

\* 对于 Call this API 这一列，请添加指向 Postman collection 的链接。你可能需要先[创建一个 collection](https://learning.postman.com/docs/getting-started/first-steps/creating-the-first-collection/) 才能创建 Run in Postman 按钮。


_如果没有正确的 [CORS 配置](https://developer.mozilla.org/en-US/docs/Web/HTTP/CORS)，API 将只能在服务端使用。_

在你的 fork 上创建好包含修改的分支后，就可以[发起 pull request][pr-link] 了。


*向 Public APIs 提交 Pull Request 时，请遵循以下准则*

## MCP Servers

[Model Context Protocol](https://modelcontextprotocol.io) 服务器与 REST API 分开列出，位于 [MCP Servers](README.md#mcp-servers) 章节。它们使用不同的条目格式：MCP 服务器是安装到客户端中的，而不是通过 HTTP 调用，因此 `HTTPS` 与 `CORS` 不适用于它。

当前的 MCP 条目格式：

| 名称 | 描述 | Auth | Transport | Install |
| --- | --- | --- | --- | --- |
| 服务器名称（链接到仓库或文档） | 服务器的描述 | 是否需要认证？ * | 支持哪些传输方式？ * | 在哪些市场有上架？ * |

条目示例：

````
| [Filesystem](https://github.com/modelcontextprotocol/servers/tree/main/src/filesystem) | Read/write local files | No | `stdio` | – |
````

\* `Auth` 字段接受与上文 API 表格相同的输入：`OAuth`、`apiKey`、`X-Mashape-Key`、`No`、`User-Agent`。

\* 目前，`Transport` 字段仅接受以下输入：

* `stdio` - _服务器以本地子进程方式通过标准输入/输出运行_
* `HTTP` - _服务器可通过 streamable HTTP 访问_
* `SSE` - _服务器使用旧式的 server-sent events 传输方式_

如果你的服务器支持多种传输方式，请用逗号分隔，例如 `` `stdio`, `HTTP` ``。

\* 对于 `Install` 字段，请链接到你实际发布服务器的市场页面，并以 ` · ` 分隔。我们目前跟踪
[Cursor](https://cursor.directory)、[Anthropic](https://claude.ai/directory) 与
[Glama](https://glama.ai/mcp/servers)。如果尚未在任何地方上架，请使用 `–`——这属于正常状态，也不会带来任何不利影响。

**只链接真实存在的上架页面。** 指向 404 市场页面的链接会导致 pull request 被关闭。

## Pull Request Guidelines

* 不要为已收录的 API 提交更新/新版本，旧版本 API 会随之被弃用。
* 继续遵循各章节现有的按字母顺序排列。
* 表格每列内容两侧各保留一个空格。
* 描述不应超过 100 个字符。
* 如果一个 API 似乎属于多个分类，请将其列入与该 API 提供的服务最相符的章节。例如 Instagram API 列在 `Social` 分类下，因为它主要是一个社交网络，尽管它也可以归入 `Photography`。
* 每个 Pull Request 只添加一个链接。
* 确保 PR 标题采用 `Add Api-name API` 格式，*例如*：`Add Blockchain API`
* 使用简短且具描述性的 commit 信息。*例如*：❌`Update Readme.md`  ✔ `Add Blockchain API to Cryptocurrency`
* 在新建 Pull Request 或 Issue 之前，先搜索已有的 Pull Request 或 Issue，以免重复。
* 不要在 API 名称中提及 TLD（顶级域名）。*例如*：❌Gmail.com ✔Gmail
* 请确保 API 名称不以 `API` 结尾。*例如*：❌Gmail API ✔Gmail
* 请确保该 API 具有完善的文档。
* 请确保在发起 pull request 之前将所有 commit squash 成一个。如果你的 pull request 在评审后需要修改，请务必把新增的 commit 也一并 squash。[这个 wiki 页面][squash-link]介绍了 squash 流程。
* 将你的 Pull Request 指向 `public-apis` 的 `master` 分支

提交 pull request 之后，协作者可以评审你提出的修改，并决定是否合并（拉取）你的更改。

### Pull Request 实用技巧

* [Fork][fork-link] 该仓库并[克隆][clone-link]到本地。
将你的本地仓库连接到原始的 `upstream` 仓库，方法是把它添加为 [remote][remote-link]。
经常从 `upstream` 拉取更新以保持同步，这样在提交 pull request 时发生合并冲突的可能性也会更小。更详细的说明见[这里][syncing-link]。
* 为你的修改创建一个[分支][branch-link]。
* 按照上文所述的项目风格进行贡献。这样协作者更容易合并，其他人日后也更容易理解和维护。

### 已开启的 Pull Request

一旦你开启了 pull request，围绕你所提修改的讨论就会开始。

其他贡献者和用户可以参与讨论，但最终决定权在协作者手中。

在讨论过程中，可能会有人要求你对自己的 pull request 做一些修改。

如果是这样，请向分支添加更多 commit 并推送——它们会自动进入现有的 pull request。但别忘了将它们 squash。

开启 pull request 会触发一次构建，以检查项目中所有链接的有效性。构建完成后，**请确保构建已通过**。如果构建未通过，请查看构建日志，并修正你的贡献中发现的所有错误。

*感谢参与本项目，我们期待尽快收到你的消息！*

[branch-link]: <http://guides.github.com/introduction/flow/>
[clone-link]: <https://help.github.com/articles/cloning-a-repository/>
[fork-link]: <http://guides.github.com/activities/forking/>
[oauth-link]: <https://en.wikipedia.org/wiki/OAuth>
[pr-link]: <https://help.github.com/articles/creating-a-pull-request/>
[remote-link]: <https://help.github.com/articles/configuring-a-remote-for-a-fork/>
[syncing-link]: <https://help.github.com/articles/syncing-a-fork>
[squash-link]: <https://github.com/todotxt/todo.txt-android/wiki/Squash-All-Commits-Related-to-a-Single-Issue-into-a-Single-Commit>
