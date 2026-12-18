# Contributing to RILIUM Cast

Welcome! RILIUM Cast is an MIT-licensed, local-first fictional-casting prototype. We value small, reproducible improvements and honest limitations more than big feature claims.

## First 10 minutes

1. Open the [generated example Casting Book](https://ladyriley.github.io/riley-archive-of-becoming/experiences/rilium-cast/casting-book.html).
2. Clone or fork the repository, then run `python3 -m rilium_cast serve` from its root (Python 3.9+).
3. Open `http://127.0.0.1:8765`, load the example, edit a fictional actor's hair and compare it with the baseline.
4. If something is unclear or broken, use the [issue templates](https://github.com/Ladyriley/rilium-cast/issues/new/choose).

## Small contribution ideas

| Area | Starter task | Acceptance criteria |
| --- | --- | --- |
| Script formats | Add a test for a legitimate dialogue/scene formatting variation | Include a short original invented script, expected role and source-line results. Explain whether parsing behavior should change. |
| Accessibility | Review labels and keyboard focus in the actor editor | Reproduce the issue, improve the label/focus behavior without changing data semantics, document the tested browser. |
| Documentation | Clarify how to run from source on Windows or macOS | Give exact steps, state the OS/runtime actually tested, distinguish untested steps. |
| Validation | Add a regression test for a malformed project backup | The invalid backup fails validation; supported round-trip files still work. |

These are proposed areas to explore, not claims that a specific bug has already been confirmed.

## Checks before a pull request

From the project root:

```sh
python3 -m unittest discover -s tests -v
node tests/test_ui.cjs
python3 -m rilium_cast demo --out demo-verified
```

Review the generated four files against `demo/`. If a change intentionally alters generated output, explain the difference and update the corresponding published examples in the same pull request. Node.js is only needed for development checks. Do not commit an environment, generated credentials, model weights or private input.

The GitHub Actions workflow repeats these checks on Linux. Passing doesn't establish image quality, model behavior, real-browser visual compatibility or production security. No image backend is enabled by default.

## Scope and safety

- Use fictional adult characters and original or permitted material. Don't post private scripts, likenesses, client data, account tokens or personal information.
- Preserve loopback-only server binding and the session token requirement on write APIs. Don't introduce arbitrary local file access.
- Do not add an external AI call or new dependency without explaining its necessity, costs, network behavior and license in a proposal first.
- Keep changes focused, use clear test evidence, and follow the existing [MIT license](LICENSE).
- If you see a potential security issue, do not post secrets or a readily weaponizable exploit in a public issue. Describe the affected area and request a private reporting channel.

## 中文

欢迎提交小而具体、能够复现的改进。优先测试剧本格式、表单可访问性、运行说明和备份校验。提交前运行上述检查；公开 Issue 请使用原创虚构材料，不要上传私人剧本、真人资料或密钥。维护者不承诺响应时限。
