<!-- anabranch-core · 请保留适用项并填写真实证据；不适用标记 N/A 并说明理由。 / Keep applicable items; explain N/A and unrun checks. -->

## 变更说明 / Summary

<!-- 为什么改、改了什么、关联 Issue；不要在公开 PR 中披露敏感漏洞或凭据。 -->

## 影响范围 / Impact

<!-- 受影响模块、兼容性、配置/数据/接口迁移、回滚方式；无影响请说明。 -->

## 验证 / Verification

| 检查或命令 / Check or command | 结果 / Result | 证据、环境或未运行原因 / Evidence or limitation |
| --- | --- | --- |
| | | |

## 项目专项检查 / Project-specific checks

- [ ] Java 8 字节码与 Android minSdk 21 兼容，不引入目标平台缺失 API；aria2 独立 artifact 并保留上游许可。
- [ ] 多源分块、重试、限速、调度及恢复：覆盖真实本机 HTTP、失败/并发路径、同源 ETag 与跨源内容摘要边界。
- [ ] 记录 `sh tools/run-checks.sh`；选路、并发、重试或限速变更完整检查连续四轮，逐轮报告退出状态。
- [ ] 性能/兼容性声明提供可复现环境和测量数据；禁止将未验证传输标记为已校验。

## 通用检查 / Common checklist

- [ ] 变更与文档、配置、测试及实际行为一致；已列明兼容性、风险和未验证项。
- [ ] 遵循本仓库现行提交、署名、签名与分支要求；未绕过测试或安全门禁。
- [ ] 未引入凭据、个人敏感数据、未经授权的第三方素材；新增第三方内容已记录来源及有效许可。

<!-- 提交贡献即适用仓库标准许可：核心与 aria2/ 胶水为 Apache-2.0；可选 anabranch-aria2 组合二进制整体为 GPL-3.0-or-later；由 CyberNova 原创并纳入官方文档站的文档内容另行适用 CC BY-SA 4.0。第三方材料按 CONTRIBUTING.md 与 ASSETS_LICENSES.md 记录来源及有效许可。 / Submitting a contribution applies the repository's standard licenses: Apache-2.0 for the core and aria2 glue; the optional anabranch-aria2 combined binary as a whole under GPL-3.0-or-later; original documentation included in the official documentation site is additionally licensed under CC BY-SA 4.0. Third-party materials are documented per CONTRIBUTING.md and ASSETS_LICENSES.md. -->
