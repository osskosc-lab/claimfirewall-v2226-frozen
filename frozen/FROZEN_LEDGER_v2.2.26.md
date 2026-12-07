# ClaimFirewall v2.2.26 — 実装凍結アンカー台帳（`v2.2.26-FINAL-FROZEN`）

- 凍結日：2026-12-07（JST）
- 総合判定：`PASS_WITH_LIMITATIONS`（外部監査：Gemini、共有 https://share.gemini.google/LMZ11K3sD0Wn ）
- 凍結規律：本台帳以降、コード改変は禁止する。以下の SHA-256 を唯一の正本アンカーとする。改訂するときは v2.2.27 として新しい番号で事前登録する。未実行ログの捏造は禁止する。
- 全ハッシュは 2026-12-07 22:2x JST に、本機上の実ファイルから再計算した（`sha256sum`）。

## 1. 正本アンカー

| 対象 | SHA-256 |
| --- | --- |
| `claim_firewall_v2226_corridor_sim.py` | `e635b29f6cd47161784dbd4752c57baaed8fc35e80fac2b8b39083e0c722e6ec` |
| `claim_firewall_v2226_artifacts.zip`（42 エントリ） | `2de5779046ff4cdf536aad47c8c5a31c5092010d299a87a78eff10911afd7a77` |
| アーカイブ外側 `SHA256SUMS.txt`（41 行） | `8fc7bf54e29ae50a6fc5b9662b3030e62517c3b100a594dd9a59872360d87360` |
| `verification_kit/verify_hashes.py` | `d4a4f85599dadf7e6e5202c21900b130f5afd12b33eb7cd4d0e390a990826edf` |
| 参照マニフェスト（Linux、Py3.12/3.13 で同一） | `56d0156997edb485a8ffc94527fb6126678468140d41454716a64440f354aa77` |
| 参照 PNG（Linux、Py3.12/3.13 で同一） | `652bd40b34bae8bdb17b2d10895081ccf01f967001d217bf860afba36589184b` |
| 正規化マニフェスト（全 6 セル一致） | `cf9c31889940ce4bb8fe20f811ee96a3485581343a873a682063c03e661f6d91` |
| `claim_firewall_v2226_report.pdf`（7 ページ） | `cdf4952c4f626c5a8644d2f706769420b0a9530345d3f2ae5f296fba18e781d4` |
| `claimfirewall_v2226_ci_results.zip` | `eab5b2557633bfcccef0df2ca6994da98913857c7a1d7f29668c9460333aa7d1` |
| Gemini 引き継ぎ zip | `65d7b044dee5ed2a03d464c6fb3be73533f80b315c04aa4e04810610c717bc7b` |
| 先行凍結版 v2.2.25 `.py`（無改変を確認） | `778db8ed546e693abe1fa4754c2a9a43d6febd068ed26bda0b8e05f2fd0bbdf9` |

## 2. 凍結時点の再確認（本日実施）

- アーカイブ内の `SHA256SUMS.txt` にある 41 ファイルはすべて OK（`sha256sum -c`、rc=0）。
- ローカルの最終ラン（py312_run1、py313_run1）について `verify_hashes.py --outputs … --log …` を実行した。マニフェストと PNG が EXACT match、`116/116 PASS, 0 SKIP, 0 FAIL`。
- CI run 47626109596（osskosc-lab/claimfirewall-v2226-verify、commit 0e34e552）の 6 セルの `summary.json` を見直した。

| セル | 環境 | Suite Summary | 正規化マニフェスト | 生バイト一致（C6） |
| --- | --- | --- | --- | --- |
| ubuntu py3.12 / 3.13 | Linux 7.0 azure、Py 3.12.16 / 3.13.18 | 116/116 PASS, 0 SKIP | `cf9c3188…1f6d91` | 一致（必須条件） |
| macos py3.12 / 3.13 | macOS 26.7.2 arm64、Py 3.12.10 / 3.13.17 | 116/116 PASS, 0 SKIP | `cf9c3188…1f6d91` | 不一致（参考扱いと事前登録済み） |
| windows py3.12 / 3.13 | Windows Server 2025、Py 3.12.10 / 3.13.17 | 115/116 PASS, 1 SKIP（T104）, 0 FAIL | `cf9c3188…1f6d91` | 不一致（参考扱いと事前登録済み） |

必須ステップのうち不合格はどのセルでも 0 件。合格しなかったのは、事前登録で参考扱い（informational）とした非 Linux の C6 生バイト比較だけである。

## 3. 残る制約（主張範囲の境界）

1. 第三者再現：CI は GitHub-hosted のクリーン VM で走らせたが、起動したのは同一運用者で、リポジトリも非公開。別の人による再現と、本環境外でのバイナリ SHA-256 再計算はまだ行っていない。
2. Windows：オープンハンドルロック（WinError 5/32）が置換そのものを先に止めるため、置換が成立した後の `_verify_written_target()` 検出経路は Windows 実機で一度も通っていない。検証した環境は Windows Server 2025（NTFS）の 2 セルだけ。

## 4. 次の改訂（v2.2.27）に持ち越す LOW 指摘（凍結中は改修しない）

- L-1：`verify_hashes.py --outputs` を `--log` なしで実行すると、`normalize_manifest()` が T104 と `suite_*_count` を除外するため、T104 や fail 件数を改ざんしたマニフェストも検出されない（コードを読んで確認した）。改修案：`check_outputs()` で `suite_fail_count == 0` を確かめ、T104 が (passed=True, skipped=False) か (passed=False, skipped=True) のどちらかであることを確かめる。
- L-2：完了報告のチャット本文で、正規化ハッシュの末尾を `6f6d91` と誤記していた。正しくは `…1f6d91`。成果物の側に誤りはない。

## 5. 凍結解除（完全 PASS 昇格）の条件

別の人が `verification_kit/VERIFY.md` の手順を実行して、正規化マニフェスト `cf9c3188…1f6d91` と Suite Summary の基準に一致し、そのログが独立に記録されたとき。
