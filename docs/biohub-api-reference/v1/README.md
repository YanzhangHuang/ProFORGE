# Biohub 官方接口快照

- 请求字段、类型、默认值及约束：[api-reference.json](api-reference.json)。
- 来源链接、抓取时间、页面发布标识：[manifest.json](manifest.json)。
- 各端点说明：`endpoints/`。

## 共用约定

- 鉴权：`Authorization: Bearer <API_KEY>`。
- 请求媒体类型：`application/json`。
- 模型访问权限按账户授权配置。
- 来源未公开响应状态码、响应媒体类型、响应 body schema 和服务 base URL。
- `response.schema: null` 表示来源未公开响应 schema。
- `fold_all_atom.md` 的 `all_atom_input.sequences[]` 仅列出实际请求字段路径（以 `type` 区分单体类型，不含文档渲染器使用的变体展示标签）。
