# ClaimFirewall v2.2.26 — FINAL-FROZEN

**Status: `PASS_WITH_LIMITATIONS`** (`v2.2.26-FINAL-FROZEN`, formally accepted).

This repository distributes the **byte-identical** frozen package of ClaimFirewall v2.2.26 (FPCRH / ARTCO Constitutive Benchmark: Claim Firewall and 3D Viable Corridor Simulator), together with a sidecar SHA-256, an addendum that records post-freeze LOW notes without changing the ledger, and a 3-OS × Python 3.12/3.13 verification workflow that anyone can fork and run. The frozen zip and the files sealed inside it are not to be modified.

Independent third-party reproduction is **not yet available**. A GitHub Actions run started from this repository by the same operator is **not** a third-party result.

---

## これは何か、いまの状態

ClaimFirewall v2.2.26 の実装凍結パッケージと、第三者が中身を閲覧・再実行するための公開リポジトリです。外部監査（Gemini）による凍結検収の総合判定は **`PASS_WITH_LIMITATIONS`** で、`v2.2.26-FINAL-FROZEN` として正式確定しています。CRITICAL / HIGH / MEDIUM の指摘はありません。

残っている制約は次の 2 点です（詳細は `frozen/FROZEN_LEDGER_v2.2.26.md` §3 と [ADDENDUM_v2.2.26.md](ADDENDUM_v2.2.26.md)）。

1. **第三者再現がまだない**（制約 #1）。元の CI（run `47626109596`）は非公開リポジトリ `osskosc-lab/claimfirewall-v2226-verify` で、同一運用者が起動したものです。GitHub-hosted VM ではあるものの、第三者による独立ログではありません。
2. **Windows では、置換が成立したあとの `_verify_written_target()` 経路に到達していない**（制約 #2）。Windows のオープンハンドルロック（WinError 5/32）が置換そのものを先に止めるためです。確認した Windows 環境は Server 2025（NTFS）だけです。この境界は、制約 #1 が解消されて宣言スコープ内の PASS に昇格したあとも、適用範囲の恒久注記として残します。

凍結規律：正本のコードと封緘済み成果物は改変しません。改訂する場合は v2.2.27 として新しい番号で事前登録します。未実行ログの捏造は禁止します。

監査共有：

- 凍結検収：https://share.gemini.google/LMZ11K3sD0Wn
- 先行の差分・実装監査：https://share.gemini.google/MUQ2KrbYuIKr

## 正本アンカー（SHA-256、フル 64 桁）

| 対象 | SHA-256 |
| --- | --- |
| `claim_firewall_v2226_corridor_sim.py` | `e635b29f6cd47161784dbd4752c57baaed8fc35e80fac2b8b39083e0c722e6ec` |
| `claim_firewall_v2226_artifacts.zip` | `2de5779046ff4cdf536aad47c8c5a31c5092010d299a87a78eff10911afd7a77` |
| 正規化マニフェスト（全 OS セルで一致） | `cf9c31889940ce4bb8fe20f811ee96a3485581343a873a682063c03e661f6d91` |
| `claim_firewall_v2226_report.pdf` | `cdf4952c4f626c5a8644d2f706769420b0a9530345d3f2ae5f296fba18e781d4` |
| `claimfirewall_v2226_ci_results.zip` | `eab5b2557633bfcccef0df2ca6994da98913857c7a1d7f29668c9460333aa7d1` |
| `claim_firewall_v2226_FINAL_FROZEN.zip`（サイドカー） | `50fc3436922f293f1ddd308ff60effcf742f07c65eaf3901d57e7622a585e611` |

その他のアンカー（参照マニフェスト、参照 PNG、41 行 `SHA256SUMS.txt`、先行凍結版 v2.2.25 の `.py` など）は `frozen/FROZEN_LEDGER_v2.2.26.md` §1 にあります。

## OS 別の期待結果

| OS | Suite Summary | 終了コード | 正規化マニフェスト |
| --- | --- | --- | --- |
| Ubuntu / macOS（POSIX） | `116/116 PASS, 0 SKIP, 0 FAIL` | 0 | `cf9c31889940ce4bb8fe20f811ee96a3485581343a873a682063c03e661f6d91`（EXACT または NORMALIZED match） |
| Windows（non-POSIX） | `115/116 PASS, 1 SKIP (T104), 0 FAIL` | 0 | 同上 |

T104 は `os.name == 'posix'` と `os.fchmod` を必要とするため、Windows では SKIP が期待値です。Linux では参照ランと同じライブラリピン（numpy 2.5.5、matplotlib 3.11.2）であれば、生のマニフェストと PNG もバイト一致する想定です。macOS / Windows での生バイト不一致は事前登録どおり参考扱い（informational）です。詳細は成果物内 `verification_kit/VERIFY.md` を見てください。

## 第三者再現（ワンショット）

手順の本体は、成果物 zip に同梱した [`verification_kit/VERIFY.md`](frozen/claim_firewall_v2226_artifacts.zip) です。下はその前後（外側の凍結 zip とサイドカーの照合）を足した、クローン直後から実行できる手順です。依存は numpy==2.5.5 と matplotlib==3.11.2（シミュレータはそれ以外に標準ライブラリだけを使います）。**空のディレクトリ**で再実行してください（出力は `O_EXCL` で書くため、既存ディレクトリへの上書きは拒否されます）。`--log` は省略しないでください（[ADDENDUM_v2.2.26.md](ADDENDUM_v2.2.26.md) の L-1）。

参照環境（Linux）は Python 3.12.14 / 3.13.5 です。`verify_hashes.py` 自体は Python >= 3.10 と標準ライブラリだけで動きます。

### bash（Linux / macOS）

macOS では `sha256sum -c` の代わりに `shasum -a 256 -c` を使ってください。

```bash
git clone https://github.com/osskosc-lab/claimfirewall-v2226-frozen.git
cd claimfirewall-v2226-frozen

# 1. サイドカー（フル 64 桁）
( cd frozen && sha256sum -c claim_firewall_v2226_FINAL_FROZEN.zip.sha256 )

# 2. 凍結 zip を展開し、6 行 SHA256SUMS を照合
WORKDIR=$(mktemp -d)
unzip -q frozen/claim_firewall_v2226_FINAL_FROZEN.zip -d "$WORKDIR"
( cd "$WORKDIR/claim_firewall_v2226_frozen" && sha256sum -c SHA256SUMS.txt )

# 3. 成果物 zip を展開し、VERIFY.md §1 の完全性チェック
unzip -q "$WORKDIR/claim_firewall_v2226_frozen/claim_firewall_v2226_artifacts.zip" -d "$WORKDIR"
cd "$WORKDIR/claim_firewall_v2226_artifacts"
sha256sum -c SHA256SUMS.txt
python3 verification_kit/verify_hashes.py

# 4. 参照ピンで仮想環境を作る
python3 -m venv ../venv
. ../venv/bin/activate
pip install numpy==2.5.5 matplotlib==3.11.2

# 5. 空のディレクトリで -W error 再実行し、出力を照合（VERIFY.md §2）
mkdir run1 && cd run1
python -W error ../source/claim_firewall_v2226_corridor_sim.py > stdout.log 2>&1
echo exit=$?
python ../verification_kit/verify_hashes.py --outputs corridor_v2226_outputs --log stdout.log
```

期待する表示は、`exit=0`、上記の Suite Summary、および `NORMALIZED match` または `EXACT match`（正規化ハッシュ `cf9c31889940ce4bb8fe20f811ee96a3485581343a873a682063c03e661f6d91`）です。

### PowerShell（Windows）

```powershell
git clone https://github.com/osskosc-lab/claimfirewall-v2226-frozen.git
Set-Location claimfirewall-v2226-frozen

# 1. サイドカー
Set-Location frozen
$line = Get-Content -LiteralPath .\claim_firewall_v2226_FINAL_FROZEN.zip.sha256
$expected, $name = $line -split '  ', 2
$actual = (Get-FileHash -Algorithm SHA256 -LiteralPath .\claim_firewall_v2226_FINAL_FROZEN.zip).Hash.ToLower()
if ($actual -eq $expected.ToLower()) { "OK       sidecar $name" } else { "MISMATCH sidecar"; throw "sidecar mismatch" }

# 2. 凍結 zip を展開し、6 行 SHA256SUMS を照合
$WORKDIR = Join-Path $env:TEMP "claimfirewall_v2226_repro"
New-Item -ItemType Directory -Force $WORKDIR | Out-Null
Expand-Archive -LiteralPath .\claim_firewall_v2226_FINAL_FROZEN.zip -DestinationPath $WORKDIR -Force
Set-Location (Join-Path $WORKDIR "claim_firewall_v2226_frozen")
Get-Content SHA256SUMS.txt | ForEach-Object {
  $h, $p = $_ -split '  ', 2
  $a = (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLower()
  if ($a -eq $h) { "OK       $p" } else { "MISMATCH $p" }
}

# 3. 成果物 zip を展開し、VERIFY.md §1
Expand-Archive -LiteralPath .\claim_firewall_v2226_artifacts.zip -DestinationPath . -Force
Set-Location .\claim_firewall_v2226_artifacts
Get-Content SHA256SUMS.txt | ForEach-Object {
  $h, $p = $_ -split '  ', 2
  $a = (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLower()
  if ($a -eq $h) { "OK       $p" } else { "MISMATCH $p" }
}
py -3 verification_kit\verify_hashes.py

# 4. 参照ピン
python -m venv ..\venv
..\venv\Scripts\Activate.ps1
pip install numpy==2.5.5 matplotlib==3.11.2

# 5. 空のディレクトリで -W error 再実行（VERIFY.md §2）
$env:PYTHONUTF8 = "1"
New-Item -ItemType Directory run1 | Out-Null
Set-Location run1
python -W error ..\source\claim_firewall_v2226_corridor_sim.py 2>&1 | Out-File -Encoding utf8 stdout.log
$LASTEXITCODE
python ..\verification_kit\verify_hashes.py --outputs corridor_v2226_outputs --log stdout.log
```

Windows では T104 の SKIP（115/116 PASS）が期待値です。シンボリックリンクの作成に Developer Mode または昇格が必要な場合があります。OS が拒否してテストが失敗したときは、テスト ID とエラー文を Issue に書いてください。

なお、この PowerShell コマンド列そのものは実機では未検証です。Windows での検証は CI 上の `ci_verify.py` によるものです。

## 独立ログの提出

別環境で上記を実行したら、[.github/ISSUE_TEMPLATE/reproduction.md](.github/ISSUE_TEMPLATE/reproduction.md) のテンプレートで GitHub Issue を開いてください。環境、フル 64 桁のハッシュ、Suite Summary 行、終了コード、および生ログ（`stdout.log`）の添付が必要です。

独立ログが正規化マニフェストと OS 別 Suite Summary の基準に一致したとき、制約 #1 を解除し、宣言スコープ（L0–L4 構成的ベンチマーク、POSIX 事後検出契約／Windows OS ロック契約）内での PASS へ昇格します。制約 #2 は昇格後も適用境界として書き続けます。文面は [ADDENDUM_v2.2.26.md](ADDENDUM_v2.2.26.md) に監査側の確定稿があります。

## 3-OS CI ワークフロー

[`.github/workflows/verify_3os.yml`](.github/workflows/verify_3os.yml) は、`frozen/claim_firewall_v2226_artifacts.zip` に対して Ubuntu / macOS / Windows × Python 3.12 / 3.13 の 6 セルを検証します（`push` および `workflow_dispatch`）。フォークして Actions を有効にすれば、同じワークフローを自分の環境として再実行できます。

このリポジトリで運用者自身が回した CI は、**同一運用者による実行**であり、第三者再現には数えません。元の非公開 CI（run `47626109596`、commit `0e34e552`）も同様です。

## リポジトリの中身

- `frozen/claim_firewall_v2226_FINAL_FROZEN.zip` — 凍結パッケージ（バイト一致、改変禁止）
- `frozen/claim_firewall_v2226_FINAL_FROZEN.zip.sha256` — `sha256sum` 形式のフル 64 桁サイドカー
- `frozen/` 以下の展開済みファイル（台帳、`.py`、PDF、成果物 zip、CI 結果 zip、6 行 `SHA256SUMS.txt`、監査テキスト）— 閲覧用。6 行台帳と一致することを確認済み
- `ADDENDUM_v2.2.26.md` — 凍結検収の LOW 補足（台帳は変更しない）
- `ci/ci_verify.py` および `ci/install_deps.py` — 3-OS 検証ハーネス（成果物 zip のパスだけ、公開リポジトリ向けに `frozen/` へ合わせた）
- `.github/ISSUE_TEMPLATE/reproduction.md` — 独立ログ提出用テンプレート

## 限界（再掲）

- 第三者による独立再現と、この運用環境の外でのバイナリ SHA-256 再計算は、公開時点では未了です。
- Windows では置換成立後の検証経路は未到達です。確認した Windows は Server 2025 だけです。
- 同一運用者が起動した CI は第三者再現ではありません。

## ライセンス / License

このライセンス表記は凍結後に追加した外側のメタデータです。凍結パッケージ（`frozen/claim_firewall_v2226_FINAL_FROZEN.zip` および `frozen/` 内の封緘済みファイル）のバイト列は変わっていません。

Source code and scripts: MIT (LICENSE); reports, documentation, and figures: CC BY 4.0 (LICENSE-DOCS). The frozen release archive is unchanged.

ソースコードとスクリプトは MIT（[LICENSE](LICENSE)）、レポート・文書・図は CC BY 4.0（[LICENSE-DOCS](LICENSE-DOCS)）です。凍結リリースのアーカイブは未改変です。
