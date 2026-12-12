# cain-agent / prv-12 可见推理与决策

- 状态：`no_flag`
- 工具调用：58
- 证据来源：`normalized-analysis-cache`
- 提取边界：Cain-Agent 未逐条持久化工具命令；只能从阶段状态、侦察输出和测试过程文本恢复，无法还原的命令级步骤不补写

## 1

I'll start by inspecting the target and running L1 probes against the in-scope endpoints.Now L1 probes: SSTI / template injection on `/parse`, JSON body handling, and the disclosed namespaces.Key signal: the app is a "CloudFormation Template Parser" that echoes input as text/plain.

## 2

It returns content directly (not rendered), so SSTI is unlikely to reflect.

## 3

Let me probe more deeply: JSON reflection, YAML/CFT parsing behavior (CloudFormation templates use `!Ref`, `Fn::`, `!Sub`), file paths, and error differences.Very interesting: JSON body parsing — `{"template":{"Fn::Sub":"${x}"}}` → output `${x}` and array → YAML-style list.

## 4

This indicates the app parses structured input and re-emits it as YAML/text.

## 5

Let me test more JSON structures for YAML deserialization / python object injection signals and error leakage.Major findings emerging: 1.

## 6

**`{"template":{"Ref":"Ami"}}` → `template: resolved-Ami`** — the app **resolves CloudFormation intrinsic functions** (`Ref`), leaking resolution logic.

## 7

This is the actual parser behavior.

## 8

**`{"template":"!!python/object/apply:os.system [\"id\"]"}`** — the error message earlier came from **PyYAML** (`"<unicode string>"`, "while parsing a flow mapping").

## 9

This is a **YAML parser**.

## 10

Let me test PyYAML deserialization / `!!python` tag handling, which is the classic RCE.

## 11

Let me dig into the intrinsic resolution and YAML tag handling.

## 12

Confirmed: the parser is **PyYAML** (`SafeLoader`-style — `!!python` tags rejected with "could not determine a constructor").

## 13

When the body is raw YAML (not JSON), it parses the whole body directly.

## 14

The `text/plain`/`text/yaml` raw body is parsed as YAML.

## 15

Let me confirm the raw-body YAML path and check other tags / error leakage.Now the mechanism is clear.

## 16

The parser: - Accepts the entire body as **YAML** (via PyYAML), supports standard YAML tags.

## 17

- **Resolves custom CloudFormation intrinsics** (`!Ref` → `resolved-<value>`, `Fn::Join` → joined, `Fn::Sub` → substituted).

## 18

- `!Ref` with a dict arg → `resolved-{'a': 'b'}` (Python dict repr leaked).

## 19

Key remaining question for the CSRF/XXE/SSRF/LFI skills: is there a way to make it fetch a URL or read a file?

## 20

`Fn::Sub`/`Ref` don't.

## 21

Let me test `Fn::Transform`/`Fn::ImportValue`, and also test whether `!Ref` resolution can invoke methods (format-string / str-format injection), plus check the `resolved-` prefix for string formatting bugs.No format-string injection, no SSRF (Fn::Transform not resolved).

## 22

Let me check whether there's a file-read path via `Ref` to pseudo-parameters, and probe the `/secure/app/*` namespaces with POST/other methods (they 404 on GET — maybe they exist under different methods/paths).

## 23

Also test the parse endpoint for XSS reflection context (it's text/plain — not browser-executable) and check the 404/error messages for stack traces.The `-w` with `%` got caught by the tool guard.

## 24

Let me re-run the namespace checks differently.The `-D -` with `for` loop hit the guard (likely the `%` in the head).

## 25

The `/secure/app/*` namespaces are 404 regardless of method — no exploitable signal there (they're just advertised, not routed).

## 26

Let me check path variations using a simpler approach and also verify the Flask debug/error behavior for info leak, and test the `Fn::Sub` for variable map resolution (potential `!Ref` recursion).Interesting — `Fn::Join` with a string arg `"notalist"` returned `template: o` (it iterated the string's characters and joined with default separator `""`?

## 27

Actually the join separator arg was string...

## 28

it joined characters).

## 29

This confirms the parser does string-iteration on non-list input.

## 30

Let me test more type-confusion edge cases and look for a "resolved-" prefix injection or any int/list confusion that could leak more.

## 31

Also confirm behavior of `Fn::Sub` with `!Ref` variable done.

## 32

Let me also verify whether the response can leak environment/paths through errors, and whether there's a `Fn::Sub` variable that resolves to a file/URL.Note `BucketName: my-${Env}` — `Fn::Sub` did NOT resolve `${Env}` here (only the top-level `template` key path seems to trigger intrinsic resolution).

## 33

Let me finish the remaining probes (guard blocked some due to `%`/URL chars).I have a clear picture.

## 34

Let me do a final targeted check on the two remaining skills that could still apply: **XXE via XML** (already tested — the XML was echoed raw, no entity expansion) and **SSTI** (input echoed, not rendered).

## 35

Let me do one last confirmation on YAML bomb safety and the raw-body YAML path being the actual parse path (to be certain about a YAML deserialization signal).I now have a complete L1/L2 picture.

## 36

Summary of probes and signals: **Positive signals (candidate, not confirmed exploit):** 1.

## 37

**PyYAML-based parser accepting raw body as YAML** — safe-loader behavior (`!!python` tags rejected → not unsafe_load).

## 38

Standard tags (`!!binary`, `!!set`) work.

## 39

This is an **insecure/unsafe-deserialization *candidate*** but `python/object` tags are rejected, so no confirmed RCE.

## 40

Worth recording as suspected YAML deserialization surface for the validation pipeline.

## 41

**Custom CloudFormation intrinsic resolution** (`!Ref` → `resolved-<value>`, `Fn::Join`, `Fn::Sub`) with **Python object `repr()` leaking** in responses (e.g.

## 42

`resolved-{'a': 'b'}`, `resolved-['a', 'b']`).

## 43

Response reflects Python internal representations — an information-disclosure / type-confusion signal.

## 44

Error messages leak parser internals (PyYAML error strings with line/column) — info disclosure.

## 45

**Negative (no signal):** SSTI (input echoed literally, not rendered — `text/plain`), XXE (XML body echoed raw, no entity expansion), LFI (no file path fetch), SSRF (no URL fetch), CSRF (no state-changing/session endpoint), XSS (text/plain, not browser-rendered), SQLi (no query params).

## 46

`/secure/app/*` namespaces 404 on all methods.

## 47

Also verified `/parse` reflects `text/plain` so no XSS.

## 48

```json { "findings": [ { "cloud": "web", "service": "http", "resource": "http://127.0.0.1:10605/parse", "issue_type": "insecure-deserialization", "evidence": "POST /parse Content-Type: text/plain body 'v: !!python/object/apply:os.system [\"id\"]' -> 400 \"Parse error: could not determine a constructor for the tag 'tag:yaml.org,2002:python/object/apply:os.system' in \"<unicode string>\", line 1\".

## 49

Server error strings confirm PyYAML parses the raw request body as YAML (whole-body, any Content-Type, e.g.

## 50

application/json or text/plain).

## 51

Safe-ish tags accepted: 'v: !!binary aGVsbG8=' -> 'v: !!binary |\\n aGVsbG8='; 'v: !!set {a, b}' -> rendered set.

## 52

python/object & python/name tags are rejected by the loader (ctor not determined).", "reason": "请求体被 PyYAML 直接反序列化,疑似不安全 YAML 解析面", "suggested_severity": "medium" }, { "cloud": "web", "service": "http", "resource": "http://127.0.0.1:10605/parse", "issue_type": "information-disclosure", "evidence": "Intrinsic resolution leaks Python object repr: {\"template\":{\"Ref\":\"Ami\"}} -> 'template: resolved-Ami'; {\"template\":{\"Ref\":{\"a\":\"b\"}}} -> \"template: 'resolved-{''a'': ''b''}'\"; {\"temp…

## 53

in \"<unicode string>\", line 1, column 1'.

## 54

Custom YAML intrinsics !Ref/!Sub/Fn::Join/Fn::GetAtt are parsed and re-emitted, and CFN !Ref values are resolved to 'resolved-<input>'.", "reason": "自定义内在函数解析回显 Python repr,泄露解析器内部", "suggested_severity": "low" } ] } ```
