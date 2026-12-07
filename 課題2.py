"""課題2: 各参加者のスコアの平均・最高点・最低点を算出して表示する

使い方:
    python 課題2.py              # 同じフォルダの 課題2.csv を読み込む
    python 課題2.py 別のファイル.csv
"""

import csv
import sys
import unicodedata
from pathlib import Path


def read_scores(path):
    """CSVを読み込み、参加者ごとの記録リストを返す
    戻り値: {名前: [{"日付":..., "科目":..., "スコア": int}, ...]}
    """
    for encoding in ("utf-8-sig", "cp932"):  # UTF-8 と Shift_JIS(Excel保存) に対応
        try:
            with open(path, newline="", encoding=encoding) as f:
                reader = csv.DictReader(f)
                data = {}
                for line_no, row in enumerate(reader, start=2):
                    try:
                        score = int(row["スコア"])
                    except (ValueError, TypeError):
                        print(f"警告: {line_no}行目のスコアが不正なためスキップします: {row}")
                        continue
                    data.setdefault(row["名前"], []).append({
                        "日付": row["日付"],
                        "科目": row["科目"],
                        "スコア": score,
                    })
                return data
        except UnicodeDecodeError:
            continue
    sys.exit(f"エラー: {path} の文字コードを判別できませんでした")


def summarize(records):
    """1人分の記録から 件数・平均・最高・最低 を算出する"""
    scores = [r["スコア"] for r in records]
    best = max(records, key=lambda r: r["スコア"])
    worst = min(records, key=lambda r: r["スコア"])
    return {
        "件数": len(scores),
        "平均": sum(scores) / len(scores),
        "最高": best,
        "最低": worst,
    }


def width(text):
    """全角文字を幅2として表示幅を数える"""
    return sum(2 if unicodedata.east_asian_width(c) in "FWA" else 1 for c in text)


def pad(text, w, align="left"):
    """表示幅 w になるように空白で埋める"""
    space = " " * (w - width(text))
    return text + space if align == "left" else space + text


def print_table(header, rows, aligns):
    widths = [max(width(r[i]) for r in [header] + rows) for i in range(len(header))]
    line = "+" + "+".join("-" * (w + 2) for w in widths) + "+"

    def fmt(row):
        return "| " + " | ".join(pad(c, w, a) for c, w, a in zip(row, widths, aligns)) + " |"

    print(line)
    print(fmt(header))
    print(line.replace("-", "="))
    for r in rows:
        print(fmt(r))
    print(line)


def main():
    default_csv = Path(__file__).with_name("課題2.csv")
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else default_csv
    if not path.exists():
        sys.exit(f"エラー: ファイルが見つかりません: {path}")

    data = read_scores(path)
    if not data:
        sys.exit("エラー: 有効なデータがありません")

    results = {name: summarize(recs) for name, recs in data.items()}
    # 平均点の高い順に並べる
    ranking = sorted(results.items(), key=lambda kv: kv[1]["平均"], reverse=True)

    print(f"\n■ 参加者別スコア集計（{path.name} / 参加者 {len(results)}名）\n")

    header = ["順位", "名前", "回数", "平均点", "最高点（科目・日付）", "最低点（科目・日付）"]
    aligns = ["right", "left", "right", "right", "left", "left"]
    rows = []
    for rank, (name, s) in enumerate(ranking, start=1):
        b, w = s["最高"], s["最低"]
        rows.append([
            f"{rank}位",
            name,
            f"{s['件数']}回",
            f"{s['平均']:.1f}",
            f"{b['スコア']:>3}点（{b['科目']} {b['日付']}）",
            f"{w['スコア']:>3}点（{w['科目']} {w['日付']}）",
        ])
    print_table(header, rows, aligns)

    # 全体のまとめ
    all_scores = [r["スコア"] for recs in data.values() for r in recs]
    top_name, top = ranking[0]
    low_name, low = ranking[-1]
    print("\n■ 全体のまとめ")
    print(f"  全体の平均点   : {sum(all_scores) / len(all_scores):.1f}点（{len(all_scores)}件）")
    print(f"  全体の最高点   : {max(all_scores)}点")
    print(f"  全体の最低点   : {min(all_scores)}点")
    print(f"  平均点トップ   : {top_name}（{top['平均']:.1f}点）")
    print(f"  平均点が最も低い: {low_name}（{low['平均']:.1f}点）")
    print()


if __name__ == "__main__":
    main()
