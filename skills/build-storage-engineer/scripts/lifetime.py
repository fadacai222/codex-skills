"""供独立 CLI 调用一次，返回命令退出码和本次进程是否已退出。"""
import os
import signal
import subprocess


def _windows(argv, env):
    from ctypes import Structure, WinDLL, byref, c_int64, sizeof
    from ctypes.wintypes import DWORD, HANDLE

    class BasicAccounting(Structure):
        _fields_ = [("times", c_int64 * 4), ("faults", DWORD), ("total", DWORD),
                    ("active", DWORD), ("terminated", DWORD)]

    kernel = WinDLL("kernel32")
    kernel.CreateJobObjectW.restype = HANDLE
    job = HANDLE(kernel.CreateJobObjectW(None, None))
    try:
        # 当前 CLI 的伪句柄为 -1。先加入匿名作业，子孙进程从创建时就继承它。
        tracked = job and kernel.AssignProcessToJobObject(job, HANDLE(-1))
        code = subprocess.Popen(argv, env=env, shell=False).wait()
        if not tracked or code in (130, 0xC000013A):
            return code, False
        info = BasicAccounting()
        ok = kernel.QueryInformationJobObject(job, 1, byref(info), sizeof(info), None)
        return code, bool(ok and info.active == 1)  # 仅剩 CLI
    finally:
        if job:
            kernel.CloseHandle(job)


def run_command(argv, env):
    """保持当前目录和标准流。启动失败或用户中断交给调用方处理。"""
    if os.name == "nt":
        return _windows(argv, env)

    # 只跟踪本次会话的初始进程组，主动脱离该组的守护进程不可见。
    process = subprocess.Popen(argv, env=env, shell=False, start_new_session=True)
    interrupted = None

    def forward(signum, frame):
        nonlocal interrupted
        interrupted = signum
        try:
            os.killpg(process.pid, signum)
        except ProcessLookupError:
            pass

    # 子进程在独立会话中收不到终端中断。只转给本次前台命令所在组。
    previous = {sig: signal.signal(sig, forward)
                for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)}
    try:
        code = process.wait()
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)
    if interrupted:
        return 128 + interrupted, False
    if code < 0:
        return 128 - code, False
    if code in (129, 130, 143):
        return code, False
    try:
        os.killpg(process.pid, 0)
    except ProcessLookupError:
        return code, True
    except OSError:
        pass
    return code, False
