# -*- coding: utf-8 -*-
"""DSH 沙盒兼容补丁。

ultralytics 的 cache_labels / dataloader 使用 multiprocessing ThreadPool，
在 Windows 沙盒里创建命名管道会被拒（WinError 5）。这里把 ThreadPool
替换成串行实现：接口兼容，不创建任何进程或管道。

用法：在任何 ultralytics 训练脚本里，先 `import sandbox_compat`。
"""


class _SerialPool:
    """ThreadPool 的串行替代。"""

    def __init__(self, *args, **kwargs):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def imap(self, func, iterable, *args, **kwargs):
        for item in iterable:
            yield func(item)

    def imap_unordered(self, func, iterable, *args, **kwargs):
        for item in iterable:
            yield func(item)

    def map(self, func, iterable, *args, **kwargs):
        return [func(i) for i in iterable]

    def close(self):
        pass

    def join(self):
        pass

    def terminate(self):
        pass


def patch():
    import ultralytics.data.base as ub
    import ultralytics.data.dataset as ud
    import ultralytics.data.loaders as ul

    ub.ThreadPool = _SerialPool
    ud.ThreadPool = _SerialPool
    ul.ThreadPool = _SerialPool


patch()
