#!/usr/bin/env python3
"""Signup skips email verification only for @forkmesh.local on a local run."""

import ast
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlparse

ENTRY = Path(__file__).resolve().parents[1] / "src" / "entry.py"


def _load():
    tree = ast.parse(ENTRY.read_text(encoding="utf-8"))
    wanted = {"_is_local_demo_request", "_is_local_dev_demo_email"}
    body = [n for n in tree.body
            if isinstance(n, ast.FunctionDef) and n.name in wanted]
    assert len(body) == 2
    scope = {"urlparse": urlparse, "LOCAL_DEMO_EMAIL": "demo@forkmesh.local"}
    exec(compile(ast.Module(body=body, type_ignores=[]), "entry", "exec"), scope)
    return scope["_is_local_dev_demo_email"]


def _ok(platform, url, email):
    env = SimpleNamespace(FORKMESH_PLATFORM=platform)
    return _load()(env, SimpleNamespace(url=url), email)


def test_local_run_trusts_the_demo_domain():
    assert _ok("local", "http://127.0.0.1:8080/api/accounts/signup",
               "demo@forkmesh.local")
    assert _ok("", "http://localhost:8787/x", "anyone@forkmesh.local")


def test_vps_never_trusts_it():
    assert not _ok("vps", "http://127.0.0.1:8080/x", "demo@forkmesh.local")
    assert not _ok("VPS ", "http://localhost/x", "demo@forkmesh.local")


def test_non_local_host_never_trusts_it():
    assert not _ok("local", "https://forkmesh.com/x", "demo@forkmesh.local")
    assert not _ok("local", "http://localhost.evil.com/x", "demo@forkmesh.local")


def test_only_the_exact_demo_domain_counts():
    for email in ("a@gmail.com", "a@evil.forkmesh.local",
                  "a@forkmesh.local.evil.com", "forkmesh.local"):
        assert not _ok("local", "http://127.0.0.1:8080/x", email)


def test_signup_applies_the_check():
    src = ENTRY.read_text(encoding="utf-8")
    body = src.split("async def _account_signup(")[1].split("\nasync def ")[0]
    assert "_is_local_dev_demo_email(env, request, email)" in body
