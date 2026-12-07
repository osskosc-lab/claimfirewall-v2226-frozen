# 補遺（ADDENDUM）— v2.2.26-FINAL-FROZEN 凍結検収と LOW 持ち越し

本ファイルは凍結パッケージの**外側**にある配布・監査メモである。`frozen/FROZEN_LEDGER_v2.2.26.md` および `frozen/claim_firewall_v2226_FINAL_FROZEN.zip` は 1 バイトも改変していない。凍結を破って台帳や成果物を再生成する必要はない、という監査側の判断に従う。

- 作成日：2026-12-07（JST）
- 対象：`v2.2.26-FINAL-FROZEN`
- 関連監査（Gemini 共有）：
  - 凍結検収：https://share.gemini.google/LMZ11K3sD0Wn
  - 先行の差分・実装監査：https://share.gemini.google/MUQ2KrbYuIKr

## 1. 検収判定

**Decision: `PASS_WITH_LIMITATIONS`（凍結パッケージ・アンカー台帳の検収完了 — `v2.2.26-FINAL-FROZEN` 正式確定）**

CRITICAL / HIGH / MEDIUM の指摘は 0 件。コード・成果物・台帳に、凍結を破って再生成すべき欠陥は認められなかった。2 件の残余制約（第三者再現がまだないこと、および Windows では置換成立後の検証経路に到達していないこと）は、台帳 §3 において主張範囲の境界として既に開示されている。

以下の項目はすべて LOW である。台帳本文は改めず、本補遺と（次の改訂がある場合の）v2.2.27 事前登録に記録する。

## 2. 既存の持ち越し（台帳 §4 に既載）

### L-1 — `verify_hashes.py --outputs` を `--log` なしで実行したときのエッジケース

`normalize_manifest()` が T104 と `suite_*_count` を除外するため、T104 や fail 件数を改ざんしたマニフェストでも、`--log` を省略すると一致と判定され得る。コードを読んで確認済み。実運用では成功時に `--log` を付ける手順が VERIFY.md に書かれており、失敗時は Hard Stop でマニフェスト自体が出力されないため、実害は小さい。改修案（v2.2.27）：`check_outputs()` で `suite_fail_count == 0` を確かめ、T104 が `(passed=True, skipped=False)` か `(passed=False, skipped=True)` のいずれかであることを確かめる。凍結中は改修しない。

### L-2 — 過去のチャット本文における正規化ハッシュ末尾の誤記

完了報告のチャット本文で、正規化ハッシュの末尾を `6f6d91` と書いていた。正本は `cf9c31889940ce4bb8fe20f811ee96a3485581343a873a682063c03e661f6d91`（末尾 `1f6d91`）。成果物側に誤りはない。

## 3. 検収時に追加された LOW（台帳には未転記 — 意図的に台帳を改変しない）

### L-3 — `NON_ABORT_PRECEDENCE_CODE_DECISIONS` 直前コメントの 1 句が不正確

公開リポジトリ作成にあたり、凍結正本 `claim_firewall_v2226_corridor_sim.py`（SHA-256 `e635b29f6cd47161784dbd4752c57baaed8fc35e80fac2b8b39083e0c722e6ec`）をこの環境で `grep` し、指摘を自分でも確認した。

`DECLARED_PRECEDENCE`（211–213 行付近）は次のとおりで、**HOLD と OK を含み、AXIOM_SHIFT を含まない**：

```
DECLARED_PRECEDENCE: Tuple[str, ...] = (
    "TAMPER", "D6_UNDECLARED", "NO_DOWNCAST", "D4", "SILENT_ABORT", "COLLAPSE", "DOMAIN", "HOLD", "OK",
)
```

問題のコメントは 259–261 行付近：

```
# v2.2.25: 非 ABORT の outcome にも明示的な内部コードを付与する（公開 Decision は不変）。
#   HOLD = TYPE_ERROR_EPISTEMIC、AXIOM_SHIFT = AXIOMATIC_POSTULATE_ISOLATED、OK = WELL_TYPED_*
#   （いずれも宣言順位 DECLARED_PRECEDENCE の外。効果の順位は EFFECT_PRIORITY どおり OK < AXIOM_SHIFT < HOLD_EPIST < ABORT_STRUCT。v2.2.26 訂正）
```

「いずれも宣言順位 DECLARED_PRECEDENCE の外」は、すぐ上に列挙された HOLD・AXIOM_SHIFT・OK の 3 つを指している。実際に宣言順位の外にあるのは **AXIOM_SHIFT のみ**である。同じコメント塊の「v2.2.26 訂正」は効果順位（`EFFECT_PRIORITY`）の記述を直したもので、「いずれも…の外」の句は残ったままである。実行時の優先順位ロジック自体の欠陥ではなく、コメントの文言だけが不正確である。

**対応：** v2.2.27 の事前登録チケットを起こす際、L-3 としてこのコメントの文言修正を登録する。v2.2.26 の凍結は解かない。

### 台帳の表記について（ハッシュと時刻。凍結 zip は再生成しない）

- 台帳 §1 の「アーカイブ外側 `SHA256SUMS.txt`（41 行）」は、`claim_firewall_v2226_artifacts.zip` 用の 41 行台帳（SHA-256 `8fc7bf54e29ae50a6fc5b9662b3030e62517c3b100a594dd9a59872360d87360`）を指す。凍結パッケージ直下の 6 行 `SHA256SUMS.txt` とは別物である。名前が紛らわしいので、本補遺で書き分ける。
- 台帳冒頭の再計算時刻「2026-12-07 22:2x JST」の伏せ字は、実際には **2026-12-07 おおよそ 22:25 JST** である（凍結 zip の mtime は 22:25）。
- 循環参照になるため、`claim_firewall_v2226_FINAL_FROZEN.zip` 自身の SHA-256 は台帳に書けない。配布用のフル 64 桁は、隣に置くサイドカー `frozen/claim_firewall_v2226_FINAL_FROZEN.zip.sha256`（`sha256sum` 形式 1 行）に記す：

  `50fc3436922f293f1ddd308ff60effcf742f07c65eaf3901d57e7622a585e611  claim_firewall_v2226_FINAL_FROZEN.zip`

### 昇格条件 — 制約 #1 と制約 #2 を書き分ける

台帳 §5 の現行表現は、「別人の `VERIFY.md` 再現をもって完全 PASS へ昇格する」と読める。しかし第三者が再現して解消されるのは台帳 §3-1（第三者再現・来歴）だけである。§3-2（Windows では OS のオープンハンドルロックにより、置換成立後の `_verify_written_target()` 経路に到達しないこと。検証済み Windows 環境は Server 2025 のみ）は、OS 仕様に由来する**恒久の適用境界**として、昇格後も残る。

第三者再現ログを受領したときの追記・引用には、監査側が確定した次の文面を用いる（台帳本文は改変しない）：

> 別の人が独立環境で claim_firewall_v2226_FINAL_FROZEN.zip（フル 64 桁 SHA-256 サイドカー照合済み）および同梱 verification_kit/VERIFY.md の手順を実行し、正規化マニフェスト cf9c31889940ce4bb8fe20f811ee96a3485581343a873a682063c03e661f6d91 と OS 別 Suite Summary 基準の一致が独立ログとして記録された時点で、制約 #1（第三者再現未了）を解除し、宣言スコープ（L0–L4 構成的ベンチマーク、POSIX 事後検出契約／Windows OS ロック契約）内での PASS へ昇格する。なお制約 #2（Windows 実機では OS ロックにより置換成立後の `_verify_written_target()` 経路に到達しない点、および検証済み Windows 環境の範囲）は仕様上の適用境界として昇格後も継続明記する。

## 4. 本リポジトリで凍結に手を加えていないこと

- `frozen/claim_firewall_v2226_FINAL_FROZEN.zip` は作成時のバイト列と同一（上記サイドカーの 64 桁）。
- `frozen/` に置いた展開済みファイルは、パッケージ内 6 行 `SHA256SUMS.txt` と一致する閲覧用コピーである。
- 本補遺・README・CI ワークフロー・Issue テンプレートは凍結の外側にある。
