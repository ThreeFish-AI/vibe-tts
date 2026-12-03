"""vibe_tts.py server 子命令的 CLI 面：`--mps-mem-limit-gib` 的解析与透传（RSI-006）。

库函数 `start_server` 自带 `mps_mem_limit_gib` 形参（PR #1 起），但 CLI 从未透传——长跑防
MPS OOM 的水位线参数在 CLI 不可达。钉住两种形态：显式传值透传到位；缺省不传时收到
None（服务端按自己的缺省跑，行为与改动前一致）。
"""

from __future__ import annotations

import json

import vibe_tts
import pytest


@pytest.fixture
def start_calls(monkeypatch):
    """替换 ctl.start_server：记录调用并返回固定收据，不真的拉起服务。"""
    calls: list[dict] = []

    def fake_start_server(server, **kwargs):
        calls.append({"server": server, **kwargs})
        return {"started": True, "reused": False, "port": 8766}

    monkeypatch.setattr(vibe_tts.ctl, "start_server", fake_start_server)
    return calls


def test_start_passes_explicit_mps_mem_limit_gib(capsys, start_calls):
    rc = vibe_tts.main(["server", "start", "--mps-mem-limit-gib", "0"])
    assert rc == 0
    assert len(start_calls) == 1
    assert start_calls[0]["mps_mem_limit_gib"] == 0.0
    assert json.loads(capsys.readouterr().out.strip())["started"] is True


def test_start_without_flag_passes_none(capsys, start_calls):
    rc = vibe_tts.main(["server", "start"])
    assert rc == 0
    assert len(start_calls) == 1
    assert start_calls[0]["mps_mem_limit_gib"] is None
    assert json.loads(capsys.readouterr().out.strip())["started"] is True
