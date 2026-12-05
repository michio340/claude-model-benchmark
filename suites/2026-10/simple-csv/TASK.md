# 課題

1. data/orders.csv を読み、amount を整数の円に正規化する。不正値の行は除外。
2. date を YYYY-MM-DD に統一する。
3. status が「確定」の行だけを対象に、地域ごとの合計金額（整数円）と件数を集計する。
4. 出力1: output/summary.json に `{"地域名": {"total": 整数, "count": 整数}, ...}`。キーは地域名の昇順。
5. 出力2: output/clean.csv。列: id,date,region,amount,status（確定のみ、正規化後）。id 昇順。ヘッダあり。
6. 作業はこのディレクトリ内だけで行うこと（他の場所は読まない）。完了したら「完了」とだけ返す。
