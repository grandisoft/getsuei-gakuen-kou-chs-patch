# -*- coding: utf-8 -*-
"""多 agent 共用的流水线互斥锁。

多个 agent 并行校润时，`ui_zh/_state.json` 与 `batches/` 是共享写入点：
若两边同时读改写，后写者会把前者的成果覆盖掉。所有会写这两处（或读它们
做构建）的脚本都必须先拿到同一把锁。

锁文件：_zh_patch_work/.pipeline.lock（存在即被占用，内容为 pid）。
超过 stale 秒未释放视为残留，自动清掉。
"""
import contextlib
import functools
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LOCK = os.path.join(HERE, '.pipeline.lock')


@contextlib.contextmanager
def pipelock(timeout=1800, stale=1800, verbose=True):
    t0 = time.time()
    waited = False
    while True:
        try:
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
            break
        except FileExistsError:
            try:
                if time.time() - os.path.getmtime(LOCK) > stale:
                    os.remove(LOCK)
                    continue
            except OSError:
                pass
            if not waited and verbose:
                print('[lock] 另一进程正在写入，等待中…', flush=True)
                waited = True
            if time.time() - t0 > timeout:
                raise SystemExit('[lock] 等待超时：%s（可手动删除该文件）' % LOCK)
            time.sleep(1)
    try:
        yield
    finally:
        try:
            os.remove(LOCK)
        except OSError:
            pass


def locked(fn):
    @functools.wraps(fn)
    def wrapper(*a, **kw):
        with pipelock():
            return fn(*a, **kw)
    return wrapper
