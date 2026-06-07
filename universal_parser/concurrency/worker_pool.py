from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from typing import Any, Callable, Iterable, Iterator, Tuple

from .reorder_buffer import ReorderBuffer


def process_in_order(
    items: Iterable[Tuple[int, Any]],
    worker: Callable[[int, Any], object],
    max_workers: int | None = None,
) -> Iterator[Tuple[int, object]]:
    executor_class = ThreadPoolExecutor if sys.platform == "win32" else ProcessPoolExecutor
    with executor_class(max_workers=max_workers) as executor:
        futures = {executor.submit(worker, index, data): index for index, data in items}
        buffer = ReorderBuffer[object]()
        for future in as_completed(futures):
            index = futures[future]
            try:
                result = future.result()
            except Exception as exc:
                result = exc
            buffer.add(index, result)
            while buffer._next_index in buffer._buffer:
                yield buffer._next_index, buffer._buffer.pop(buffer._next_index)
                buffer._next_index += 1
