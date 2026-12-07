#!/usr/bin/env python3
"""禅道任务"结果反推"补录（TC 禅道插件包内置，个人使用）。

一次完成两件事：
1) 直调禅道 v1 接口，把已建任务补上真实开始/完成时间、工时与 AI 字段（start -> finish）。
2) 生成插件执行记录（executions-*.json + 工作区 .qoder/zentao-dispatch/<id>/），让 TC 面板的
   "执行历史"里出现一条"已完成"记录，与正规下发路径外观一致。

只写真实时间/工时/总结；不伪造测试证据、人工验收和会话 JSON。

用法示例：
  python3 zentao_backfill.py --workspace "D:/idea/project/brain-core-service" \
      --task-id 21061 --start "2026-11-16 07:02:00" --finish "2026-11-19 17:30:00" \
      --hours 21 --summary "完成中心馆+办公室驾驶舱前台数据对接与开发…"

配置来源（按顺序）：
  --config <path>（含 url/account/password 或 url/account + --password）
  ~/.qoder/tc-zentao-desktop/config.json（url/account）+ secrets/password
  环境变量 TC_ZENTAO_PASSWORD
"""
import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

STORAGE_DIR_ENV = "TC_ZENTAO_DESKTOP_HOME"
HOME = os.path.expanduser("~")
DEFAULT_STORAGE_DIR = os.path.join(HOME, ".qoder", "tc-zentao-desktop")
DEFAULT_DISPATCH_PLUGIN_CONFIG = (
    r"D:\idea\project\brain-core-service\.qoder\zentao-dispatch"
    r"\zentao-local-1794984647141-8dhu1gj4\plugin-config.json"
)


def storage_dir():
    return os.environ.get(STORAGE_DIR_ENV) or DEFAULT_STORAGE_DIR


def read_json(path):
    with open(path, encoding="utf-8-sig") as fh:
        return json.load(fh)


def resolve_credentials(args):
    if args.config:
        cfg = read_json(args.config)
    else:
        standalone = os.path.join(storage_dir(), "config.json")
        cfg = read_json(standalone) if os.path.exists(standalone) else {}
    url = str(cfg.get("url") or "").strip().rstrip("/")
    account = str(cfg.get("account") or "").strip()
    password = str(cfg.get("password") or "").strip()
    if not password:
        secret_file = os.path.join(storage_dir(), "secrets", "password")
        if os.path.exists(secret_file):
            try:
                password = open(secret_file, encoding="utf-8").read().strip()
            except OSError:
                password = ""
    if not password:
        password = str(args.password or os.environ.get("TC_ZENTAO_PASSWORD") or "").strip()
    if not password and not args.config and os.path.exists(DEFAULT_DISPATCH_PLUGIN_CONFIG):
        try:
            pc = read_json(DEFAULT_DISPATCH_PLUGIN_CONFIG)
            url = url or str(pc.get("url") or "").rstrip("/")
            account = account or str(pc.get("account") or "")
            password = password or str(pc.get("password") or "")
        except (OSError, ValueError):
            pass
    if not (url and account and password):
        raise SystemExit("未找到禅道配置/密码，请用 --config 或设置 TC_ZENTAO_PASSWORD")
    return url, account, password


def api_base(url):
    return url + "/api.php/v1"


def http(method, url, body=None, token=None, form=False):
    headers = {"Accept": "application/json"}
    data = None
    if token:
        headers["Token"] = token
    if body is not None:
        if form:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
            data = urllib.parse.urlencode({k: str(v) for k, v in body.items()}).encode("utf-8")
        else:
            headers["Content-Type"] = "application/json"
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        return err.code, err.read().decode("utf-8", "replace")


def login(base, account, password):
    status, raw = http("POST", base + "/tokens", body={"account": account, "password": password})
    if status not in (200, 201):
        raise SystemExit(f"禅道登录失败 HTTP {status}")
    token = json.loads(raw).get("token")
    if not token:
        raise SystemExit("禅道登录未返回 token")
    return token


def get_task(base, token, task_id):
    status, raw = http("GET", base + f"/tasks/{task_id}", token=token)
    if status != 200:
        raise SystemExit(f"读取任务 #{task_id} 失败 HTTP {status}: {raw[:300]}")
    data = json.loads(raw)
    return data.get("task") or data


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def num(value):
    try:
        f = float(value)
    except (TypeError, ValueError):
        return 0
    return int(f) if f == int(f) else f


def post_native(deploy_root, token, task_id, action, body):
    target = deploy_root.rstrip("/") + f"/task-{action}-{task_id}.json"
    headers = {
        "Accept": "application/json",
        "Token": token,
        "Referer": target,
        "Content-Type": "application/x-www-form-urlencoded",
    }
    data = urllib.parse.urlencode({k: str(v) for k, v in body.items()}).encode("utf-8")
    req = urllib.request.Request(target, data=data, method="POST", headers=headers)
    opener = urllib.request.build_opener(NoRedirect())
    try:
        with opener.open(req, timeout=45) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        return err.code, err.read().decode("utf-8", "replace")


def write_execution_record(args, title, execution_id):
    workspace = os.path.realpath(args.workspace)
    key = hashlib.sha256(workspace.encode("utf-8")).hexdigest()
    file = os.path.join(storage_dir(), "executions-" + key + ".json")
    dispatch_dir = os.path.join(workspace, ".qoder", "zentao-dispatch", execution_id)
    os.makedirs(dispatch_dir, mode=0o700, exist_ok=True)
    dispatch_path = os.path.join(dispatch_dir, "dispatch.json")
    result_path = os.path.join(dispatch_dir, "result.json")
    state_path = os.path.join(dispatch_dir, "state.json")
    review_path = os.path.join(dispatch_dir, "review.json")

    start_iso = args.start
    finish_iso = args.finish
    task_id = str(args.task_id)

    dispatch = {
        "protocolVersion": "1",
        "executionId": execution_id,
        "mode": "EXECUTE",
        "executionScope": "TASKS",
        "requireHumanReview": False,
        "specificationDirectories": [],
        "reviewPath": review_path,
        "workspaceRoot": workspace,
        "items": [{"itemType": "TASK", "itemId": task_id, "title": title}],
        "tasks": [{"taskId": task_id, "itemType": "TASK", "itemId": task_id,
                   "status": "done", "aiUsed": "yes", "aiScene": args.scene,
                   "consumed": args.hours, "left": 0}],
        "startedAt": start_iso,
        "statusPath": os.path.join(dispatch_dir, "status.jsonl"),
        "statePath": state_path,
        "resultPath": result_path,
        "transport": "direct",
    }
    state = {"startedAt": start_iso, "finishedAt": finish_iso, "summary": args.summary,
             "startedTasks": [task_id],
             "efforts": {task_id: {"consumed": args.hours, "work": args.summary}}}
    result = {"protocolVersion": "1", "executionId": execution_id, "status": "SUCCEEDED",
              "aiUsed": "yes", "startedAt": start_iso, "finishedAt": finish_iso,
              "summary": args.summary}

    record = {
        "executionId": execution_id,
        "workspaceRoot": workspace,
        "zentaoItems": [{"itemType": "TASK", "itemId": task_id, "title": title}],
        "mode": "EXECUTE",
        "dispatchedAt": start_iso,
        "title": title,
        "completed": True,
        "lastEvent": {"status": "SUCCEEDED", "message": "结果反推补录完成",
                      "summary": args.summary, "startedAt": start_iso,
                      "finishedAt": finish_iso, "timestamp": finish_iso},
        "feedback": [],
        "dispatchPath": dispatch_path,
        "resultPath": result_path,
        "skillPath": os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    }

    for p, data in ((dispatch_path, dispatch), (state_path, state), (result_path, result)):
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        os.replace(tmp, p)

    records = []
    if os.path.exists(file):
        try:
            records = json.load(open(file, encoding="utf-8"))
            if not isinstance(records, list):
                records = []
        except (OSError, ValueError):
            records = []
    records = [r for r in records if r.get("executionId") != execution_id]
    records.append(record)
    tmp = file + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(records, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, file)
    return file


def main():
    ap = argparse.ArgumentParser(description="禅道任务结果反推补录（含执行记录）")
    ap.add_argument("--workspace", required=True, help="工作区目录（执行记录归属）")
    ap.add_argument("--task-id", required=True, help="禅道任务 ID")
    ap.add_argument("--start", required=True, help="实际开始时间 YYYY-MM-DD HH:MM:SS")
    ap.add_argument("--finish", required=True, help="实际完成时间 YYYY-MM-DD HH:MM:SS")
    ap.add_argument("--hours", required=True, type=float, help="消耗工时（小时，>0）")
    ap.add_argument("--scene", default="代码片段生成、脚本、SQL 编写", help="AI 使用场景")
    ap.add_argument("--summary", required=True, help="完成总结（写入完成备注）")
    ap.add_argument("--title", default=None, help="任务标题（默认取禅道任务名）")
    ap.add_argument("--start-comment", default="Qoder AI 开始执行", help="开始备注")
    ap.add_argument("--config", default=None, help="配置文件（含 url/account/password）")
    ap.add_argument("--password", default=None, help="密码（不落盘，仅本次）")
    ap.add_argument("--dry-run", action="store_true", help="只读核对，不写禅道不写记录")
    args = ap.parse_args()

    if args.hours <= 0:
        raise SystemExit("工时必须大于 0")
    if not os.path.isdir(args.workspace):
        raise SystemExit("工作区目录不存在: " + args.workspace)

    url, account, password = resolve_credentials(args)
    base = api_base(url)
    token = login(base, account, password)
    task = get_task(base, token, args.task_id)
    status = task.get("status")
    name = args.title or task.get("name") or ("任务 #" + str(args.task_id))
    consumed = float(task.get("consumed") or 0)
    print(f"任务 #{args.task_id} [{name}] status={status} consumed={consumed}")
    print(f"补录：{args.start} -> {args.finish}，工时 {args.hours}h，场景 {args.scene}")

    if args.dry_run:
        print("DRY-RUN：不写禅道、不写执行记录")
        return

    if status == "wait":
        left = task.get("left")
        if left is None or float(left) <= 0:
            left = args.hours
        start_body = {
            "realStarted": args.start, "aiStartTime": args.start,
            "consumed": consumed, "left": left, "aiUsed": "yes",
            "aiScene": args.scene, "comment": args.start_comment,
        }
        code, raw = post_native(url, token, args.task_id, "start", start_body)
        print(f"start -> HTTP {code}")
        if code not in (200, 201):
            raise SystemExit(f"start 失败：{raw[:300]}")
        task = get_task(base, token, args.task_id)
        status = task.get("status")
        consumed = float(task.get("consumed") or 0)

    if status == "doing":
        finish_body = {
            "realStarted": args.start, "aiStartTime": args.start,
            "finishedDate": args.finish, "aiFinishTime": args.finish,
            "currentConsumed": args.hours,
            "consumed": num(consumed + args.hours), "left": 0, "aiUsed": "yes",
            "aiScene": args.scene, "comment": "Qoder AI 完成：" + args.summary,
        }
        code, raw = post_native(url, token, args.task_id, "finish", finish_body)
        print(f"finish -> HTTP {code}")
        if code not in (200, 201):
            raise SystemExit(f"finish 失败：{raw[:300]}")
        task = get_task(base, token, args.task_id)
        print("回读：status=", task.get("status"), "consumed=", task.get("consumed"),
              "finishedDate=", task.get("finishedDate"), "aiUsed=", task.get("aiUsed"))
    elif status in ("done", "closed", "cancel"):
        print(f"任务已处于终态 {status}，跳过禅道写入（仍会生成执行记录）")
    else:
        raise SystemExit(f"未知状态 {status}，中止")

    execution_id = "zentao-backfill-%s-%d" % (args.task_id, int(time.time() * 1000))
    file = write_execution_record(args, name, execution_id)
    print(f"执行记录已写入：{file}")
    print("提示：重启 Qoder（或重新打开该工作区 TC 面板）后，执行历史里可见该记录。")


if __name__ == "__main__":
    main()
