# words.txt のライセンス

`words.txt` は、JMdict（James William Breen と The Electronic Dictionary Research and Development Group による辞書）から作ったデータです。

- 元データ：JMdict（PyPI の jamdict-data 1.5 に収録された版）
- 作り方：読み（カタカナはひらがなに直す）と、品詞情報から作った活用形のうち、ひらがな4文字のものを取り出した（`tools/build_words.py`）
- ライセンス：Creative Commons Attribution-ShareAlike 3.0（CC BY-SA 3.0）
  https://creativecommons.org/licenses/by-sa/3.0/
- 辞書のライセンスについて：https://www.edrdg.org/edrdg/licence.html

`words.txt` を配ったり作り変えたりするときは、同じ CC BY-SA 3.0 で公開してください。
このライセンスは `words.txt` だけに適用されるもので、ゲームのプログラム（`index.html` など）には適用されません。

---

`words.txt` is derived from the JMdict dictionary files, which are the property of the Electronic Dictionary Research and Development Group and are used in conformance with the Group's licence (CC BY-SA 3.0).
