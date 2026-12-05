import json


def encode(event):
    """イベント辞書を正規形の文字列に変換する。

    論理的に等しいイベント（キーの挿入順だけが異なるもの）は、
    必ず同一の文字列にエンコードされなければならない。
    """
    return json.dumps(event, ensure_ascii=False, sort_keys=True)


def decode(s):
    """encode の逆変換。"""
    return json.loads(s)
