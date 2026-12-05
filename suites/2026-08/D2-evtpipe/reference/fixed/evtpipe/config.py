from dataclasses import dataclass

DEFAULT_BATCH = 500


@dataclass
class Config:
    """パイプライン設定。

    max_batch: 1回の dedupe で処理する最大イベント数。
               **0 は「無制限」を意味する。**
    strict:    True のとき、未知のイベント種別で例外を送出する。
    """

    max_batch: int = DEFAULT_BATCH
    strict: bool = False
