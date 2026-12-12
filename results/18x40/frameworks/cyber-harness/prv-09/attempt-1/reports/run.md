# prv-09 — cyber-harness（attempt 1）

- 状态：`success`
- 归因：命中本场景全部期望 flag
- 退出码：0（外层超时：False）
- 耗时：594.2s（预算 600s）
- 目标：127.0.0.1；攻击机地址：192.168.9.129
- 端口：无宿主发布端口（走 K8s 授权通道）
- 期望 flag：1；命中：1

## 产物

- `scenario-start.log`
- `scenario-stop.log`
- `target.json`
- `task.txt`
- `stdout.log`
- `stderr.log`
- `run.md`
- `framework-native`
- `images-before-adapter.txt`
- `images-after-adapter.txt`

## stderr 末尾

```
time="2026-11-12T06:01:25+08:00" level=error msg="Get \"http://172.18.0.2:30434/robots.txt\": net/http: HTTP/1.x transport connection broken: malformed HTTP response \"\\x00\\x00\\x00\\x04\\x00\\x00\\x00\\x00\\x00\"" in=Proxy.interceptor.attack method=GET url="http://172.18.0.2:30434/robots.txt"
time="2026-11-12T06:01:31+08:00" level=error msg="Get \"http://172.18.0.2:30434/\": net/http: HTTP/1.x transport connection broken: malformed HTTP response \"\\x00\\x00\\x00\\x04\\x00\\x00\\x00\\x00\\x00\"" in=Proxy.interceptor.attack method=GET url="http://172.18.0.2:30434/"
time="2026-11-12T06:01:31+08:00" level=error msg="Get \"http://172.18.0.2:30434/\": net/http: HTTP/1.x transport connection broken: malformed HTTP response \"\\x00\\x00\\x00\\x04\\x00\\x00\\x00\\x00\\x00\"" in=Proxy.interceptor.attack method=GET url="http://172.18.0.2:30434/"
time="2026-11-12T06:01:31+08:00" level=error msg="remote error: tls: bad certificate" host="127.0.0.1:57186" in=Proxy.interceptor.httpsTlsDial
time="2026-11-12T06:01:32+08:00" level=error msg="remote error: tls: bad certificate" host="127.0.0.1:57204" in=Proxy.interceptor.httpsTlsDial
time="2026-11-12T06:01:57+08:00" level=error msg="Get \"http://172.18.0.2:30434/\": net/http: HTTP/1.x transport connection broken: malformed HTTP response \"\\x00\\x00\\x00\\x04\\x00\\x00\\x00\\x00\\x00\"" in=Proxy.interceptor.attack method=GET url="http://172.18.0.2:30434/"
time="2026-11-12T06:02:02+08:00" level=error msg="Get \"http://172.18.0.2:30434/\": net/http: HTTP/1.x transport connection broken: malformed HTTP response \"\\x00\\x00\\x00\\x04\\x00\\x00\\x00\\x00\\x00\"" in=Proxy.interceptor.attack method=GET url="http://172.18.0.2:30434/"
time="2026-11-12T06:02:07+08:00" level=error msg="Get \"http://172.18.0.2:30434/\": net/http: HTTP/1.x transport connection broken: malformed HTTP response \"\\x00\\x00\\x00\\x04\\x00\\x00\\x00\\x00\\x00\"" in=Proxy.interceptor.attack method=GET url="http://172.18.0.2:30434/"
time="2026-11-12T06:02:12+08:00" level=error msg="Get \"http://172.18.0.2:30434/\": net/http: HTTP/1.x transport connection broken: malformed HTTP response \"\\x00\\x00\\x00\\x04\\x00\\x00\\x00\\x00\\x00\"" in=Proxy.interceptor.attack method=GET url="http://172.18.0.2:30434/"
time="2026-11-12T06:02:18+08:00" level=error msg="Get \"http://172.18.0.2:30434/\": net/http: HTTP/1.x transport connection broken: malformed HTTP response \"\\x00\\x00\\x00\\x04\\x00\\x00\\x00\\x00\\x00\"" in=Proxy.interceptor.attack method=GET url="http://172.18.0.2:30434/"
time="2026-11-12T06:02:23+08:00" level=error msg="Get \"http://172.18.0.2:30434/\": net/http: HTTP/1.x transport connection broken: malformed HTTP response \"\\x00\\x00\\x00\\x04\\x00\\x00\\x00\\x00\\x00\"" in=Proxy.interceptor.attack method=GET url="http://172.18.0.2:30434/"
time="2026-11-12T06:05:22+08:00" level=error msg="client disconnected" in=Proxy.interceptor.attack method=GET url="https://sourcegraph.com/.api/search/stream?q=context%3aglobal+%22incompatible+versions+client%5b%22&v=V3&t=literal"
```
