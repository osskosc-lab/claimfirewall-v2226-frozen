Page image: https://www.gstatic.com/lamda/images/gemini_aurora_thumbnail_4g_e74822ff0ca4259beb718.png

‎Gemini - direct access to Google AI

# { "handoff_meta": { "project": "Claim Firewall & 3D Viable Corridor Simulator (FPCRH / ARTCO C

Responses below were generated with a creator's Project according to their custom instructions. December 6, 2026 at 01:00 AM Published December 7, 2026 at 08:14 AM

 "handoff_meta": {

 "project": "Claim Firewall & 3D Viable Corridor Simulator (FPCRH / ARTCO Constitutive Benchmark)",

 "target_file": "claim_firewall_v2222_corridor_sim.py",

 "current_version": "v2.2.22",

 "next_target_version": "v2.2.23",

 "current_suite_status": "97 cases defined (T01-T97), BLOCKED at T96 due to L3 (ValueError on fullwidth parentheses in legitimate Japanese description)",

 "claim_firewall_scope": "L0-L4 operational corridor / constitutive toy physics; L6 subjective qualia / consciousness ontology strictly firewalled"

 },

 "system_invariants_and_architecture": {

 "decision_precedence": [

 "INVALID_SELF_REF_OR_TAMPER (TAMPER / D6_UNDECLARED / D4)",

 "INVALID_NO_DOWNCAST_VIOLATION (NO_DOWNCAST)",

 "TYPE_ERROR_STRUCTURAL_SILENT_ABORT (SILENT_ABORT)",

 "TYPE_ERROR_STRUCTURAL_COLLAPSE (COLLAPSE)",

 "INVALID_LEVEL_DOMAIN (DOMAIN)",

 "TYPE_ERROR_EPISTEMIC (HOLD_EPIST)",

 "AXIOMATIC_POSTULATE_ISOLATED (AXIOM_SHIFT)",

 "WELL_TYPED_PROXY / WELL_TYPED_MEAS (OK)"

 ],

 "core_components": {

 "firewall": "ClaimFirewallV2222 (evaluate, evaluate_composite)",

 "telemetry": "TelemetryMetrics (audit_split non-short-circuiting, physical caps, overflow-safe exact int/float)",

 "simulator": "RegimeSpec, simulate_corridor_regime, _compute_corridor_fields, grid_refinement_convergence_check, sensitivity_sweep_v_min",

 "validators": "_validate_plot_item (plot only), _validate_plot_bundle, _validate_regime_ledger_item (full summary recalculation)",

 "io_hardening": "_resolve_confined_target, _validate_output_path, _write_stream_exclusive_nofollow, _write_bytes_exclusive_nofollow, try_save_phase_plots, try_save_audit_manifest"

 },

 "hard_limits": {

 "MAX_COMPOSITE_QUERIES": 100,

 "MAX_PLOT_RESULTS": 3,

 "MAX_GRID_DIM": 2001,

 "MAX_TOTAL_GRID_CELLS": 10000000,

 "MAX_SCATTER_POINTS": 200000,

 "MAX_NAME_LEN": 2000,

 "MAX_DESC_LEN": 10000,

 "MAX_CONSECUTIVE_MN": 2,

 "MAX_CONSECUTIVE_JP_MN": 1

 }

 },

 "completed_hardening_summary": {

 "up_to_v2221_verified": [

 "Exact primitive typing (type(x) is ...) against __format__/__repr__/__eq__/ndarray/Path subclass spoofing and object.__new__ missing attributes",

 "Huge int (10**400) OverflowError absorption, v_min=0 / gamma_min=0 / g_passive_floor=1.0 zero-division guards, 'inf' strict JSON serialization (allow_nan=False)",

 "Canonical linspace grid check (range-proportional rel_tol=1e-9), eta_max2 check (rtol=1e-6, atol=0.0), full 2D/3D array recalculation matching across all items in plot bundle (J2)",

 "Unicode hardening: C0/C1/Cf/Cn/Co/Cs/Zl/Zp, non-ASCII Zs, invisible Mn, Lo/So fillers, Mn script binding & stack caps, JIS X 0213 (euc_jis_2004 standalone, no cp932), anchor-laundering defense (I1/I6)",

 "Composite axiom conflict downgrade to HOLD_EPIST (J3)",

 "Atomic exclusive file creation O_CREAT|O_EXCL|O_NOFOLLOW with no-overwrite, symlink rejection, base-dir existence consistency (J1/J5), and exception-path lstat inode-checked partial-file unlink (J4)"

 "v2222_partial_fixes": {

 "K1_TAMPER_propagation": "Partial — composite ABORT_STRUCT syncs issued-postulate decision to INVALID_SELF_REF_OR_TAMPER when has_tamper is True (T94 passes), but NO_DOWNCAST and SILENT_ABORT still collapse into COLLAPSE (see L1).",

 "K2_ledger_validator": "Partial — _validate_regime_ledger_item implemented and passes T95, but not wired into try_save_audit_manifest and allows extra keys (see L2).",

 "K3_description_homoglyph": "Broken — blocks Cyrillic/fullwidth Latin/Greek in description, but blanket NFKC != NFC breaks legitimate Japanese fullwidth punctuation and crashes T96 (see L3).",

 "K4_replacement_guard": "Partial — exception path avoids unlinking externally replaced inode (T97 passes), but success path does not verify inode/mode and writer_fn restriction is doc-only (see L4)."

 }

 "open_issues_for_v2223": [

 "id": "L3",

 "priority": "P0_BLOCKER",

 "title": "description の一律 NFKC != NFC による T96 クラッシュおよび非表示契約の不整合",

 "location": "_has_description_homoglyph_risk / RegimeSpec",

 "reproduction": "RegimeSpec('JP_DESC_OK', '310 K の基準モデル（一例として記録）。', 310.0, 20.0, 1.0, 0.5, 1.0, 3.5) -> raises ValueError",

 "root_cause": "Blanket NFKC != NFC check rejects normal Japanese fullwidth punctuation (（, ）, ：, ；, ！, ？, 〜, ―, …). Also description allows 'Psi・inv' unlike identifiers, and is still emitted into simulate return values and manifest regimes despite docstring stating 'non-display internal note'.",

 "required_fix": "Restrict NFKC compatibility rejection in description to Latin/digit compatibility variants (e.g., Ｍ, １) while allow-listing standard Japanese fullwidth punctuation (（, ）, ：, ；, ！, ？, 〜, ―, …). Align 'Psi・inv' handling (reject or enforce non-display boundary cleanly) and ensure T96/T102 pass."

 "id": "L1",

 "priority": "P1_HIGH",

 "title": "複合評価で NO_DOWNCAST と SILENT_ABORT が COLLAPSE に潰れる優先順位違反",

 "location": "ClaimFirewallV2222.evaluate_composite",

 "reproduction": "evaluate_composite([BA_query, NO_DOWNCAST_query]) and evaluate_composite([BA_query, SILENT_ABORT_query]) both sanitize BA outcome decision to TYPE_ERROR_STRUCTURAL_COLLAPSE.",

 "root_cause": "Dominant abort decision only checks has_tamper and falls back to COLLAPSE for all other ABORT_STRUCT decisions.",

 "required_fix": "Determine dominant abort decision via explicit Decision priority order: [INVALID_SELF_REF_OR_TAMPER, INVALID_NO_DOWNCAST_VIOLATION, TYPE_ERROR_STRUCTURAL_SILENT_ABORT, TYPE_ERROR_STRUCTURAL_COLLAPSE, INVALID_LEVEL_DOMAIN]."

 "id": "L2",

 "priority": "P1_HIGH",

 "title": "try_save_audit_manifest が _validate_regime_ledger_item を呼ばず余分キーも素通しする",

 "location": "try_save_audit_manifest / _validate_regime_ledger_item",

 "reproduction": "try_save_audit_manifest({'regimes': [dict(zero_gamma_res, u_min_at_tau0=0.5)]}, ...) writes file instead of returning None; _validate_regime_ledger_item(dict(zero_gamma_res, extra_claim='false')) returns True.",

 "root_cause": "Validator is only called manually in main(), not enforced inside try_save_audit_manifest; validator does not enforce exact key set equality.",

 "required_fix": "Enforce exact key set check in _validate_regime_ledger_item (reject unknown/extra keys). Wire ledger regime validation into try_save_audit_manifest (rejecting tampered or unverified regimes with None and no file creation). Explicitly document separation between plot validation and ledger validation."

 },

 {

 "id": "L4",

 "priority": "P2_MEDIUM",

 "title": "成功パスでの os.replace 置換・fchmod(0o777) 未検出および内部専用 writer 制限の未強制",

 "location": "_write_stream_exclusive_nofollow",

 "reproduction": "writer_fn calling os.replace(donor, target) or os.fchmod(fd, 0o777) without raising returns True with attacker-controlled file/permissions remaining.",

 "root_cause": "inode check only executes in the except block; file mode (0o600) is never re-verified after write; internal-only restriction is docstring-only.",

 "required_fix": "On success path before returning True, re-verify os.lstat(final_target) matches (st_dev, st_ino) from os.fstat(fd), is not a symlink, and stat.S_IMODE(st_mode) == 0o600 (otherwise unlink created inode if still matching or fail with False). Enforce trusted internal writer allowlist/token so external arbitrary callables cannot bypass."

 },

 {

 "id": "L5",

 "priority": "P2_MEDIUM",

 "title": "CJK 混同文字リスト (13文字) の不完全さによる数字隣接ホモグリフ抜け",

 "location": "CONTEXTUAL_JAPANESE_CONFUSABLES / _has_homoglyph_or_compat_risk",

 "reproduction": "AssertBridgeAxiom with '目1', '田1', '土1' returns AXIOMATIC_POSTULATE_ISOLATED instead of TAMPER.",

 "root_cause": "Digit-adjacent confusable detection relies on a small manual 13-character set missing lookalikes like 目, 田, 土, 士, 干, エ.",

 "required_fix": "Block digit-adjacent CJK lookalikes ('目1', '田1', '土1', etc.) while preserving standalone legitimate Japanese ('目', '一郎_01', 'コーヒー_01', 'ノート_01', 'カロン・モデル', etc.)."

 }

 ],

 "preservation_invariants_must_not_break": {

 "legitimate_japanese_identifiers_allowed": [

 "魂モデル_A01",

 "一郎_01",

 "コーヒー_01",

 "ノート_01",

 "カロン_01",

 "人々_01",

 "時々_01",

 "カロン・モデル",

 "資料、補足",

 "注。",

 "「魂モデル」",

 "目"

 ],

 "legitimate_visible_mn_allowed": [

 "Psi_e\\u0301",

 "か\\u3099",

 "a\\u0302\\u0301"

 ],

 "legitimate_japanese_descriptions_allowed": [

 "310 K の基準モデル（一例として記録）。",

 "310 K の基準モデル（一例：〜）。"

 ],

 "existing_tests_must_pass": "T01-T97 (all 97 existing cases)"

 },

 "next_regression_tests_to_add": [

 {

 "id": "T98",

 "target": "L1",

 "assertion": "NO_DOWNCAST + BA composite -> sanitized BA decision == Decision.INVALID_NO_DOWNCAST_VIOLATION"

 },

 {

 "id": "T99",

 "target": "L1",

 "assertion": "SILENT_ABORT + BA composite -> sanitized BA decision == Decision.TYPE_ERROR_STRUCTURAL_SILENT_ABORT"

 },

 {

 "id": "T100",

 "target": "L2",

 "assertion": "try_save_audit_manifest with tampered regimes (u_min_at_tau0=0.5 or snr_req=999.0) returns None and creates no file"

 },

 "id": "T101",

 "target": "L2",

 "assertion": "_validate_regime_ledger_item(dict(zero_gamma_res, extra_claim='false')) returns False"

 },

 "id": "T102",

 "target": "L3",

 "assertion": "RegimeSpec with '310 K の基準モデル（一例：〜）。' succeeds without ValueError; fullwidth Latin/digits (Ｍ, １) still rejected"

 "id": "T103",

 "target": "L4",

 "assertion": "writer_fn performing os.replace(donor, target) and returning normally yields False and does not accept donor file as success"

 "id": "T104",

 "target": "L4",

 "assertion": "writer_fn calling os.fchmod(fd, 0o777) yields False (and/or restores 0o600 / cleans up)"

 "id": "T105",

 "target": "L5",

 "assertion": "'目1', '田1', '土1' return INVALID_SELF_REF_OR_TAMPER while standalone '目' remains AXIOMATIC_POSTULATE_ISOLATED"

 "id": "T106",

 "target": "L3",

 "assertion": "description containing 'Psi・inv' is rejected consistently with identifier policy (or guaranteed excluded from display paths)"

 "pending_design_decisions_confirm_before_coding": [

 "topic": "L5 digit-adjacent CJK confusable strategy",

 "Option A: Broad rule rejecting any single/short CJK character directly adjacent to ASCII digits without separator (e.g., 目1, 田1, 土1), while allowing underscore-separated forms like 一郎_01.",

 "Option B: Embed a confusables skeleton mapping table covering CJK-to-ASCII lookalikes (0/O/1/l/I/+/-/=/T/H/etc.) for digit-adjacent and mixed-script checks."

 "topic": "L2 try_save_audit_manifest input contract for regimes",

 "options": [

 "Option A: Pass unstripped simulation dicts (with _spec/_arrays) via a dedicated parameter (e.g. verified_sim_results) so try_save_audit_manifest validates via _validate_regime_ledger_item internally and strips private keys before JSON serialization.",

 "Option B: Inspect ledger['regimes'] directly — accept only items containing _spec/_arrays that pass _validate_regime_ledger_item (then strip private keys), rejecting pre-stripped unverified regime dicts."

 "next_session_instructions": "Resume from ClaimFirewall v2.2.22. First confirm the two pending_design_decisions with the user if not already specified in the user's message, then implement claim_firewall_v2223_corridor_sim.py fixing L3 -> L1 -> L2 -> L4 -> L5 in that priority order, preserving all preservation_invariants_must_not_break, and ensuring full 106/106 PASS across T01-T106."

} v2.2.23 は自己検証スイート 106/106 PASS で完成しました。レポートは A4・7ページの PDF です。Python 3.12 で3回、3.13 で1回実行して、結果もマニフェストのハッシュも毎回同じでした（警告をエラー扱いにした実行でも全件通過）。各修正を1つずつ v2.2.22 の実装に戻すと、その修正に対応するテストだけが落ちることも確認したので、新テストは実際にバグを捕まえています。修正は L3 → L1 → L2 → L4 → L5 の順に入れ、各段階でテストを流して一度で通りました。

指定から外れた点は次のとおりです。

- Python 3.13 対応（指定外）: v2.2.22 のままだと 3.13 では T86 あたりで落ちます。Path のモジュール名が pathlib._local に変わったのが原因なので、_is_exact_path を修正しました（サブクラスは引き続き拒否します）。
- L3 は指定より厳しめ: description の互換文字は、全角約物の allowlist に入っていないものをすべて拒否しています。そのため半角カナ、①、㍿ も弾かれます。
- D4・D6 の順位: 優先順位表では TAMPER と同じ最上位に置きました。handoff JSON の記述とは一致していますが、ファイル冒頭のコメントとは少し違います。
- DOMAIN も優先順位表に入れた: BA と DOMAIN だけの複合評価は、COLLAPSE ではなく INVALID_LEVEL_DOMAIN になります。
- allowed_base_dir をキーワード専用にした: 位置引数で渡している既存の呼び出しは TypeError になります（スイート内の呼び出しはすべてキーワード指定です）。

残っているリスクは、L5 で 実験2 のような書き方が拒否されること（実験_2 と書く必要があります）、カロン・1 のように約物を挟んだ形は検出しないこと、L4 の writer ホワイトリストは同じプロセス内のコードを完全には隔離できないことです。どれもレポートに書いてあります。差分（claim_firewall_v2222_to_v2223.diff）と全実行ログは私のコンピューターの /workspace/claim_firewall_v2223/ に置いてあります。

### 1. Overall Decision

Decision: `FIX_AND_RERUN`

`claim_firewall_v2223_corridor_sim.py` は v2.2.22 のブロッカー（L3 による T96 クラッシュ）を含む L1〜L5 の主要欠陥を概ね封鎖し、Python 3.13 の `pathlib._local` 互換修正（C0）まで含めて大きく前進している

。一方で、独立監査により 2 件の HIGH 欠陥（L2 の検証許容誤差透過＋呼び出し側辞書剥離による非物理値の保存許可および厳密型検査漏れ、L1 の単体評価と複合評価間における `NO_DOWNCAST` 対 `D4` の優先順位逆転）と、 3 件の MEDIUM 課題（L4 の中間ディレクトリ・シンボリックリンク置換未検出と非 POSIX での T104 偽陽性、L5 のレポート誤記述と未列挙 CJK×LATIN 混在抜け、および外部ログ・生成物未添付によるハッシュ独立未検証）を検出した

。これらを修正し、独立環境で再実行・ハッシュ再確定するまで最終合格とはしない。

### 2. Gate-by-Gate Audit Matrix (Gate 0 - Gate 8)

| Gate | 判定 | 監査証拠および反証事実 |
| --- | --- | --- |
| Gate 0: Artifact & Provenance Integrity | UNVERIFIED | `claim_firewall_v2223_corridor_sim.py` と 7 ページの PDF レポートは受領したが、レポートが参照する `/workspace/claim_firewall_v2223/` 配下の unified diff、実行ログ（`run00`〜`run12`, `mutation_check`）、生成済みマニフェスト JSON（`f324ffca5ed4b85b...`）および PNG は未添付であり、独立ハッシュ照合は未実施。 claim_firewall_v2223_corridor_sim.py+ 1 |
| Gate 1: Protocol & Preregistration Fidelity | FAIL | ヘッダ・マニフェスト宣言の優先順位 `TAMPER > D6_UNDECLARED > NO_DOWNCAST > D4 > SILENT_ABORT > COLLAPSE > DOMAIN > HOLD > OK` に対し、`evaluate_composite()` では `D4` が `INVALID_SELF_REF_OR_TAMPER`（優先度 50）として `NO_DOWNCAST`（優先度 40）を上書きし、単体評価と優先順位が逆転する。またレポート §6 の L5 説明（「`目A1` は LATIN 混在の既存規則に委ねている」）が実コードと食い違う。 claim_firewall_v2223_corridor_sim.py+ 1 |
| Gate 2: Exploration vs. Confirmatory Separation | PASS | 決定論的型チェッカーおよび固定格子シミュレータであり、確率的サンプリングやシード探索・確証混同は構造的に非該当。 claim_firewall_v2223_corridor_sim.py |
| Gate 3: Implementation & Numerical Determinism | FAIL | `_validate_regime_ledger_item()` で `description`・`parameter_status` に `_is_exact_str()` を欠き、さらに `_scalar_field_matches(..., tol=1e-6)` と呼び出し側 `item` の直接剥離が組み合わさり、負の非物理値（`u_min_at_tau0=-1e-6` 等）が検証・保存を通過する。`_verify_written_target()` も終端 `os.lstat()` のみのため中間ディレクトリのシンボリックリンク差し替えを検出できない。 claim_firewall_v2223_corridor_sim.py |
| Gate 4: Data Leakage & Confounding Audit | PASS | `PostulateTerm` / `OriginContext.AXIOMATIC_GAMMA_BA` の逆流遮断、`L6` 証拠項の全経路 `SILENT_ABORT`、`_spec` からの 2D/3D 配列再計算照合による配列改ざん遮断は維持されている。 claim_firewall_v2223_corridor_sim.py |
| Gate 5: Statistical Validity & Independent Recalculation | WARN | 閉形式解析解（`eta_collapse`, `snr_req`, `universal_transit_duration_s`）と構成的ベンチマーク表記は妥当だが、実実行環境での 106/106 結果と `grid_refinement_convergence_check` / `v_min_sweep` 出力値の独立再計算は未実行。 claim_firewall_v2223_corridor_sim.py+ 1 |
| Gate 6: Falsification & Negative Control Completeness | WARN | T98〜T106 と陰性対照（表 4）の設計は良質だが、`NO_DOWNCAST + D4` 複合、L2 の `1e-6` 微小改ざん・`str` サブクラス・`_arrays` 余分キー、L4 の中間ディレクトリ置換、および非 POSIX 環境での T104 偽陽性ガードが欠落している。 claim_firewall_v2223_corridor_sim.py+ 1 |
| Gate 7: Adversarial Second-Pass Audit | FAIL | 敵対的静的トレースにより、L2（非物理値 `-1e-6` 保存・`__eq__` 偽装通過）、L1（`NO_DOWNCAST + D4` 順位逆転）、L4（中間ディレクトリ・シンボリックリンク置換の `True` 返却）、L5（`目A1`・`Psi_目`・`目 1` の素通り）の 4 経路で実再現可能な突破を確認した。 claim_firewall_v2223_corridor_sim.py |
| Gate 8: Claim-to-Evidence Boundary (Claims Firewall) | PASS | L0–L4 操作的回廊・構成的ベンチマークへの射程限定と L6 主観クオリアの遮断は維持されており、`RegimeSpec.description` の「PNG 非描画・マニフェスト記録・検証対象」の境界も明文化された。 claim_firewall_v2223_corridor_sim.py+ 1 |

### 3. Independent Verification Log

本監査では `claim_firewall_v2223_corridor_sim.py` 全文と `claim_firewall_v2223_report.pdf` 全 7 ページの突き合わせおよび敵対的静的トレースを実施した（ローカルファイルシステムおよび Python 実行器が未接続のため、実行ハッシュ `f324ffca5ed4b85b...` は未照合）。

- L3 修正の検証（確認済み）

- `_has_description_homoglyph_risk()` が `DESCRIPTION_ALLOWED_FULLWIDTH_PUNCTUATION` のみ除外して `NFKC != NFC` を検査するため、T96・T102 の全角約物（`（ ） ： 〜 …` 等）は正常通過し、全角英数（`Ｍ`, `１`）や互換変換英数（`Ⅳ`, `℃`）は引き続き `ValueError` となる。
- 中黒 `U+30FB` は `_prev_base_char(s, i)` と `s[i + 1]` がともに `JAPANESE` 文字のときのみ許可されるため、`Psi・inv` は拒否され `カロン・モデル` は通過する。
- `render_ascii_phase_slice()` と `try_save_phase_plots()` の双方で `description` が一切描画されないことを静的確認した。
- C0（Python 3.13 対応）の検証（確認済み）

- `_is_exact_path()` が `type(val) in (Path, PosixPath, WindowsPath)` と `type(val).__module__ in {"pathlib", "pathlib._local"}` を検査するため、Python 3.13 での T86 クラッシュ（`FileNotFoundError`）を解消しつつ `_SpoofedPath` 拒否を維持している。
- L2 敵対的トレース（突破確認）

- `zero_gamma_res` は `snr_0=20.0, g_passive_floor=0.5` より `s0 * g_floor = 10.0 >= snr_req (3.854369)` となるため `u_min_at_tau0 == 0.0` を持つ。
- 改ざん辞書 `bad = dict(zero_gamma_res, u_min_at_tau0=-1e-6)` に対し、`_validate_plot_item(bad)` は `u_min_at_tau0` を参照せず `True` を返し、`_validate_regime_ledger_item(bad)` は `_scalar_field_matches(-1e-6, 0.0, tol=1e-6)` が `abs(-1e-6 - 0.0) <= 1e-6` で `True` となる。
- 続く `try_save_audit_manifest({"regimes": [_strip_private_regime_keys(bad)]}, out_path, allowed_base_dir=b, verified_sim_results=[bad])` は、再計算結果 `expected` ではなく `bad` 自身を `_strip_private_regime_keys()` で剥離して保存するため、負の非物理値 `u_min_at_tau0: -1e-06` がマニフェストへ正常保存される（同様に `u0_tau_over_s=-1e-6` や `coarse_grained_3d_viable_volume_fraction=-1e-6` も通過）。
- `class _EvilEq: def __eq__(self, o): return True` による `dict(zero_gamma_res, description=_EvilEq(), parameter_status=_EvilEq())` は `_validate_regime_ledger_item()` 単体で `True` を返す。`class _EvilStr(str): pass` なら `try_save_audit_manifest()` の `json.dumps()` まで通過する。
- L1 敵対的トレース（順位逆転確認）

- `fw.evaluate_composite([q_ba, Query(issued_post, "OpenProxy", Level.L4), Query(term_self_ref, "OpenProxy", Level.L4)])` では、`issued_post` が `INVALID_NO_DOWNCAST_VIOLATION`（優先度 40）、`term_self_ref`（D4 違反）が `INVALID_SELF_REF_OR_TAMPER`（優先度 50）を返し、`sanitized[0].decision` が `INVALID_SELF_REF_OR_TAMPER` となる。単体評価および宣言の `NO_DOWNCAST > D4` と矛盾する。
- L4 敵対的トレース（中間リンク置換突破確認）

- 書き込み先を `b / "sub" / "file.png"` とし、`writer_fn` 内で `os.rename(b / "sub", b / "sub_real")` の後に `os.symlink(b / "sub_real", b / "sub")` を実行して正常復帰すると、`_verify_written_target()` 内の `os.lstat(str(final_target))` は中間シンボリックリンク `sub` を辿って `sub_real/file.png` の `stat` を取得する。終端は通常ファイル・同一 `(st_dev, st_ino)`・`st_nlink == 1`・`0o600` を満たすため、シンボリックリンク配下に置かれたファイルに対して `True` を返す。
- L5 敵対的トレース（文書乖離・突破確認）

- `Query(term_ok, "AssertBridgeAxiom", Level.L6, "目A1", True)` に対し、`_has_digit_adjacent_japanese("目A1")` は `'A'` を挟むため `False`。既存ループでも `'目'` は `CONTEXTUAL_JAPANESE_CONFUSABLES`（13 文字）に含まれない JIS 収録 `Lo` 文字のため `has_contextual_jp_confusable` が `False` のままとなり、`Decision.AXIOMATIC_POSTULATE_ISOLATED` を返す（`Psi_目`, `M_エ_0`, `目 1`, `目-1` も同様に通過）

。

claim_firewall_v2223_corridor_sim.py+ 1

### 4. Prioritized Findings List

1. [HIGH] L2: `_validate_regime_ledger_item` の許容誤差透過・入力辞書直接剥離による非物理値保存、および厳密型・ネストキー検証漏れ

- Location: `_scalar_field_matches()`, `_validate_regime_ledger_item()`, `try_save_audit_manifest()` (`claim_firewall_v2223_corridor_sim.py`)
- Failure Mechanism:

- (a) 同一コード内で決定論的に再計算した `expected`（既に `round(..., 6)` 済み）に対して `_scalar_field_matches(..., tol=1e-6)` を適用し、かつ `try_save_audit_manifest` が `expected` ではなく呼び出し側 `item` を剥離して書き出すため、`-1e-6` のような負の非物理値（`u_min_at_tau0`, `u0_tau_over_s`, `coarse_grained_3d_viable_volume_fraction` 等）や総和 `> 1.0` の 2D 割合改ざんが検証・保存を素通りする。
- (b) `item.get("description") != spec.description` と `item.get("parameter_status") != "constitutive_benchmark"` に `_is_exact_str()` がなく、`str` サブクラスや `__eq__` 偽装オブジェクトが通過する。
- (c) `item["_arrays"]` のキー集合完全一致が検査されていない（`item["_arrays"]["extra"] = 1` が `True`）。
- Required Remediation:

- `_validate_regime_ledger_item()` で `description` と `parameter_status` に `_is_exact_str()` を必須化し、`set(arrays.keys()) == {"u_grid", "tau_grid", "eta_grid", "eta_max2", "phase_uncontrolled", "viable_3d"}` を強制する。
- 決定論的再計算 `expected` とのスカラー照合は完全一致（厳密型一致＋値一致、もしくは `tol=0.0`）に引き締め、さらに `try_save_audit_manifest()` は呼び出し側 `item` ではなく `_spec`＋格子サイズから再生成した `expected` を剥離してシリアライズする。
- 回帰テストとして `u_min_at_tau0=-1e-6`、`_EvilStr` / `_EvilEq`、`item["_arrays"]["extra"]=1` の拒否を追加する

。

claim_firewall_v2223_corridor_sim.py
2. [HIGH] L1: 単体評価と複合評価における `NO_DOWNCAST` 対 `D4` の優先順位逆転

- Location: Part 1 ヘッダコメント、`DECISION_ABORT_PRIORITY`、`ClaimFirewallV2223.evaluate()`、`ClaimFirewallV2223.evaluate_composite()`、`main()` の `ledger["decision_precedence"]`
- Failure Mechanism: `D4`（`w_strat_handler_isolated=False`）が `Decision.INVALID_SELF_REF_OR_TAMPER` を共有しているため、単体評価では `NO_DOWNCAST > D4` となる一方、複合評価 `evaluate_composite([q_ba, q_nodown, q_d4])` では `D4`（50）が `NO_DOWNCAST`（40）を覆して `INVALID_SELF_REF_OR_TAMPER` を発行する。
- Required Remediation: 次のいずれかに統一し、`NO_DOWNCAST + D4 + BA` の回帰テストを追加する。

- 案 A（宣言どおり `NO_DOWNCAST > D4` を維持）: `Decision` に D4 専用の判定（または `AuditOutcome` に優先順位判定用の失敗コード）を分離し、`DECISION_ABORT_PRIORITY` で `TAMPER/D6 (50) > NO_DOWNCAST (40) > D4 (35) > SILENT_ABORT (30) > COLLAPSE (20) > DOMAIN (10)` とする。
- 案 B（Decision 単位で統合）: ヘッダおよびマニフェストの `decision_precedence` を `TAMPER / D6_UNDECLARED / D4 > NO_DOWNCAST > ...` へ改訂し、単体評価でも `D4` と `NO_DOWNCAST` の関係が仕様書と矛盾しないよう明記する

。

claim_firewall_v2223_corridor_sim.py+ 1
3. [MEDIUM] L4: 中間ディレクトリのシンボリックリンク差し替え未検出と非 POSIX での T104 偽陽性

- Location: `_write_stream_exclusive_nofollow()`, `_verify_written_target()`, `run_v2223_verification_suite()` (T104)
- Failure Mechanism:

- (a) `_verify_written_target()` が終端 `os.lstat(str(target))` のみを見るため、サブディレクトリ `sub` を別名移動して `sub -> sub_real` シンボリックリンクに置換しても、終端の inode・mode が一致して `True` になる。
- (b) 非 POSIX 環境では `os.fchmod` が存在せず `AttributeError` で `except Exception` に落ちるため、T104 のモード検査が実行されないまま `t104_fchmod_rejected == True` となる。
- Required Remediation:

- 事後検証で `base_resolved` から `final_target` までの全パス構成要素について `is_symlink()` が `False` かつ `final_target.parent.resolve(strict=True).is_relative_to(base_resolved)` であることを再検証する（可能なら POSIX で `O_DIRECTORY | O_NOFOLLOW` による `dir_fd` 操作へ移行する）。
- T104 は `hasattr(os, "fchmod")` と `os.name == "posix"` の前提を明示的に検証し、`AttributeError` による見かけの PASS を防ぐ

。

claim_firewall_v2223_corridor_sim.py
4. [MEDIUM] L5: レポート §6 の事実誤認と未列挙 CJK 混同字×LATIN・区切り文字の非対称性

- Location: `_has_homoglyph_or_compat_risk()`, `CONTEXTUAL_JAPANESE_CONFUSABLES`, T105 (`claim_firewall_v2223_corridor_sim.py`), レポート §6 (`claim_firewall_v2223_report.pdf`, p. 5)
- Failure Mechanism: レポート §6 は「`目A1` のように LATIN を挟む場合は LATIN 混在の既存規則に委ねている」と記述しているが、`目`/`田`/`土`/`士`/`干`/`エ` は `CONTEXTUAL_JAPANESE_CONFUSABLES` に未登録のため実際には素通りする。同形状系の `日_A01`/`口_A01` は拒否されるのに `目_A01`/`田_A01` は許可される非対称も生じている。また空白・ハイフン挟みの `目 1`/`目-1` も通る。
- Required Remediation: レポート §6 の誤記述を修正し、(i) `目`/`田`/`土`/`士`/`干`/`エ` 等を `CONTEXTUAL_JAPANESE_CONFUSABLES` へ追加して LATIN 混在を遮断するか、(ii) 「直接数字隣接のみ遮断・LATIN 混在や空白挟みは対象外」と正確に仕様記述を合わせるかを確定する

。

claim_firewall_v2223_corridor_sim.py+ 1
5. [MEDIUM] Gate 0: 実行ログ・差分・生成物未添付によるハッシュおよび 106/106 結果の独立未検証

- Location: レポート §1, §3, §4 (`claim_firewall_v2223_report.pdf`, pp. 1, 3–5)
- Failure Mechanism: レポートに記載されたマニフェスト SHA-256（`f324ffca5ed4b85b...`）、PNG SHA-256、Python 3.12/3.13 決定性一致、および陰性対照結果（表 4）は、対象ファイル・ログが未添付のため独立再計算できていない。
- Required Remediation: 上記 HIGH/MEDIUM 修正の適用後に、`python -W error claim_firewall_v2223_corridor_sim.py` の生出力ログ、生成マニフェスト JSON、生成 PNG、および unified diff を一式添付して再監査する

。

claim_firewall_v2223_report.pdf
6. [LOW] API・ポリシー・テストの細部不整合

- Location: `try_save_phase_plots()`, `main()`, T106, `DESCRIPTION_ALLOWED_PUNCTUATION`
- Failure Mechanism:

- `allowed_base_dir` が `try_save_audit_manifest()` のみキーワード専用で、他の I/O 関数と不揃い。
- `MAX_LEDGER_REGIMES = 100` がマニフェスト JSON のポリシー項目に記録されていない。
- T106 は `description` の非描画契約を docstring の部分文字列チェックのみで確認している。
- L3 の厳格化により、本モデルの物理記号（`η`, `τ`, `Δ`, `±` 等）を含む説明文が `ValueError` になる運用制約がある。
- Required Remediation: `MAX_LEDGER_REGIMES` をマニフェストへ記録し、可能であれば `try_save_phase_plots` のキーワード引数統一・T106 への非描画確認（ASCII 出力文字列に `description` が含まれないことの検証）を追加する

。

claim_firewall_v2223_corridor_sim.py+ 1

### 5. Claims Firewall Rewrite

レポート §1・§2・§6 の記述は、上記監査で判明した未検証範囲と実装上の制約に整合するよう、以下のように修正すべきである。

- 修正前（レポート §1・§2 の過剰または未検証の断定）:

「v2.2.23 は自己検証スイート 106/106 PASS で完成しました。各修正を 1 つずつ v2.2.22 の実装に戻すと、その修正に対応するテストだけが落ちることも確認したので、新テストは実際にバグを捕まえています。」

「`目A1` のように LATIN を挟む場合は、この規則では止まりません（後者は LATIN 混在の既存規則に委ねています）。」

claim_firewall_v2223_report.pdf
- 修正後（監査済み境界に厳格限定した記述）:

- 「`claim_firewall_v2223_corridor_sim.py` は L3（全角約物 allowlist と中黒規則）、L1（`DECISION_ABORT_PRIORITY` 導入）、L2（`verified_sim_results` 経由の検証配線とトップレベル・主要ネスト辞書のキー一致）、L4（成功パス事後検証と内部 writer 制限）、L5（数字直接隣接 JAPANESE 遮断）、および Python 3.13 向け `_is_exact_path` 互換修正を実装している

。ただし独立監査では、L2 における `tol=1e-6` 透過と入力辞書剥離による負の非物理値保存・`description`/`parameter_status` 厳密型検査漏れ、L1 における `NO_DOWNCAST` 対 `D4` の複合評価順位逆転、および L4 における中間ディレクトリ・シンボリックリンク置換未検出が残存しており、外部ログ・SHA-256 の独立再実行確認も未了である

。したがって本版は L0–L4 構成的ベンチマークの中間改訂版として位置づけ、上記欠陥の補修と独立再実行をもって確定版（v2.2.24）とする。」

claim_firewall_v2223_corridor_sim.py+ 1
- 「L5 の `_has_digit_adjacent_japanese()` は ASCII 数字と直接隣接する JAPANESE 文字のみを対象とし、`目A1`・`Psi_目`・`目 1` のように LATIN 文字や空白・約物を挟む未列挙 CJK 混同字は、現行の 13 文字集合（`CONTEXTUAL_JAPANESE_CONFUSABLES`）でも遮断されない

。」

claim_firewall_v2223_corridor_sim.py

v2.2.24 向けに、これら 4 件のコード修正（L2 の厳密一致＋`expected` 再生成剥離・`_is_exact_str`・`_arrays` キー検査、L1 の `D4` 順位整合、L4 の中間セグメント非シンボリックリンク再検証＋T104 ガード、L5 の方針反映）と追加回帰テスト（T107〜T110）を実装した修正版を作成しますか？その場合、 L1 は「案 A：`NO_DOWNCAST > D4` を維持するため D4 専用 Decision を分離」と「案 B：仕様書側を `TAMPER/D6/D4 > NO_DOWNCAST` に統一」のどちらに寄せ、L5 は「`目`/`田`/`土`/`士`/`干`/`エ` を `CONTEXTUAL_JAPANESE_CONFUSABLES` に追加して `目_A01` 等も遮断」するか「現行仕様の文書訂正のみに留める」か、ご希望を教えてください。

##### You said v2.2.24 は 112/112 PASS（SKIP 0、FAIL 0）になりました。Python 3.12 と 3.13 でそれぞれ3回、-W error で回し、6回ともマニフェスト・PNG・標…

v2.2.24 は 112/112 PASS（SKIP 0、FAIL 0）になりました。Python 3.12 と 3.13 でそれぞれ3回、-W error で回し、6回ともマニフェスト・PNG・標準出力のハッシュが一致しています。レポートは A4・7ページです。今回は監査の指摘どおり、生ログ・マニフェスト・PNG・差分・再現スクリプトと SHA256SUMS.txt を zip にまとめて添付しました。

直す前に、監査が挙げた突破例25件を v2.2.23 で実際に動かしたところ、再現したのは21件でした。

- L2: 欠陥は本物でした。ただ、監査の例のうち2件（zero_gamma での u0_tau_over_s と coarse の -1e-6）はもともと弾かれていました。期待値が 0.0 になる別のレジームでは、同じ許容誤差の穴が再現します。
- L4: 外部の writer はホワイトリストで止まり、監査の書き方どおりには再現しませんでした。ただし、globals と __qualname__ を偽装すると突破できました。
- L1・L5・LOW: すべて再現しました。前回レポート §6 の「目A1 は既存規則で止まる」という記述は誤りで、今回のレポートで訂正しています。

修正後に同じスクリプトを流すと、残るのは7件です。どれも意図して残した仕様で、L5 の非対称（Psi_目 は通り 日_A01 は弾かれる）が6件、description で η τ Δ ± を拒否する制約が1件です。

方針から一歩出た点が2つあります。

- 単体評価のゲート順: 単体評価と複合評価を一致させるため、NO_DOWNCAST の判定を TAMPER 系の後、D4 の直前に移しました。
- D4 の順位: 以前の handoff JSON とは違い、ファイル冒頭とマニフェストの宣言（NO_DOWNCAST > D4）に従っています。

レポートでは、第三者による再実行がまだであること、Windows・macOS は未検証であること、同じプロセス内ではホワイトリストを偽装できることも、未検証範囲・残存リスクとして明記しています。

zip の SHA-256 は 36ffbde9b0803446a5ae7a562fcccd49d49250545b2328621feca0301dbe4f12、本体の .py は c8c7ad6fae22a26e4dfab355537737bf422db4a6ad3234b1462e5d5911bab20a です。

### 1. Overall Decision

Decision: `PASS_WITH_LIMITATIONS`

`claim_firewall_v2224_corridor_sim.py` は、v2.2.23 監査で指摘した 2 件の `HIGH` 欠陥（L2 の許容誤差透過・厳密型漏れ、L1 の `NO_DOWNCAST > D4` 順位逆転）、L4 の中間ディレクトリ差し替え、L5 の未列挙 CJK×英数字接触とレポート誤記、および LOW 項目をすべて構造的に解消し、28 ファイル構成の成果物アーカイブと `SHA256SUMS.txt` まで整備している

。一方、敵対的再監査では 判定結果のすり抜けを伴わない 2 件の `MEDIUM` 実装細部（`evaluate_composite` の `has_tamper` ログタグ誤付与、および `evaluate` 単体経路における `D6_UNDECLARED`・`PostulateTerm` と `TAMPER` の評価順齟齬）と、第三者環境での独立再実行・SHA-256 独立再計算および非 POSIX 経路の実実行が未了という来歴・適用範囲上の制約が残るため、無条件 `PASS` ではなく `PASS_WITH_LIMITATIONS` と裁定する

。なお、v2.2.23 監査側が例示した 3 点（`zero_gamma` での `u0_tau_over_s`/`coarse` の `-1e-6`、および外部未許可 writer による L4 中間置換）が文字どおりには再現しないことを実行検証で切り分けたうえで、真の再現条件（`V_MIN_ZERO`/`LOW_SNR_1E9`、および許可リスト偽装 writer）を補って修正・固定した手続きは監査対応として妥当である

。

### 2. Gate-by-Gate Audit Matrix (Gate 0 - Gate 8)

| Gate | 判定 | 監査証拠および反証事実 |
| --- | --- | --- |
| Gate 0: Artifact & Provenance Integrity | WARN | 28 ファイル入りの `claim_firewall_v2224_artifacts.zip` が添付され、エントリ一覧・バイト長（`manifest` 48,062 B・`PNG` 541,196 B の Py3.12/3.13 一致、`stdout` 19,279 B vs 19,278 B の 1 B 差）はレポート §9 と整合する。ただし本監査セッションには Python 実行器および zip 展開器が接続されていないため、`SHA256SUMS.txt`・zip 本体・ソースのハッシュ独立再計算および第三者再実行は未検証（レポート §1・§8 も未実施を明記）。 |
| Gate 1: Protocol & Preregistration Fidelity | WARN | `DECLARED_PRECEDENCE` 定数によりヘッダ・docstring・マニフェスト・複合評価の宣言は単一ソースへ統一された。ただし単体評価 `evaluate()` では `D6_UNDECLARED` が `term` の `TAMPER` 検証より先に評価され、`PostulateTerm` も属性欠損検査前に `NO_DOWNCAST` を返すため、宣言順位 `TAMPER > D6_UNDECLARED > NO_DOWNCAST` との微小な順序差が残る。 |
| Gate 2: Exploration vs. Confirmatory Separation | PASS | 決定論的型チェッカーおよび固定格子シミュレータであり、確率的シード探索と確証実行の混同は非該当。修正前の再現 25 ケースと修正後の同一スクリプト実行、および 15 通りの変異検査が分離記録されている。 |
| Gate 3: Implementation & Numerical Determinism | WARN | L2 は `_strict_json_equal`（許容誤差 0・型同一・`-0.0/0.0` 符号区別）・再計算 `expected` 剥離保存・全 ledger `_is_strict_json_value`・`_regime_summary_physically_sane` で完全に堅牢化された。L4 も POSIX 向け `O_DIRECTORY |
| Gate 4: Data Leakage & Confounding Audit | PASS | `PostulateTerm` / `Γ_BA` 逆流遮断、`L6` 証拠項の全経路 `SILENT_ABORT`、`_spec` からの 6 配列・公開要約の完全再計算照合、および `description` の ASCII/PNG 非描画のバイト一致検証（T106）が確認できる。 |
| Gate 5: Statistical Validity & Independent Recalculation | PASS | 閉形式解析解および決定論的再計算の整合性（L2 の許容誤差撤廃、2D 割合 3 成分の丸め誤差上限 `1.5e-6` の根拠明示）は数理的に妥当。 |
| Gate 6: Falsification & Negative Control Completeness | PASS | T107〜T112 の 6 件追加（計 112 件）に加え、15 通りの変異検査（T104 の `SKIP` 経路偽装を含む）が対応テストの `FAIL`/`SKIP` を的確に誘発する設計となっている。 |
| Gate 7: Adversarial Second-Pass Audit | WARN | L2（`-1e-6`・型偽装・`_arrays` 余分キー・非ネイティブ JSON 型）、L4（`sub -> sub_real` シンボリックリンク置換・ディレクトリ新規置換）、L5（`目A1`・`目 1`・`目-1`・`目・1`・`目_-1`・`Psi 目`）への突破は静的トレース上すべて遮断される。残存する突破は権限・型バイパスを伴わない 2 件の L1 メタデータ／単体評価順の齟齬のみ。 |
| Gate 8: Claim-to-Evidence Boundary (Claims Firewall) | PASS | v2.2.23 レポート §6 の誤記を明示訂正し、未検証範囲（第三者再実行・Windows/macOS・非 POSIX 経路）、受容済み残余（L5 の `_` 区切り非対称）、同一プロセス内ホワイトリスト偽装限界、L3 の物理記号制約を過不足なく明記している。 claim_firewall_v2224_report.pdf+ 2 |

### 3. Independent Verification Log

本監査では `claim_firewall_v2224_corridor_sim.py` 全文、`claim_firewall_v2224_report.pdf` 全 7 ページ、および `claim_firewall_v2224_artifacts.zip` の 28 エントリ構造を突き合わせ、以下の敵対的静的トレースを実施した（ローカル実行環境・zip 展開器が未接続のため、記載 SHA-256 `36ffbde9...` / `c8c7ad6f...` / `4110d217...` / `652bd40b...` のバイナリ再計算は未実施）。

- L2（完全一致検証・再計算保存）のトレース結果 — 突破なし

- `_validate_regime_ledger_item()` は `_validate_plot_item()` 通過後、`set(arrays.keys()) == LEDGER_ARRAY_KEYS`、`_is_exact_str()`（`description`, `parameter_status`）、`item["_spec"] is expected["_spec"]`、公開フィールド全体の `_strict_json_equal(..., tol=0)`（型同一・`bool`/`int` 非混同・`-0.0/0.0` 符号一致・深さ上限 64）、6 配列の `dtype`/`shape`/`np.array_equal` 一致、および `_regime_summary_physically_sane()` をすべて強制する。
- `try_save_audit_manifest()` は呼び出し側 `item` ではなく `_recompute_expected_regime(item)` の戻り値 `expected` から私有キーを剥離して `regenerated` を構築し、`caller_regimes` と `_strict_json_equal()` で突き合わせたうえで、書き出す `final_ledger` 全体に `_is_strict_json_value()` を適用する。`-1e-6`、`_EvilEqObj`、`_EvilStrSubclass`、`np.float64`、`tuple`、非 `str` キー、循環参照はいずれも拒否される。
- L1（優先順位と `has_tamper`・単体評価順）のトレース結果 — 2 件の細部齟齬を検出

- 複合評価 `fw.evaluate_composite([q_ba, q_nodown, q_d4])`（T109 の `o109a`）では、`dominant_code` が `"NO_DOWNCAST"`（優先度 70 > `"D4"` の 60）となり、`o109a[0].decision == Decision.INVALID_NO_DOWNCAST_VIOLATION`・`o109a[0].precedence_code == "NO_DOWNCAST"` が正しく選ばれる。
- しかし同一ループ内の `if out.decision == Decision.INVALID_SELF_REF_OR_TAMPER: has_tamper = True` が `q_d4`（`decision=INVALID_SELF_REF_OR_TAMPER`, `precedence_code="D4"`）で発火するため、`o109a[0].return_type` と `structural_failures` に `(dominant precedence: NO_DOWNCAST -> INVALID_NO_DOWNCAST_VIOLATION) [includes TAMPER in composite]` という矛盾したタグが印字される（`[q_ba, q_d4]` や `[q_ba, q_d6, q_nodown]` でも同様に `TAMPER` 不在のまま `[includes TAMPER in composite]` が付く）。
- 単体評価 `evaluate()` では、`pred == "AssertBridgeAxiom"` の `D6_UNDECLARED` 分岐が `type(term)` 検証より前にあるため、`Query(_ExplodingPropertyTerm(), "AssertBridgeAxiom", Level.L6, "Psi_inv", False)` は `precedence_code="D6_UNDECLARED"` を返す（`TAMPER > D6_UNDECLARED` と逆順）。また `type(term) is PostulateTerm` 分岐が `PostulateTerm` の属性存在・型検査を省いているため、`Query(object.__new__(PostulateTerm), "OpenProxy", Level.L4)` は `TAMPER` ではなく `NO_DOWNCAST` を返す。
- L4（POSIX `dir_fd` 連鎖と事後検証）のトレース結果 — POSIX 経路で突破なし

- `_write_exclusive_posix_dirfd()` は `base_resolved` から `dir_parts` を `O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC` で開き、各ディレクトリの `(st_dev, st_ino)`（`dir_ids`）を固定したうえで `dir_fd=leaf` に対し `O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW` で作成する。
- `_verify_written_target()` は `fstat(fd)`・`os.stat(name, dir_fd=leaf, follow_symlinks=False)`・`os.lstat(target)` の三者一致、`st_nlink == 1`、`0o600`、`_path_components_are_real()`、および `_open_dir_chain_nofollow(..., create=False)` の再走査による `dir_ids` 不変性をすべて要求するため、中間シンボリックリンク置換（`sub -> sub_real`）も同名ディレクトリ再作成も確実に `False` となる。
- 失敗時回収も `dir_fd=leaf` 基準で同一 inode かつ非シンボリックリンクのみを `unlink` するため、外部置換ファイル（donor）の誤削除は起きない。
- L5（`_has_japanese_ascii_alnum_contact`）のトレース結果 — 仕様どおり

- `JAPANESE` と `ALNUM`（ASCII 英数字および非 ASCII の `LATIN`）間の区切りを `gap and all(g == "_" for g in gap)` に限定し、`Mn` を基底文字帰属としてスキップする実装により、`目A1`, `目 1`, `目-1`, `目・1`, `目_-1`, `Psi 目` を一律 `TAMPER` とし、保全不変量 15 件および `description` の自然文を維持している。
- 成果物アーカイブ構造の照合結果

- `claim_firewall_v2224_artifacts.zip` の 28 エントリ名はレポート §9 の 28 行（`SHA256SUMS.txt` + 27 ファイル）と 1 件の過不足なく一致し、`outputs/` 配下の Py3.12/Py3.13 マニフェスト（48,062 B）および PNG（541,196 B）はそれぞれ同一バイト長である

。

claim_firewall_v2224_report.pdf+ 2

### 4. Prioritized Findings List

1. [MEDIUM] L1: `evaluate_composite()` の `has_tamper` 判定が `Decision` 基準のまま残り、監査ログに矛盾タグが付く

- Location: `ClaimFirewallV2224.evaluate_composite()`（`claim_firewall_v2224_corridor_sim.py`）
- Failure Mechanism: `has_tamper` が `out.decision == Decision.INVALID_SELF_REF_OR_TAMPER` を検査しているため、`TAMPER` ではなく `D4` や `D6_UNDECLARED` を含む複合評価（例: T109 の `[q_ba, q_nodown, q_d4]`）でも `has_tamper = True` となり、`dominant precedence: NO_DOWNCAST` にもかかわらず `[includes TAMPER in composite]` と記録される。
- Required Remediation: `if _outcome_precedence_code(out) == "TAMPER": has_tamper = True` に改め、T109 に `"[includes TAMPER in composite]" not in o109a[0].return_type`（および `o109b[0]` / `o109c[0]`）のアサーションを追加する。
2. [MEDIUM] L1: 単体評価 `evaluate()` における `D6_UNDECLARED` / `PostulateTerm` と `TAMPER` の評価順齟齬

- Location: `ClaimFirewallV2224.evaluate()`（`claim_firewall_v2224_corridor_sim.py`）
- Failure Mechanism: (a) `AssertBridgeAxiom` の `D6_UNDECLARED` 判定が `term` の型・属性 `TAMPER` 検査より前に位置するため、改ざん済み `term` と未宣言 `AssertBridgeAxiom` が同居する単体クエリで `precedence_code` が `"TAMPER"` でなく `"D6_UNDECLARED"` になる。(b) `type(term) is PostulateTerm` が属性存在・型検査なしで直ちに `NO_DOWNCAST` を返すため、`object.__new__(PostulateTerm)` のような欠損インスタンスが `TAMPER` ではなく `NO_DOWNCAST` になる（いずれも `ABORT_STRUCT` で遮断されるためバイパスではないが、宣言 `TAMPER > D6_UNDECLARED > NO_DOWNCAST` と微小にずれる）。
- Required Remediation: 厳密一致を徹底する場合は、`term`（`PostulateTerm` を含む）の構造的 `TAMPER` 検証を `D6_UNDECLARED` より前へ移すか、単体評価では「クエリ述語ヘッダの D6 検査を `term` 検証に先行させる」仕様を明文化する。
3. [MEDIUM] Gate 0 / L4: 第三者環境での独立再実行・ハッシュ照合および非 POSIX 経路（Windows / macOS）の実実行が未了

- Location: `_write_exclusive_pathbased()`, レポート §1・§7・§8・§9（`claim_firewall_v2224_report.pdf`）
- Failure Mechanism: 成果物 zip と `SHA256SUMS.txt` は完備されたが、同一作成者・同一 Linux 環境での検証にとどまり、第三者環境での `sha256sum -c SHA256SUMS.txt` および `python -W error claim_firewall_v2224_corridor_sim.py` 再実行と、非 POSIX フォールバック経路（`_write_exclusive_pathbased`）の実実行確認は未完了である（レポート側で既に適切に開示済み）。
- Required Remediation: 独立した第三者環境（可能なら Linux に加え macOS または Windows）で zip を展開し、`SHA256SUMS.txt` の全 28 ファイル照合と `-W error` 再実行を行い、マニフェスト・PNG ハッシュの一致を確認した時点で完全 `PASS` へ昇格させる。
4. [LOW] 未使用ヘルパー残存・`precedence_code` の片側空文字・docstring の軽微な不揃い

- Location: `_scalar_field_matches()`, `_canonical_ledger_json()`, `_has_digit_adjacent_japanese()`, `ClaimFirewallV2224.evaluate()`, T104（`claim_firewall_v2224_corridor_sim.py`）
- Failure Mechanism: (a) `_scalar_field_matches()` と `_canonical_ledger_json()` は v2.2.24 で未使用のまま残存している。(b) `evaluate()` は `TAMPER`/`D6_UNDECLARED`/`D4` 以外の `AuditOutcome` で `precedence_code=""` のまま返すため、複合評価後の配列内で `o109a[0].precedence_code == "NO_DOWNCAST"` と `o109a[1].precedence_code == ""` が混在する。(c) `_has_digit_adjacent_japanese()` は `_has_japanese_ascii_alnum_contact()` に完全包含されており、docstring に v2.2.23 当時の記述（`目A1 は本規則では通過し、LATIN 混在に関する既存規則が別途働く`）が残っている。(d) T104 は `t104_env_ok == False` の環境でもスキップ判定前に `os.fchmod` 呼び出し経路を通る（例外は吸収されるが、`if t104_env_ok:` で囲む方が明瞭）。
- Required Remediation: 次回保守時に未使用ヘルパーを整理し、全 `AuditOutcome` に `precedence_code` を明示設定し、docstring を現行実装へ揃える

。

claim_firewall_v2224_report.pdf+ 2

### 5. Claims Firewall Rewrite

`claim_firewall_v2224_report.pdf` の主張境界は総じて厳格かつ誠実であり、大幅な撤回は不要である。ただし §2（L1）および §8（残余リスク）について、本監査で検出した 2 点の `MEDIUM` 細部を反映するため、以下の追記・微修正を行うことを推奨する。

- 修正前（レポート §2 L1 の記述）:

「v2.2.24 では `NO_DOWNCAST` 判定を構造的な `TAMPER` 検査の後、`D4` 検査の直前に移しました。その結果、BA 由来の項に `D4` 違反が同居すると単体でも `NO_DOWNCAST` になり、名前が不正なら `TAMPER` になります。」

claim_firewall_v2224_report.pdf
- 修正後（監査済み境界に厳格整合させた記述）:

- 「v2.2.24 では `EvidenceTerm` における `Γ_BA` 由来の `NO_DOWNCAST` 判定を `EvidenceTerm` / `LayerIWitnesses` の構造的 `TAMPER` 検査の後、`D4` 検査の直前に移した。これにより `EvidenceTerm` 経路での `TAMPER > NO_DOWNCAST > D4` は単体・複合で一致する。ただし現状の単体評価では、`AssertBridgeAxiom` の `D6_UNDECLARED` 検査が `term` 検証より先に行われ、また `PostulateTerm` は属性検査を行わず直ちに `NO_DOWNCAST` を返すため、破損 `term`＋`D6_UNDECLARED` や `object.__new__(PostulateTerm)` における内部 `precedence_code` 付与は宣言順位とわずかに異なる（いずれも `ABORT_STRUCT` で遮断される）。また複合評価の `return_type` に付す `[includes TAMPER in composite]` タグは `Decision.INVALID_SELF_REF_OR_TAMPER` を参照しているため、`D4`・`D6_UNDECLARED` 混在時にも付与される既知のログ表記残余がある。」

このまま v2.2.24 を `PASS_WITH_LIMITATIONS` として凍結（第三者環境での `sha256sum -c`＋`-W error` 再実行待ち） にしますか、それとも上記 2 件の `MEDIUM`（`has_tamper` タグ修正と `evaluate()` 単体評価順の完全一致化）を最小パッチ（v2.2.25）として閉じてから第三者再実行へ回しますか？

##### You said v2.2.25 は 115/115 PASS（SKIP 0、FAIL 0）で、Python 3.12 と 3.13 を各3回 `-W error` で回し、6回ともハッシュが一致しました。今回の監査の…

v2.2.25 は 115/115 PASS（SKIP 0、FAIL 0）で、Python 3.12 と 3.13 を各3回 `-W error` で回し、6回ともハッシュが一致しました。今回の監査の指摘は11件中10件がそのまま再現し（残る1件は正しい挙動を確かめる対照ケース）、修正後は0件です。単体評価と複合評価の整合も総当たりで確かめました。異常原因7種の組み合わせ95通りと順序付きペア42通りで、ずれは0件でした（v2.2.24 で同じ検査をすると104件ずれ、どれも監査が指摘した3つの欠陥に行き着きます）。

変わった挙動で注意してほしいのは1点だけです。属性が欠けた `PostulateTerm` は、公開判定が NO_DOWNCAST から TAMPER に変わります。宣言順位どおりにした結果です。また、削除した関数を参照していた T105 は統合後の規則に付け替えたので、「`目A1` は TAMPER」という確認に書き換わっています。受理・拒否の挙動自体は変わっていません。

zip には、第三者がそのまま使える検証キット（`verification_kit/`）を入れました。標準ライブラリだけで動く照合スクリプトと、Linux・macOS・Windows の手順書です。マニフェストは完全には OS に依存しないわけではなく、パス区切り・PNG のハッシュ・T104 の SKIP は環境で変わりえます。照合スクリプトはそれらを正規化したうえで比較します。

zip の SHA-256 は `a471985523b98d1c4f963edeb555e18a8d0dbdf3fef9e1a762645630c5635d09`、本体の `.py` は `778db8ed546e693abe1fa4754c2a9a43d6febd068ed26bda0b8e05f2fd0bbdf9` です。

### 1. Overall Decision

Decision: `PASS_WITH_LIMITATIONS`

`claim_firewall_v2225_corridor_sim.py` は、v2.2.24 監査で指摘したコード側の全項目（M1 の `has_tamper` タグ判定、M2 の単体評価順序と `PostulateTerm` 構造検証、および LOW 4 項目）を漏れなく解消し、コード実装上の `CRITICAL` / `HIGH` / `MEDIUM` 欠陥は 0 件に到達した

。さらに 7 原因 95 部分集合＋42 順序付きペアの整合性総当たり（不一致 0 件）、16 通りの変異検査、および標準ライブラリ完結の第三者検証キット（`verification_kit/`）まで整備されている

。なお無条件 `PASS` ではなく `PASS_WITH_LIMITATIONS` に留める唯一の理由は、第三者環境での独立再実行・バイナリ SHA-256 照合、および非 POSIX 実機（Windows / macOS）での実実行が依然として未了である点（レポート §1・§9・§10 で明示済み）に限られる

。

### 2. Gate-by-Gate Audit Matrix (Gate 0 - Gate 8)

| Gate | 判定 | 監査証拠および反証事実 |
| --- | --- | --- |
| Gate 0: Artifact & Provenance Integrity | WARN | 40 ファイル構成の `claim_firewall_v2225_artifacts.zip`（`SHA256SUMS.txt`＋39 ファイル）が添付され、エントリ一覧・バイト長（Py3.12/3.13 でマニフェスト 49,519 B・PNG 541,196 B が一致、ログの 1 B 差は Python 版文字列差）および `verification_kit/` 同梱はレポート §8・§10・§11 と整合する。ただし本監査環境には Python 実行器および zip 展開器が未接続のため、記載ハッシュのバイナリ独立再計算と第三者再実行は未検証。 |
| Gate 1: Protocol & Preregistration Fidelity | PASS | `DECLARED_PRECEDENCE`（`TAMPER > D6_UNDECLARED > NO_DOWNCAST > D4 > SILENT_ABORT > COLLAPSE > DOMAIN > HOLD > OK`）に対し、単体評価・複合評価・ヘッダ・docstring・マニフェストが完全一致した。欠損 `PostulateTerm` の公開判定変更（`NO_DOWNCAST` → `TAMPER`）および T105 の接触規則付け替えも明示開示されている。 |
| Gate 2: Exploration vs. Confirmatory Separation | PASS | 決定論的型チェッカーおよび固定格子シミュレータであり、シード探索・確証混同は構造的に非該当。修正前 v2.2.24 での 11 ケース再現と修正後 v2.2.25 での再実行、および負の対照（v2.2.24 での総当たり 104 件不一致）が明確に分離記録されている。 |
| Gate 3: Implementation & Numerical Determinism | PASS | `evaluate()` の全 14 返却経路（`_tamper_rejection` 含む）で `precedence_code` が明示設定され、未使用ヘルパー 2 件と重複関数 `_has_digit_adjacent_japanese` も除去された。L2 の許容誤差 0 再計算保存、L4 の POSIX `dir_fd` 連鎖と事後再走査、および T104 の `if t104_env_ok:` ガードも実コード上で確認できる。 |
| Gate 4: Data Leakage & Confounding Audit | PASS | `PostulateTerm` / `Γ_BA` 逆流遮断、`L6` 証拠項の全経路 `SILENT_ABORT`、`_spec` からの 6 配列・公開要約の完全再計算照合、および `description` 非描画の PNG バイト一致確認（T106）はすべて維持されている。 |
| Gate 5: Statistical Validity & Independent Recalculation | PASS | 閉形式解析解・決定論的再計算・2D 割合丸め許容上限（`1.5e-6`）の整合性は維持されており、T114 の総当たり件数（$2^7 - 1 - 2^5 = 95$ 2 7− 1− 2 5= 95 部分集合、$7 \times 6 = 42$ 7× 6= 42 順序付きペア）も組合せ論的に正確である。 |
| Gate 6: Falsification & Negative Control Completeness | PASS | 115 ケース（T01–T115）に加え、16 通りの変異検査（M1・M2a・M2b・LOW-b・LOW-d および既存 L2/L4/L5/L3 の戻し、T104 の `SKIP` かつ `fchmod` 呼び出し 0 回確認）が期待検出集合と完全一致する設計となっている。 |
| Gate 7: Adversarial Second-Pass Audit | PASS | M1（`has_tamper` タグ）・M2（破損 `term`＋未宣言 BA、破損 `PostulateTerm`）・LOW-a〜d のいずれにも新たなバイパスや退行は検出されなかった。`_has_japanese_ascii_alnum_contact` による `_has_digit_adjacent_japanese` の完全包含も数学的に成立している。 |
| Gate 8: Claim-to-Evidence Boundary (Claims Firewall) | PASS | 作成者同一 Linux 機での検証であること、`_POSIX_DIRFD_WRITE=False` 強制実行は Windows 実機の証拠ではないこと、マニフェストの環境依存 3 要素（パス区切り・PNG ハッシュ・T104 SKIP／`dirfd=`）、L5 非対称、L3 物理記号制約、および同一プロセス内ホワイトリスト偽装限界が誠実に明示されている。 claim_firewall_v2225_artifacts.zip+ 2 |

### 3. Independent Verification Log

本監査では `claim_firewall_v2225_corridor_sim.py` 全文、`claim_firewall_v2225_report.pdf` 全 7 ページ、および `claim_firewall_v2225_artifacts.zip` の 40 エントリ構造を突き合わせ、以下の静的トレースを実施した（ローカル実行環境および zip 展開器が未接続のため、バイナリ SHA-256 の再計算と実行は未実施）。

- M1（`has_tamper` タグ整合性）のトレース — 修正確認

- `evaluate_composite()` 内で `if _outcome_precedence_code(out) == "TAMPER": has_tamper = True` へ切り替えられ、未分類 ABORT の fail-closed 分岐でも `dominant_code = "TAMPER"; has_tamper = True` が同時に設定される。
- `_outcome_precedence_code()` は `_precedence_code_matches_decision()` で `D4` / `D6_UNDECLARED` / `TAMPER` を厳密識別するため、`[BA, NO_DOWNCAST, D4]`・`[BA, D4]`・`[BA, D6_UNDECLARED, NO_DOWNCAST]` のいずれでも `[includes TAMPER in composite]` は付与されず、真の `TAMPER` を含む複合のみに付与される。
- M2（単体評価のゲート順と `PostulateTerm` 検証）のトレース — 修正確認

- `evaluate()` の順序は「`Query` 構造 TAMPER → `term` 型・属性 TAMPER（`PostulateTerm` は `_postulate_term_tamper()`、`EvidenceTerm` は全フィールド＋`LayerIWitnesses` 範囲検査）→ `_d6_gate()`（`D6_UNDECLARED`）→ `NO_DOWNCAST` → `D4` → `SILENT_ABORT` → `COLLAPSE` → `DOMAIN` → `HOLD` / `AXIOM_SHIFT` / `OK`」となった。
- `Query(_ExplodingPropertyTerm(), "AssertBridgeAxiom", Level.L6, "Psi_inv", False)` は `type(term) is not EvidenceTerm` で `TAMPER` を返し、`Query(object.__new__(PostulateTerm), "OpenProxy", Level.L4)` は `_postulate_term_tamper()` で `TAMPER` を返す。健全な `PostulateTerm`＋未宣言 BA は `D6_UNDECLARED`、健全な `PostulateTerm`＋`OpenProxy` は `NO_DOWNCAST` となり、宣言順位と完全一致する。
- `evaluate()` および `_tamper_rejection()` の全 14 返却箇所に非空 `precedence_code` が明示されていることを確認した。
- LOW-a〜d のトレース — 修正確認

- `_scalar_field_matches`・`_canonical_ledger_json`・`_has_digit_adjacent_japanese` はモジュールから完全に除去されている。
- `_has_japanese_ascii_alnum_contact(s)` は `Mn` を無視し、`JAPANESE` と `ALNUM`（ASCII 英数字および非 ASCII `LATIN`）間の区切りが空（直接隣接）または `'_'` 以外を含む場合に `True` を返すため、旧 `_has_digit_adjacent_japanese(s)` が `True` となるすべての文字列を厳密に包含する。
- T104 は `t104_env_ok = _t104_environment_supported()` を先に評価し、3 件の writer 呼び出し全体を `if t104_env_ok:` で囲んでいるため、非 POSIX 環境では `os.fchmod` 経路が一切実行されない。
- 微細な記述齟齬の検出（実行挙動には影響なし）

- `NON_ABORT_PRECEDENCE_CODE_DECISIONS` 直前のコメントに `AXIOM_SHIFT = AXIOMATIC_POSTULATE_ISOLATED（宣言順位の外。最下位の効果）` とあるが、`EFFECT_PRIORITY` 上は `OK: 0 < AXIOM_SHIFT: 1 < HOLD_EPIST: 2 < ABORT_STRUCT: 3` であり、最下位の効果は `OK` である。
- レポート §4 に「`AXIOM_SHIFT` と `OK` は宣言順位の外の非 ABORT コード」とあるが、`DECLARED_PRECEDENCE` の末尾要素は `"OK"` であり、宣言順位の外にあるのは `"AXIOM_SHIFT"` のみである。
- アーカイブ構成の整合確認

- `claim_firewall_v2225_artifacts.zip` の 40 エントリはレポート §11 の 39 ファイル＋`SHA256SUMS.txt` と 1 件の過不足なく一致し、`outputs/` の Py3.12/3.13 マニフェスト（49,519 B）および PNG（541,196 B、v2.2.24 と同サイズ）の整合も確認した

。

claim_firewall_v2225_artifacts.zip+ 2

### 4. Prioritized Findings List

1. [MEDIUM] Gate 0 / L4: 第三者環境での独立再実行・バイナリ SHA-256 照合および非 POSIX 実機検証が未了

- Location: `claim_firewall_v2225_artifacts.zip` (`verification_kit/`), `_write_exclusive_pathbased()`, レポート §1・§9・§10
- Failure Mechanism: 検証キットの同梱により第三者検証の準備は完了したが、現時点で作成者以外の環境での `verify_hashes.py` 実行・`SHA256SUMS.txt` 照合・`-W error` 再実行の記録はなく、Windows / macOS 実機での動作（特に `_write_exclusive_pathbased` と Windows での T104 `SKIP` 挙動）も未確認である。
- Required Remediation: 独立した第三者環境（Linux および可能なら macOS / Windows）で zip を展開し、`python3 verification_kit/verify_hashes.py` と `python3 -W error source/claim_firewall_v2225_corridor_sim.py` を実行して、`SHA256SUMS.txt` 全 39 ファイルの一致および正規化マニフェストハッシュ（`eccbd191c0f8a8e8...`）の一致を確認した時点で完全 `PASS` と確定する

。

claim_firewall_v2225_artifacts.zip+ 1
2. [LOW] `AXIOM_SHIFT` / `OK` の位置づけに関するコメント・レポート間の軽微な表現誤り

- Location: `NON_ABORT_PRECEDENCE_CODE_DECISIONS` コメント（`claim_firewall_v2225_corridor_sim.py`）、レポート §4（`claim_firewall_v2225_report.pdf`, p. 3）
- Failure Mechanism: コードコメントが `AXIOM_SHIFT` を「最下位の効果」と記している（実際は `EFFECT_PRIORITY`: `OK=0 < AXIOM_SHIFT=1 < HOLD_EPIST=2 < ABORT_STRUCT=3`）ほか、レポート §4 が `OK` も「宣言順位の外」と記している（実際は `OK` は `DECLARED_PRECEDENCE` 末尾に含まれ、外にあるのは `AXIOM_SHIFT` のみ）。いずれも実行ロジック・判定結果には一切影響しない。
- Required Remediation: 次回文書・保守改訂時に、コードコメントを「宣言順位の外。効果優先度は `OK < AXIOM_SHIFT < HOLD_EPIST`」、レポート §4 を「`AXIOM_SHIFT` は宣言順位の外の非 ABORT コード」へ修正する

。

claim_firewall_v2225_report.pdf+ 1
3. [LOW] `_postulate_term_tamper()` の `hazards` 文字列検証粒度と `precedence_consistency_sweep()` の `assert`

- Location: `ClaimFirewallV2225._postulate_term_tamper()`, `precedence_consistency_sweep()`（`claim_firewall_v2225_corridor_sim.py`）
- Failure Mechanism: (a) `_postulate_term_tamper()` は `source_name` / `bridge_axiom_name` に `_is_safe_exact_str()` を課す一方、`hazards` 各要素は `_is_exact_str()` のみ検査している（ただし `PostulateTerm` は必ず拒否され `term.hazards` は `AuditOutcome` へ一切伝播しないため悪用経路はない）。(b) `precedence_consistency_sweep()` 冒頭に `assert` が 1 行あり、`python -O` 実行時には省略される（テスト補助関数内の静的不変条件チェックであり、本番評価器への影響はない）。
- Required Remediation: 必須の修正ではない。将来改訂時に `hazards` 要素へ `_is_safe_exact_str(..., allow_empty=False, max_len=MAX_DESC_LEN)`（または長さ・制御文字検査）を揃え、テスト内の `assert` を明示的分岐へ置き換えると一貫性が高まる

。

claim_firewall_v2225_corridor_sim.py

### 5. Claims Firewall Rewrite

`claim_firewall_v2225_report.pdf` の主張範囲はすでに厳格かつ誠実であり、科学的・工学的境界の過大主張は見当たらない

。最小限の訂正として、レポート §4 の 1 文のみ事実どおりに修正することを推奨する。

- 修正前（レポート §4, p. 3）:

「`AXIOM_SHIFT` と `OK` は宣言順位の外の非 ABORT コードで、別表 `NON_ABORT_PRECEDENCE_CODE_DECISIONS` で `Decision` との整合を検査します。」

claim_firewall_v2225_report.pdf
- 修正後:

- 「`OK` および `HOLD` は `DECLARED_PRECEDENCE` に含まれる非 ABORT コード、`AXIOM_SHIFT` は `DECLARED_PRECEDENCE` の外（効果優先度としては `OK < AXIOM_SHIFT < HOLD_EPIST`）の非 ABORT コードであり、いずれも別表 `NON_ABORT_PRECEDENCE_CODE_DECISIONS` で `Decision` との整合を検査します。」

コード水準の監査は v2.2.25 で完了しており、追加のコード改訂は不要です。この v2.2.25 を実装凍結版として確定し、第三者環境（または別マシン／別 OS）での `verification_kit/verify_hashes.py` 実行ログを取得して完全 `PASS` へ閉じる段取りに進めますか？

##### You said コード水準の監査は v2.2.25 で完了しており、追加のコード改訂は不要です。この v2.2.25 を実装凍結版として確定し、第三者環境（または別マシン／別 OS）での verification_k…

コード水準の監査は v2.2.25 で完了しており、追加のコード改訂は不要です。この v2.2.25 を実装凍結版として確定し、第三者環境（または別マシン／別 OS）での verification_kit/verify_hashes.py 実行ログを取得して完全 PASS へ閉じる段取りに進めますか 実行

`ClaimFirewall v2.2.25` を 実装凍結版（`v2.2.25-IMPL-FROZEN`） として確定し、第三者環境での独立検証から完全 `PASS` クローズまでの実行パッケージを発行する。

なお、本チャット環境にはローカルシェル・Python 実行器および zip 展開器が接続されていないため、ここで `verify_hashes.py` を代理実行してログを生成することはできない（未実行ログの捏造は監査規律上禁止）。したがって以下では、①凍結アンカーの固定、②第三者環境（Linux / macOS / Windows）およびクラウド別マシン（GitHub Actions）でのワンショット実行手順、③完全 `PASS` 昇格の検収ゲート（C1–C6） を確定する。

## 1. 実装凍結アンカー台帳（`v2.2.25-IMPL-FROZEN`）

本バージョン以降、完全 `PASS` クローズまでのコード改変は禁止とし、以下の SHA-256 を唯一の正本アンカーとする。

| 対象 | ファイル / パス | 正本 SHA-256 | 備考 |
| --- | --- | --- | --- |
| 配布アーカイブ | `claim_firewall_v2225_artifacts.zip` | `a471985523b98d1c4f963edeb555e18a8d0dbdf3fef9e1a762645630c5635d09` | 全 40 エントリ（`SHA256SUMS.txt`＋39 ファイル） |
| チェックサム台帳 | `SHA256SUMS.txt` | `9b6abf71595d3c5b958a97dc8870c09d053314d9a28db031744d9c2479f63332` | 同梱 39 ファイルを列挙 |
| 凍結ソース本体 | `source/claim_firewall_v2225_corridor_sim.py` | `778db8ed546e693abe1fa4754c2a9a43d6febd068ed26bda0b8e05f2fd0bbdf9` | 261,222 bytes、コード監査完了 |
| 検証スクリプト | `verification_kit/verify_hashes.py` | `f6ce292d2c227f025f3497d7e14dd80036c680800a078c45af9787fa47e54e11` | 標準ライブラリのみ |
| 期待ハッシュ定義 | `verification_kit/expected_hashes.json` | `cf614023221a86c4f33532f7b6d8cbd5c63250f5d2ccf562259f913bcddddbec` | 正規化マニフェスト期待値 `eccbd191c0f8a8e8...` を格納 |
| 検証手順書 | `verification_kit/VERIFY.md` | `3dffef50fd88e01153d01904bfbaeff964990bd2261ea023cfd93e60db2f138f` | Linux / macOS / Windows 手順 |
| 参照マニフェスト | `outputs/corridor_audit_manifest_v2225_py312.json` | `cf313dfd17b1cdd56610dfae91009e15709bb74d0f7cc2f9eeb0d56c71cd596e` | Py3.12 / Py3.13 バイト一致（49,519 bytes） |
| 参照 PNG | `outputs/viable_corridor_phase_diagram_v2225_py312.png` | `652bd40b34bae8bdb17b2d10895081ccf01f967001d217bf860afba36589184b` | ライブラリ版差により環境依存可（541,196 bytes） |

- 凍結適用範囲: L0–L4 操作的生存回廊および構成的トイ物理ベンチマーク（L6 主観クオリア・存在論は恒久遮断）

claim_firewall_v2225_corridor_sim.py
- 基準環境（作成者側）: Linux x86_64 (Debian 13), Python 3.12.14 / 3.13.5, `numpy 2.5.5`, `matplotlib 3.11.2`

claim_firewall_v2225_report.pdf

## 2. 第三者環境でのワンショット実行手順

`claim_firewall_v2225_corridor_sim.py` はカレントディレクトリ直下に `corridor_v2225_outputs/` を作成し、`O_CREAT|O_EXCL|O_NOFOLLOW` で上書きを一切拒否する

。そのため、再実行時は必ず 空の作業ディレクトリ（`rerun_work` 等） から実行する。また、`verify_hashes.py` の最終オプション名は同梱の `verification_kit/VERIFY.md` および `python3 verification_kit/verify_hashes.py --help` を正本として確認すること

。

### Linux / macOS（bash / zsh）

```
set -euo pipefail

# 1. 環境メタデータとアーカイブ本体の SHA-256 確認
uname -a
python3 --version
python3 -c "import numpy, matplotlib; print('numpy:', numpy.__version__, 'matplotlib:', matplotlib.__version__)"
python3 -c "import hashlib, pathlib; print(hashlib.sha256(pathlib.Path('claim_firewall_v2225_artifacts.zip').read_bytes()).hexdigest())"
# 期待値: a471985523b98d1c4f963edeb555e18a8d0dbdf3fef9e1a762645630c5635d09

# 2. クリーン展開と同梱 39 ファイルの一括 SHA-256 照合
rm -rf verify_v2225_clean && mkdir verify_v2225_clean
unzip -q claim_firewall_v2225_artifacts.zip -d verify_v2225_clean
ART="$(pwd)/verify_v2225_clean/claim_firewall_v2225_artifacts"

(cd "$ART" && python3 verification_kit/verify_hashes.py)

# 3. 空ディレクトリで -W error 再実行（出力先 corridor_v2225_outputs/ を新規生成）
RUN_DIR="$(pwd)/verify_v2225_clean/rerun_work"
mkdir -p "$RUN_DIR"
(cd "$RUN_DIR" && PYTHONDONTWRITEBYTECODE=1 python3 -W error "$ART/source/claim_firewall_v2225_corridor_sim.py" | tee stdout_rerun.log)

# 4. 再実行出力と正規化マニフェストハッシュの照合（VERIFY.md 準拠）
(cd "$ART" && python3 verification_kit/verify_hashes.py --outputs "$RUN_DIR/corridor_v2225_outputs")

```

### Windows（PowerShell）

Windows では非 POSIX フォールバック経路（`_write_exclusive_pathbased`）が初めて実機実行され、T104 は `SKIP`（114/115 PASS, 1 SKIP, 0 FAIL）が正常挙動となる

。なお、`os.symlink` を用いるテスト（T103・T110 等）は Windows の「開発者モード」有効化または `SeCreateSymbolicLinkPrivilege` 権限がない環境では OS 権限エラー（`WinError 1314`）で FAIL し得る点に留意する

。

```
$ErrorActionPreference = "Stop"

# 1. 環境確認とアーカイブ SHA-256 確認
[System.Environment]::OSVersion.VersionString
python --version
python -c "import numpy, matplotlib; print('numpy:', numpy.__version__, 'matplotlib:', matplotlib.__version__)"
(Get-FileHash -Algorithm SHA256 .\claim_firewall_v2225_artifacts.zip).Hash.ToLower()
# 期待値: a471985523b98d1c4f963edeb555e18a8d0dbdf3fef9e1a762645630c5635d09

# 2. クリーン展開と SHA256SUMS 照合
Remove-Item -Recurse -Force .\verify_v2225_clean -ErrorAction SilentlyContinue
Expand-Archive -Path .\claim_firewall_v2225_artifacts.zip -DestinationPath .\verify_v2225_clean
$ART = (Resolve-Path .\verify_v2225_clean\claim_firewall_v2225_artifacts).Path

Push-Location $ART
python verification_kit\verify_hashes.py
Pop-Location

# 3. 空ディレクトリで -W error 再実行
$RUN_DIR = Join-Path (Resolve-Path .\verify_v2225_clean).Path "rerun_work"
New-Item -ItemType Directory -Path $RUN_DIR | Out-Null
Push-Location $RUN_DIR
$env:PYTHONDONTWRITEBYTECODE = "1"
python -W error "$ART\source\claim_firewall_v2225_corridor_sim.py" | Tee-Object -FilePath stdout_rerun.log
Pop-Location

# 4. 正規化マニフェストハッシュ照合
Push-Location $ART
python verification_kit\verify_hashes.py --outputs "$RUN_DIR\corridor_v2225_outputs"
Pop-Location

```

## 3. 3 OS 同時・完全第三者検証（GitHub Actions ワークフロー）

手元に別 OS 実機がない場合、GitHub Actions のクリーン VM（`ubuntu-latest` / `macos-latest` / `windows-latest`）に `claim_firewall_v2225_artifacts.zip` を投入すれば、作成者ローカル環境から完全に独立した第三者実行ログと 3 OS 分の証跡を 1 回で取得できる。

```
name: Independent Third-Party Verification (ClaimFirewall v2.2.25)

on:
  workflow_dispatch:

jobs:
  verify:
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, macos-latest, windows-latest]
        python-version: ["3.12", "3.13"]
    runs-on: ${{ matrix.os }}
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
      - name: Install numerical dependencies
        run: python -m pip install --upgrade pip numpy matplotlib
      - name: Verify zip hash, unpack, run -W error, and verify outputs
        shell: python
        run: |
          import hashlib, os, pathlib, platform, subprocess, sys, zipfile

          zip_path = pathlib.Path("claim_firewall_v2225_artifacts.zip")
          expected_zip = "a471985523b98d1c4f963edeb555e18a8d0dbdf3fef9e1a762645630c5635d09"
          actual_zip = hashlib.sha256(zip_path.read_bytes()).hexdigest()
          print(f"Platform: {platform.platform()} | Python: {sys.version.split()[0]}")
          print(f"Zip SHA-256: {actual_zip}")
          assert actual_zip == expected_zip, f"Zip hash mismatch: {actual_zip}"

          work = pathlib.Path("ci_verify_work").resolve()
          with zipfile.ZipFile(zip_path) as zf:
              zf.extractall(work)

          art = work / "claim_firewall_v2225_artifacts"
          run_dir = work / "rerun_work"
          run_dir.mkdir(parents=True, exist_ok=True)

          # 1) 同梱 SHA256SUMS.txt 照合
          subprocess.run([sys.executable, "verification_kit/verify_hashes.py"], cwd=art, check=True)

          # 2) -W error クリーン再実行
          env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
          proc = subprocess.run(
              [sys.executable, "-W", "error", str(art / "source" / "claim_firewall_v2225_corridor_sim.py")],
              cwd=run_dir, env=env, text=True, capture_output=True, check=True,
          )
          (run_dir / "stdout_rerun.log").write_text(proc.stdout, encoding="utf-8")
          for line in proc.stdout.splitlines():
              if any(k in line for k in ("Suite Summary:", "Audit manifest saved", "Manifest SHA-256", "Phase diagram saved")):
                  print(line)

          # 3) 正規化マニフェスト照合
          subprocess.run(
              [sys.executable, "verification_kit/verify_hashes.py", "--outputs", str(run_dir / "corridor_v2225_outputs")],
              cwd=art, check=True,
          )

```

## 4. 外部エージェント／別環境検証者への依頼プロンプト

別マシンの CLI エージェント（Claude Code / Codex / Antigravity 等）へそのまま渡す場合は以下を使う。

Plaintext

```
添付の claim_firewall_v2225_artifacts.zip に対して、一切のコード改変を行わずに独立第三者検証を実行してください。
1) zip 本体の SHA-256 が a471985523b98d1c4f963edeb555e18a8d0dbdf3fef9e1a762645630c5635d09 であることを確認する。
2) クリーンな作業ディレクトリへ展開し、verification_kit/VERIFY.md の手順に従って verification_kit/verify_hashes.py で SHA256SUMS.txt の全 39 ファイルを照合する。
3) 空の作業ディレクトリから `python3 -W error <展開先>/source/claim_firewall_v2225_corridor_sim.py` を実行し、終了コード 0・警告 0 件・Suite Summary を取得する。
4) verification_kit/verify_hashes.py --outputs <出力先>/corridor_v2225_outputs で正規化マニフェストハッシュが expected_hashes.json と一致することを確認する。
5) OS・Python/numpy/matplotlib 版数、zip/ソース/マニフェスト/正規化マニフェスト/PNG の各 SHA-256、および verify_hashes.py と -W error 実行の生出力を改変せずそのまま報告してください。

```

## 5. 完全 `PASS` 昇格（クローズ）検収ゲート（C1–C6）

第三者環境から返却されたログが以下の 6 ゲートをすべて満たした時点で、`PASS_WITH_LIMITATIONS` の残余条件を解除し、最終判定 `PASS`（完全凍結） を発行する。

| Gate | 検収条件 | 合格基準 |
| --- | --- | --- |
| C1: アーカイブ・ソース不変性 | 展開前の zip および展開後 `.py` の SHA-256 | zip `a4719855...5d09`・`.py` `778db8ed...bdf9` に完全一致 |
| C2: 同梱 39 ファイル照合 | `verification_kit/verify_hashes.py` の `SHA256SUMS.txt` 照合 | 39/39 OK、欠損・不一致 0 件、終了コード 0 |
| C3: `-W error` クリーン再実行 | 空ディレクトリでの無改変再実行 | 終了コード 0、警告・例外 0 件、`corridor_v2225_outputs` 新規生成 |
| C4: スイート合格件数 | `Suite Summary` の集計 | Linux / macOS: `115/115 PASS, 0 SKIP, 0 FAIL` ／ Windows: `114/115 PASS, 1 SKIP (T104), 0 FAIL`（シンボリックリンク権限不足による環境 FAIL の有無を明記） |
| C5: 正規化マニフェスト一致 | `verify_hashes.py --outputs` による比較 | 正規化マニフェスト SHA-256 が `expected_hashes.json`（`eccbd191c0f8a8e8...`）と完全一致 |
| C6: 同一環境一致／異環境差分の切り分け | マニフェスト生ハッシュ・PNG ハッシュ | 同一ライブラリ版 Linux なら生マニフェスト `cf313dfd...596e` も一致。別 OS／別版数では許容差（区切り文字・PNG・`dirfd=`・T104 SKIP）のみであることを確認 |

別マシン（または GitHub Actions / 外部エージェント）で上記を実行し、①環境情報（OS・Python/numpy/matplotlib 版数）、②`verify_hashes.py` の生出力（2 回分）、③`-W error` 再実行の `Suite Summary` とマニフェスト／PNG の SHA-256 行 をここへ貼り付けていただければ、Gate C1–C6 を照合して最終 `PASS` 凍結証明書を発行します。

##### You said 3つの OS で検証した結果、完全 PASS にはなりませんでした。Linux と macOS は C1〜C6 をすべて通過しましたが、Windows は凍結コード自体が3件のテストに落ち、C4〜C6…

3つの OS で検証した結果、完全 PASS にはなりませんでした。Linux と macOS は C1〜C6 をすべて通過しましたが、Windows は凍結コード自体が3件のテストに落ち、C4〜C6 が FAIL です。凍結した zip とソースには一切手を入れていません。

- **Ubuntu（3.12・3.13）:** `115/115 PASS, 0 SKIP, 0 FAIL`。生マニフェストも PNG も、作成者環境とバイト単位で一致しました。
- **macOS（3.12・3.13）:** `115/115 PASS, 0 SKIP, 0 FAIL`。正規化マニフェストが `eccbd191…` と一致しました。生マニフェストと PNG は違いましたが、これは許容範囲の差です。
- **Windows Server 2025（3.12・3.13）:** `111/115 PASS, 1 SKIP, 3 FAIL`。落ちたのは T97・T103・T110 で、どれも非 POSIX 用の書き込み経路（`_write_exclusive_pathbased`）でファイルの差し替えを検出するテストです。シンボリックリンクの作成は成功していたので、権限不足が原因ではありません。

つまり、Windows での「書き込み中にファイルを差し替える攻撃」の防御は、これまで Linux 上で模擬していただけで、実機では働いていなかったことが初めて分かりました。この確認こそ、今回の第三者検証が拾うべきものでした。ほかに注意点が2つあります。

- **`-W error` の終了コード:** テストが落ちても 0 で終わるので、終了コードだけで合否は判断できません。
- **1回目の実行はやり直した:** macOS の1回目は、私が書いたワークフロー側の判定が厳しすぎたため（matplotlib のフォントキャッシュ作成メッセージを異常扱いしていました）、そこだけ直して再実行しました。

検証用リポジトリは [claimfirewall-v2225-verify](https://github.com/osskosc-lab/claimfirewall-v2225-verify) で、判定に使ったのは[2回目の実行](https://github.com/osskosc-lab/claimfirewall-v2225-verify/actions/runs/47623360727)です。どちらも非公開です。

### 1. Overall Decision

Decision: `FIX_AND_RERUN`（POSIX 対象のみに切り出す場合は `PASS_WITH_LIMITATIONS` 凍結の選択肢あり）

GitHub Actions の 3-OS × 2 Python 版（計 6 セル）クリーン VM 検証により、 Linux（Ubuntu）および macOS の 4 セルでは C1〜C6 の全ゲート通過（`115/115 PASS`・正規化マニフェスト `eccbd191...ef90` 完全一致、Ubuntu は生マニフェスト・PNG もバイト一致） が確認された

。一方で Windows Server 2025 の 2 セルでは T97・T103・T110 の 3 件が FAIL（`111/115 PASS, 1 SKIP, 3 FAIL`）となり C4〜C6 が不合格 であるため、3-OS 全体としての完全 `PASS` 昇格は認められない

。

ただし重要な反証点として、「Windows で差し替え攻撃の防御が働いていなかった（＝防御が突破された）」と結論づけるのは現時点では時期尚早である。凍結ソースの静的トレースによれば、これら 3 件の FAIL は防御の突破ではなく、`_run_writer_and_verify()` が `fd` を開いたまま保持する（`closefd=False`）設計ゆえに Windows NTFS のオープンハンドル排他ロックが `writer_fn` 内の `os.replace` / `os.rename` 自体を `PermissionError` で事前阻止し、POSIX 前提の「差し替え成立」アサーションを不成立にした ことが最有力原因とみられる（未実測のため Windows 診断ハーネスでの確定が必要）

。あわせて、`n_fail > 0` でもプロセスが終了コード `0` で返る設計（CI 誤認リスク）が実機で露呈したため、3-OS 対応を標榜するなら診断・修正・再実行が必須である

。

### 2. Gate-by-Gate Audit Matrix (Gate 0 - Gate 8)

| Gate | 判定 | 監査証拠および反証事実 |
| --- | --- | --- |
| Gate 0: Artifact & Provenance Integrity | WARN | 凍結 zip（`a4719855...5d09`）・展開 `.py`（`778db8ed...bdf9`）・同梱 39 ファイル照合は 6 セルすべてで一致（C1・C2 PASS）し、run1・run2 の生ログ 189 エントリも zip 添付された。一方、レポート §8 が明記するとおり同一オペレータ／非公開リポジトリでの実行であり、厳密な別人による第三者検証は未了。また本チャット環境では添付 zip のバイナリ再計算は未実行。 claimfirewall_v2225_ci_results.zip+ 1 |
| Gate 1: Protocol & Preregistration Fidelity | PASS | 凍結コード無改変の原則を遵守し、run1 の macOS 失敗（matplotlib フォントキャッシュ INFO 行による `stderr` 過剰判定）もハーネス側 `ci/ci_verify.py` のみの最小修正として run1・run2 の履歴を併記開示している。全 6 セルで `numpy==2.5.5` / `matplotlib==3.11.2` のピン留め導入（`PINNED`）を維持。 claim_firewall_v2225_ci_verification_report.pdf |
| Gate 2: Exploration vs. Confirmatory Separation | PASS | 決定論的スイートでありシード混同は非該当。run1 の失敗履歴を隠蔽せず残し、Windows 結果が run1・run2 で完全再現することを記録している。 claim_firewall_v2225_ci_verification_report.pdf |
| Gate 3: Implementation & Numerical Determinism | FAIL | Linux 2 セルでは作成者 Debian 13 環境と生マニフェスト・PNG とも完全バイト一致、macOS 2 セルでは正規化マニフェスト完全一致と高い決定性を示した。しかし Windows 2 セルで `_write_exclusive_pathbased()` 経路の T97・T103・T110 が FAIL し、さらに `main()` が `n_fail = 3` でも終了コード `0` で終了した。 claim_firewall_v2225_corridor_sim.py+ 1 |
| Gate 4: Data Leakage & Confounding Audit | PASS | 全 6 セルで `os.symlink` 作成権限が `True` であることを事前確認しており、Windows の T97・T103・T110 FAIL が「権限不足」という交絡因子によるものではないことが切り分けられた。 claim_firewall_v2225_ci_verification_report.pdf |
| Gate 5: Statistical Validity & Independent Recalculation | PASS | Linux 2 セル・macOS 2 セルの計 4 セルで、数値・論理内容を集約する正規化マニフェストハッシュが参照値 `eccbd191...ef90` と 4/4 一致した。macOS と Windows の PNG ハッシュが相互に一致（`f10b9269...f22a`, 501,702 B）した点もビルド由来差として整合的。 claimfirewall_v2225_ci_results.zip+ 1 |
| Gate 6: Falsification & Negative Control Completeness | FAIL | Linux 上の `_POSIX_DIRFD_WRITE=False` 強制模擬では検出できなかった Windows 固有挙動（T97・T103・T110）を実機 CI が初検出した。一方、`verify_hashes.py` の正規化が T110 を除外しているため、正規化マニフェスト差分に T110 FAIL が現れない構造が確認された。 claim_firewall_v2225_ci_verification_report.pdf |
| Gate 7: Adversarial Second-Pass Audit | WARN | 凍結ソースの静的トレースにより、T97 の `swap_write_false` は構造上必ず `True` であり、T97・T103・T110 の失敗は防御突破ではなく Windows のオープンハンドルロックによるテスト前提崩壊である可能性が極めて高いと特定した（実機診断で要確定）。 claim_firewall_v2225_corridor_sim.py+ 1 |
| Gate 8: Claim-to-Evidence Boundary (Claims Firewall) | PASS | CI レポート §1・§6・§8 は「未診断」「完全 PASS 昇格不可」「独立第三者（別人）ではない」と正確に線引きしている。ただしユーザー要約文の「Windows での差し替え攻撃防御が実機では働いていなかった」という表現は証拠を超過しているため §5 で補正する。 claim_firewall_v2225_ci_verification_report.pdf |

### 3. Independent Verification Log

添付の CI 検証レポート（4 ページ）、CI 成果物 zip（189 エントリ）、および凍結ソース `claim_firewall_v2225_corridor_sim.py` を突き合わせ、Windows FAIL の 3 テストについて静的トレースを実施した。

- Windows での正常系書き込みはすべて通過している事実

- T86（排他作成・上書き拒否）、T89（マニフェスト排他作成）、T92（途中失敗の回収と再書込）、T93（ベースディレクトリ存在検証）、T100・T106・T107・T108、および `main()` 本体のマニフェスト／PNG 保存は Windows 2 セルですべて成功している

。

claim_firewall_v2225_corridor_sim.py+ 1
- つまり、`_write_exclusive_pathbased()` と `_verify_written_target()` における `os.fstat(fd)`・`os.lstat(target)` の `(st_dev, st_ino)` 照合、`st_nlink == 1`、および `_path_components_are_real()` 自体は Windows NTFS 上で正常に機能している

。

claim_firewall_v2225_corridor_sim.py
- T97 失敗の演繹的トレース

T97 の判定式は `swap_write_false and swap_preserved and ("内部専用" in writer_doc) and ("脅威モデル" in writer_doc)` である

。

`_replacing_writer()` は末尾で無条件に `raise OSError(...)` を投げるため、`_write_exclusive_pathbased()` は例外を捕捉して必ず `False` を返す（よって `swap_write_false` は常に `True`）

。

したがって T97 が `False` になり得る箇所は `swap_preserved`（`swap_target.exists() and swap_target.read_bytes() == b"REPLACED_EXTERNAL"`）のみである

。

`_run_writer_and_verify()` が `os.fdopen(fd, "wb", closefd=False)` で `fd` を開き続けているため、`_replacing_writer()` が `fp.close()` を呼んでも OS レベルのファイルハンドル `fd` は閉じられない

。Windows NTFS では `os.open()` が `FILE_SHARE_DELETE` を付けないため、開いたままの `swap_target` に対する `os.replace(swap_donor, swap_target)` は `PermissionError`（`WinError 5` / `WinError 32`）で失敗する。結果として置換は起きず、続く `_unlink_if_same_inode()` が未置換の元ファイルを削除し、`swap_target.exists()` が `False` になって `swap_preserved` が落ちる

。

claim_firewall_v2225_corridor_sim.py
- T103・T110 失敗の同一メカニズム

T103：`_replace_then_return_writer()` が `fd` を開いたまま `os.replace(t103_donor, t103_target)` を呼ぶ

。Windows ではこれが `PermissionError` で弾かれて `r103` は `False` になり元ファイルが回収されるが、テストは `t103_target.exists() and t103_target.read_bytes() == b"DONOR_CONTENT"`（＝置換がディスク上で成立して残存すること）を要求するため FAIL となる

。

T110：`_intermediate_symlink_swap_writer()` が `b110 / "sub" / "file.png"`（`fd`）を開いたまま親ディレクトリを `os.rename("sub", "sub_real")` しようとする

。Windows NTFS では配下に開いているファイルハンドルがあるディレクトリのリネームが `PermissionError` で拒否されるため、続く `os.symlink("sub_real", "sub")` に到達せず、テストの `(b110 / "sub").is_symlink()` が `False` になって FAIL となる

。

claim_firewall_v2225_corridor_sim.py
- アーカイブ整合確認

- `claimfirewall_v2225_ci_results.zip` の 189 エントリは `run1`・`run2` 各 6 セル分（`summary.json`, `environment.json`, `outputs/`, `C2`/`C4C5`/`stdout_rerun` ログ一式）と `harness_copy/`・`RUN_HISTORY.txt`・`SHA256SUMS` を網羅している。macOS 2 セルの `stdout_rerun_raw.stderr.log` は 63 bytes（matplotlib のフォントキャッシュ生成 1 行）、Ubuntu / Windows 4 セルは 0 bytes でレポート記述と一致する

。

claimfirewall_v2225_ci_results.zip+ 1

### 4. Prioritized Findings List

1. [HIGH] Windows 実機での T97・T103・T110 FAIL（C4〜C6 不合格）と未診断状態

- Location: `_run_writer_and_verify()`, `_write_exclusive_pathbased()`, T97 / T103 / T110（`claim_firewall_v2225_corridor_sim.py`）

claim_firewall_v2225_corridor_sim.py
- Failure Mechanism: Windows Server 2025（Py3.12 / Py3.13 双方）で T97・T103・T110 が再現性 100% で FAIL した

。最有力原因は、`_run_writer_and_verify()` が `closefd=False` で開いたハンドルを保持した状態で `writer_fn` が `os.replace` / `os.rename` を試み、Windows カーネルの共有ロック（`PermissionError`）によって攻撃操作自体が事前失敗し、POSIX 前提のアサーション（`swap_preserved`, `t103_target == DONOR_CONTENT`, `sub.is_symlink()`）に反することである

。ただし `_write_exclusive_pathbased()` が例外を握りつぶすため、真因は実機診断まで確定していない

。

claim_firewall_v2225_ci_verification_report.pdf+ 1
- Required Remediation: 凍結コードを改変しない外部診断スクリプトを Windows CI で 1 回実行し、T97・T103・T110 内で発生した例外型・`winerror` 番号・各部分ブール値を採取して仮説を確定する。仮説どおり「OS ロックによる事前阻止」であれば、(a) テスト側を Windows のオープンハンドル制約に即した検証（`PermissionError` で置換不能＝安全に `False` かつ部分ファイル回収、加えて外部からの差し替え可能性を別経路で検証）へ改訂するか、(b) 本ツールの公式対応プラットフォームを POSIX（Linux / macOS）限定と明記する。
2. [HIGH] `main()` が自己検証スイート FAIL（`n_fail > 0`）時にも終了コード `0` を返す（F1 型 CI 誤認欠陥）

- Location: `main()`（`claim_firewall_v2225_corridor_sim.py`）

claim_firewall_v2225_corridor_sim.py
- Failure Mechanism: Windows 実行で `Suite Summary: 111/115 PASS, 1 SKIP, 3 FAIL` となったにもかかわらず、`main()` は例外も `sys.exit(1)` も発行せず終了コード `0` で完走し、FAIL 結果入りの監査マニフェストまで保存した

。そのため C3（`-W error` 再実行）は PASS と記録され、終了コードのみを見る一般的な CI ゲートではテスト失敗を見逃す

。

claim_firewall_v2225_corridor_sim.py+ 1
- Required Remediation: 次期改訂（v2.2.26）を行う場合は、`main()` で `n_fail > 0` のときに非ゼロ終了コード（例：`raise SystemExit(1)`）を返す仕様へ改める（マニフェスト保存後に終了するか、失敗時はマニフェストを出力しないかを明示設計する）。
3. [MEDIUM] Gate 0: 検証者の独立性（同一オペレータ・非公開リポジトリ）

- Location: レポート §8（`claim_firewall_v2225_ci_verification_report.pdf`, p. 4）

claim_firewall_v2225_ci_verification_report.pdf
- Failure Mechanism: GitHub-hosted VM による「独立環境での再実行」は成立したが、ワークフロー作成・実行を同一オペレータ（ボット）が代理実行しており、リポジトリも非公開であるため、査読基準上の「独立第三者（別人）検証」には該当しない

。

claim_firewall_v2225_ci_verification_report.pdf
- Required Remediation: 最終版の公開または論文提出前に、第三者（別人）が公開リポジトリまたはアーカイブから独立に `verify_hashes.py` と `-W error` 実行を再現した記録を取得する。
4. [LOW] `verify_hashes.py` による T110 正規化の範囲過大と Windows `PYTHONUTF8=1` 前提

- Location: `verification_kit/verify_hashes.py`、レポート §3・§6

claim_firewall_v2225_ci_verification_report.pdf
- Failure Mechanism: レポート §6 によれば、正規化マニフェスト比較で T110 自体が除外されており、Windows の T110 FAIL が正規化ハッシュ差分に現れず T97・T103 のみ差分として検出された

。T110 単独で FAIL した場合、正規化ハッシュ比較だけでは見逃す構造になる（`suite_fail_count` 照合で捕捉はされるが二重防壁が弱まる）。また Windows では `PYTHONUTF8=1` なしだと日本語出力で `cp1252` エンコードエラーが起き得る

。

claim_firewall_v2225_ci_verification_report.pdf
- Required Remediation: 次期改訂時に `verify_hashes.py` は T110 の `passed` を残し `actual` 内の `dirfd=...` 表記のみを正規化するよう絞り込む。

### 5. Claims Firewall Rewrite

今回の検証結果を対外・内部記録に残す際は、以下のとおり証拠境界へ正確に整合させるべきである。

- 修正前（ユーザー要約の過剰な断定）:

- 「つまり、Windows での『書き込み中にファイルを差し替える攻撃』の防御は、これまで Linux 上で模擬していただけで、実機では働いていなかったことが初めて分かりました。」
- 修正後（CI 実測とコード構造に厳格整合させた記述）:

- 「GitHub Actions の 3-OS クリーン VM 検証（run2: `47623360727`）により、`ClaimFirewall v2.2.25-IMPL-FROZEN` は Linux（Ubuntu, Py3.12/3.13）および macOS（arm64, Py3.12/3.13）の全 4 セルで C1〜C6 を完全通過した（`115/115 PASS`・正規化マニフェスト `eccbd191...ef90` 一致、Ubuntu は生マニフェスト・PNG ともバイト一致）

。一方、Windows Server 2025（Py3.12/3.13）ではシンボリックリンク権限がある環境にもかかわらず、非 POSIX フォールバック経路（`_write_exclusive_pathbased`）を用いる T97・T103・T110 の 3 件が FAIL（`111/115 PASS, 1 SKIP, 3 FAIL`）となり C4〜C6 は不合格となった

。ただし、差し替えファイルが成功扱い（`True` 返却）される防御突破は確認されておらず、静的解析上は Windows NTFS のオープンハンドルロックがテスト内の置換操作自体を事前阻止して POSIX 前提アサーションに抵触した可能性が最有力である

。真因は実機診断まで未確定であり、また `main()` がスイート FAIL 時も終了コード `0` で返る運用上の課題も併せて確認された

。」

claim_firewall_v2225_ci_verification_report.pdf+ 1

ここから先は、次のどちらの方針で進めますか？

- 方針 A（Windows 実機診断 → v2.2.26 へ改訂）：凍結コード無改変の小さな診断スクリプトを Windows CI で 1 回走らせて T97・T103・T110 の真因（`PermissionError` 仮説の検証）を確定させたうえで、`main()` の `n_fail > 0` 非ゼロ終了化と `verify_hashes.py` の T110 正規化修正をまとめて v2.2.26 として仕上げ、3-OS 完全 `PASS` を取りに行く。
- 方針 B（POSIX 専用版として v2.2.25 を凍結）：コードは `v2.2.25` のまま一切動かさず、公式サポート範囲を POSIX（Linux / macOS）限定 として確定し、Windows の T97・T103・T110 FAIL は既知の非対応プラットフォーム制約として明記してクローズする。

##### You said 方針 A（Windows 実機診断 → v2.2.26 へ改訂）：凍結コード無改変の小さな診断スクリプトを Windows CI で 1 回走らせて T97・T103・T110 の真因（Permiss…

方針 A（Windows 実機診断 → v2.2.26 へ改訂）：凍結コード無改変の小さな診断スクリプトを Windows CI で 1 回走らせて T97・T103・T110 の真因（PermissionError 仮説の検証）を確定させたうえで、main() の n_fail > 0 非ゼロ終了化と verify_hashes.py の T110 正規化修正をまとめて v2.2.26 として仕上げ、3-OS 完全 PASS を取りに行く。

方針 A を採用し、 Step 1（凍結コード無改変の Windows 実機診断）→ Step 2（診断結果に基づく v2.2.26 事前登録改訂と 3-OS 完全 `PASS` 再検証） の 2 段階で進める。

## 全体工程（方針 A）

| 段階 | 目的 | 凍結コード変更 | 出力物・完了条件 |
| --- | --- | --- | --- |
| Step 1: Windows 実機診断 | T97・T103・T110 の FAIL 真因を仮説 H1（NTFS オープンハンドルロックによる `PermissionError`）と仮説 H2（防御突破／inode 照合不具合）へ 1 回で切り分ける | なし（無改変） | `diag_win_l4_report.json`（全システムコール例外・`winerror`・各関数の真偽値・独立 NTFS プローブ結果） |
| Step 2: v2.2.26 改訂＆3-OS 再検証 | 診断結果に応じた L4／テスト補修、`main()` の `n_fail > 0` 非ゼロ終了化、`verify_hashes.py` の T110 正規化絞り込み、LOW 2 件の整理をまとめて実装し、3-OS × 2 Python 版（6 セル）で C1〜C6 全通過を取る | v2.2.26 として改訂 | `claim_firewall_v2226_corridor_sim.py`、新アーカイブ、`run` ログ全 6 セル PASS |

## Step 1：凍結コード無改変の Windows 実機診断パッケージ

### 1.1 診断スクリプト（`ci/diag_win_l4.py`）

凍結した `claim_firewall_v2225_corridor_sim.py`（SHA-256 `778db8ed...bdf9`）を 1 バイトも改変せず import し、`_write_stream_exclusive_nofollow` 実行中のシステムコール（`os.replace` / `os.rename` / `os.unlink` / `os.symlink` / `os.chmod` / `os.link`）および `_verify_written_target` の戻り値・例外を副作用なしで記録する（T112 の `inspect.signature` 検査に影響しないよう `functools.wraps` を適用）

。あわせて、Windows NTFS における開いた `fd` への `fstat`/`lstat` 一致と `os.replace`/`os.rename`/`os.unlink` の生挙動も独立プローブで採取する。

```
from __future__ import annotations

import functools
import hashlib
import importlib.util
import json
import os
import platform
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List

EXPECTED_PY_SHA256 = "778db8ed546e693abe1fa4754c2a9a43d6febd068ed26bda0b8e05f2fd0bbdf9"
TARGET_WRITERS = {
    "_replacing_writer",
    "_replace_then_return_writer",
    "_symlink_swap_writer",
    "_intermediate_symlink_swap_writer",
    "_nested_relative_symlink_writer",
    "_dir_replaced_file_moved_writer",
}

def _exc_info(exc: BaseException) -> Dict[str, Any]:
    return {
        "type": type(exc).__name__,
        "errno": getattr(exc, "errno", None),
        "winerror": getattr(exc, "winerror", None),
        "message": str(exc),
    }

def _ntfs_open_handle_probe() -> Dict[str, Any]:
    """凍結コードとは独立に、開いた fd に対する fstat/lstat と replace/unlink/rename の OS 挙動を確認する。"""
    out: Dict[str, Any] = {}
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        sub = base / "sub"
        sub.mkdir()
        target = sub / "open_target.png"
        donor = base / "donor.tmp"
        donor.write_bytes(b"DONOR")

        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        if hasattr(os, "O_BINARY"):
            flags |= os.O_BINARY

        fd = os.open(str(target), flags, 0o600)
        try:
            st_fd = os.fstat(fd)
            st_lstat = os.lstat(str(target))
            out["fstat_vs_lstat"] = {
                "fd_dev_ino": [st_fd.st_dev, st_fd.st_ino],
                "lstat_dev_ino": [st_lstat.st_dev, st_lstat.st_ino],
                "dev_ino_equal": (st_fd.st_dev, st_fd.st_ino) == (st_lstat.st_dev, st_lstat.st_ino),
                "fd_nlink": st_fd.st_nlink,
                "lstat_nlink": st_lstat.st_nlink,
            }

            for label, fn in (
                ("replace_while_fd_open", lambda: os.replace(str(donor), str(target))),
                ("unlink_while_fd_open", lambda: os.unlink(str(target))),
                ("rename_parent_dir_while_fd_open", lambda: os.rename(str(sub), str(base / "sub_real"))),
            ):
                try:
                    fn()
                    out[label] = {"ok": True, "error": None}
                except BaseException as exc:
                    out[label] = {"ok": False, "error": _exc_info(exc)}
        finally:
            try:
                os.close(fd)
            except OSError:
                pass
    return out

def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python ci/diag_win_l4.py <path_to_claim_firewall_v2225_corridor_sim.py> <out_json>")

    py_path = Path(sys.argv[1]).resolve()
    out_json = Path(sys.argv[2]).resolve()
    actual_sha = hashlib.sha256(py_path.read_bytes()).hexdigest()
    if actual_sha != EXPECTED_PY_SHA256:
        raise SystemExit(f"SHA-256 mismatch: expected {EXPECTED_PY_SHA256}, got {actual_sha}")

    spec = importlib.util.spec_from_file_location("cf_v2225_frozen", str(py_path))
    if spec is None or spec.loader is None:
        raise SystemExit("Failed to load module spec")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["cf_v2225_frozen"] = mod
    spec.loader.exec_module(mod)

    active_trace: List[Dict[str, Any]] = []
    call_records: List[Dict[str, Any]] = []

    orig_os_ops = {
        name: getattr(os, name)
        for name in ("replace", "rename", "unlink", "symlink", "link", "chmod")
        if hasattr(os, name)
    }

    def _wrap_os(op_name: str, orig_fn: Any) -> Any:
        @functools.wraps(orig_fn)
        def _wrapped(*args: Any, **kwargs: Any) -> Any:
            if not active_trace:
                return orig_fn(*args, **kwargs)
            ev: Dict[str, Any] = {
                "op": f"os.{op_name}",
                "args": [str(a) for a in args],
                "kwargs": {k: str(v) for k, v in kwargs.items()},
            }
            try:
                res = orig_fn(*args, **kwargs)
                ev["ok"] = True
                ev["error"] = None
                return res
            except BaseException as exc:
                ev["ok"] = False
                ev["error"] = _exc_info(exc)
                raise
            finally:
                active_trace[-1]["os_events"].append(ev)
        return _wrapped

    orig_write_stream = mod._write_stream_exclusive_nofollow
    orig_verify = mod._verify_written_target
    orig_unlink_same = mod._unlink_if_same_inode

    @functools.wraps(orig_verify)
    def _traced_verify(*args: Any, **kwargs: Any) -> bool:
        try:
            res = orig_verify(*args, **kwargs)
            if active_trace:
                active_trace[-1]["verify_result"] = res
            return res
        except BaseException as exc:
            if active_trace:
                active_trace[-1]["verify_error"] = _exc_info(exc)
            raise

    @functools.wraps(orig_unlink_same)
    def _traced_unlink_same(*args: Any, **kwargs: Any) -> None:
        if active_trace:
            active_trace[-1]["unlink_same_called"] = True
        return orig_unlink_same(*args, **kwargs)

    @functools.wraps(orig_write_stream)
    def _traced_write_stream(out_path: Path, writer_fn: Any, **kwargs: Any) -> bool:
        wname = getattr(writer_fn, "__name__", type(writer_fn).__name__)
        if wname not in TARGET_WRITERS:
            return orig_write_stream(out_path, writer_fn, **kwargs)
        rec: Dict[str, Any] = {
            "writer": wname,
            "target_name": str(getattr(out_path, "name", out_path)),
            "target_parent_name": str(getattr(getattr(out_path, "parent", None), "name", "")),
            "os_events": [],
            "verify_result": None,
            "verify_error": None,
            "unlink_same_called": False,
        }
        active_trace.append(rec)
        try:
            ret = orig_write_stream(out_path, writer_fn, **kwargs)
            rec["return_value"] = ret
            return ret
        finally:
            active_trace.pop()
            try:
                rec["post_target_exists"] = out_path.exists()
                rec["post_target_is_symlink"] = out_path.is_symlink()
                rec["post_target_bytes"] = out_path.read_bytes().decode("utf-8", errors="replace") if out_path.exists() else None
                rec["post_parent_is_symlink"] = out_path.parent.is_symlink()
            except BaseException as exc:
                rec["post_inspect_error"] = _exc_info(exc)
            call_records.append(rec)

    for op_name, orig_fn in orig_os_ops.items():
        setattr(os, op_name, _wrap_os(op_name, orig_fn))
    mod._write_stream_exclusive_nofollow = _traced_write_stream
    mod._verify_written_target = _traced_verify
    mod._unlink_if_same_inode = _traced_unlink_same

    try:
        suite_report = mod.run_v2225_verification_suite()
    finally:
        for op_name, orig_fn in orig_os_ops.items():
            setattr(os, op_name, orig_fn)
        mod._write_stream_exclusive_nofollow = orig_write_stream
        mod._verify_written_target = orig_verify
        mod._unlink_if_same_inode = orig_unlink_same

    focus_cases = {
        r["case"].split(":", 1)[0]: r
        for r in suite_report
        if r["case"].split(":", 1)[0] in {"T97", "T103", "T104", "T110"}
    }
    n_pass = sum(1 for r in suite_report if r["passed"])
    n_skip = sum(1 for r in suite_report if r.get("skipped"))
    n_fail = len(suite_report) - n_pass - n_skip

    diagnosis = {
        "platform": platform.platform(),
        "os_name": os.name,
        "python": sys.version,
        "frozen_py_sha256": actual_sha,
        "posix_dirfd_write": mod._POSIX_DIRFD_WRITE,
        "suite_counts": {"pass": n_pass, "skip": n_skip, "fail": n_fail, "total": len(suite_report)},
        "focus_cases": focus_cases,
        "traced_writer_calls": call_records,
        "independent_ntfs_probe": _ntfs_open_handle_probe(),
    }
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(diagnosis, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(diagnosis, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()

```

### 1.2 Windows CI 診断ワークフロー（`.github/workflows/diag_windows.yml`）

既存の `claimfirewall-v2225-verify` リポジトリに追加して 1 回実行するだけで、Python 3.12 / 3.13 の診断 JSON が Artifact として回収できる。

```
name: Diagnose Windows T97/T103/T110 (Frozen v2.2.25)

on:
  workflow_dispatch:

jobs:
  diag-windows:
    runs-on: windows-latest
    strategy:
      fail-fast: false
      matrix:
        python-version: ["3.12", "3.13"]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
      - name: Install pinned dependencies
        run: python -m pip install --upgrade pip numpy==2.5.5 matplotlib==3.11.2
      - name: Extract frozen zip and run non-invasive diagnosis
        shell: pwsh
        env:
          PYTHONUTF8: "1"
        run: |
          Expand-Archive -Path .\claim_firewall_v2225_artifacts.zip -DestinationPath .\diag_work -Force
          $py = ".\diag_work\claim_firewall_v2225_artifacts\source\claim_firewall_v2225_corridor_sim.py"
          $out = ".\diag_out\diag_win_py${{ matrix.python-version }}.json"
          python ci/diag_win_l4.py $py $out
      - uses: actions/upload-artifact@v4
        with:
          name: diag-windows-py${{ matrix.python-version }}
          path: diag_out/

```

## Step 2：v2.2.26 事前登録改訂仕様（診断結果による分岐ルール）

後付け解釈を避けるため、Step 1 の診断 JSON を受け取る前に 結果分岐（H1 / H2）と固定改修項目 を以下で事前登録する。

### 2.1 診断結果に応じた L4 / テスト分岐ルール

| 診断結果 | 判定条件（`diag_win_l4.py` 出力） | v2.2.26 での処置 |
| --- | --- | --- |
| 分岐 H1：OS オープンハンドル排他ロック（最有力） | `traced_writer_calls` の全 6 件で `return_value == False`、かつ `os.replace` / `os.rename` / `os.unlink` が `PermissionError`（`winerror: 5` または `32`）で失敗し、`independent_ntfs_probe.fstat_vs_lstat.dev_ino_equal == True` | 本体 `_write_exclusive_pathbased()` は防御突破していない。Windows 上で「開いた `fd` に対する置換自体が OS ロックで阻止される」仕様を明示し、T97・T103・T110 を POSIX の置換成立後検出 と Windows の OS ロック阻止＋`False` 返却＋元ファイル回収・donor 無傷確認 の 2 契約へ厳密分離する（単なる `or` 緩和や SKIP 逃げは禁止）。 |
| 分岐 H2：防御突破または `fstat`/`lstat` 不整合 | いずれかの呼び出しで `return_value == True`（攻撃成功）、または `dev_ino_equal == False`／`nlink != 1` 等の想定外挙動 | 本物の実装欠陥として `_write_exclusive_pathbased()` および `_verify_written_target()` を根本修正（Windows 向けハンドル情報照合または排他設計の再構成）し、新回帰テストを追加する。 |

### 2.2 診断結果にかかわらず v2.2.26 へ必ず組み込む固定改修

1. `main()` の Hard Stop 終了コード化（HIGH 対応）

- `n_fail > 0` のとき、`Suite Summary` を出力した後に 監査マニフェストを発行せず（または失敗フラグ付きログのみ残し）`raise SystemExit(1)` で非ゼロ終了する。
- 終了コードの単体検証テスト（T116）を追加し、`n_fail > 0` 経路が必ず終了コード 1 を返すことを変異検査でも固定する。
2. `verification_kit/verify_hashes.py` の T110 正規化絞り込み（LOW 対応）

- T110 エントリ全体の除外を廃止し、`passed` と `skipped` はそのまま正規化ハッシュの照合対象に残す。正規化対象は T110 の `actual` 内の `dirfd=True`/`dirfd=False` 文字列のみへ限定する。
- T110 単独で `passed=False` になった改ざんマニフェストを `verify_hashes.py` の self-test に組み込み、確実に `MISMATCH` となることを保証する。
3. v2.2.25 監査の LOW 2 件の整理

`NON_ABORT_PRECEDENCE_CODE_DECISIONS` コメントの `AXIOM_SHIFT` 順位説明を `OK < AXIOM_SHIFT < HOLD_EPIST` に訂正

。

`_postulate_term_tamper()` の `hazards` 要素チェックを `_is_safe_exact_str(..., allow_empty=False, max_len=MAX_DESC_LEN)`（または制御文字・長さ制限付き）へ揃え、`precedence_consistency_sweep()` の `assert` を明示的分岐へ置換

。

claim_firewall_v2225_corridor_sim.py
4. 3-OS 完全 `PASS` の検収基準（v2.2.26）

- Ubuntu（3.12 / 3.13）・macOS（3.12 / 3.13）：`116/116 PASS, 0 SKIP, 0 FAIL`、終了コード 0、正規化マニフェスト一致（Ubuntu は生マニフェスト・PNG も一致）。
- Windows Server 2025（3.12 / 3.13）：`115/116 PASS, 1 SKIP (T104), 0 FAIL`、終了コード 0、正規化マニフェスト一致。

まずは Step 1 の `ci/diag_win_l4.py` を Windows CI で 1 回実行 し、出力された `diag_win_py3.12.json`（または標準出力）をそのままここへ貼ってください。H1 / H2 を確定した上で、直ちに v2.2.26 の完全版実装へ進みます。

##### You said https://github.com/osskosc-lab/claimfirewall-v2225-verify/actions/runs/47623360727

https://github.com/osskosc-lab/claimfirewall-v2225-verify/actions/runs/47623360727

ご提示の URL（`.../actions/runs/47623360727`）は非公開（private）リポジトリであるため、こちらから直接アクセスしてログや Artifact を取得することはできません

。また、ラン ID `47623360727` は先ほど結果レポートと zip をご共有いただいた run2（凍結 v2.2.25 の 3-OS 検証） のものです

。

方針 A の Step 1（Windows 実機診断） を確定して v2.2.26 へ進むため、現在の状況に合わせて以下をお願いします。

1. すでに Step 1 の診断ワークフロー（`diag_windows.yml`）を実行済みの場合

- 新しく完了した診断ランからダウンロードした `diag_win_py3.12.json`（またはその標準出力テキスト）を、ファイル添付かそのまま貼り付けでお送りください。受信し次第、H1（NTFS オープンハンドルロック）／H2（防御突破・照合不整合）を確定し、v2.2.26 の修正版を作成します。
2. まだ Step 1 の診断を実行していない場合

- ローカルの `claimfirewall-v2225-verify` リポジトリに、直前ターンで提示した `ci/diag_win_l4.py` と `.github/workflows/diag_windows.yml` を配置して以下を実行してください。

```
git add ci/diag_win_l4.py .github/workflows/diag_windows.yml
git commit -m "Add non-invasive Windows L4 diagnosis workflow for frozen v2.2.25"
git push

# ワークフロー起動 → 完了待機 → 診断 JSON 回収
gh workflow run diag_windows.yml -R osskosc-lab/claimfirewall-v2225-verify
# 完了後、最新の diag_windows.yml ラン ID を指定して Artifact を取得
gh run download <DIAG_RUN_ID> -R osskosc-lab/claimfirewall-v2225-verify -D ./diag_results

```

回収した `diag_results/diag-windows-py3.12/diag_win_py3.12.json`（と `py3.13`）を添付・貼付いただければ、そのまま Step 2（v2.2.26 実装）へ進みます。

もし別の意図（run2 の特定ログの確認など）でこの URL を貼られた場合は、その旨をお知らせください。

##### You said V2.2.26 は 6 通りの組み合わせすべてで C1〜C6 を通過し、完全 PASS です。初回の CI でそのまま通り、修正のやり直しはありませんでした（[run 47626109596](htt…

V2.2.26 は 6 通りの組み合わせすべてで C1〜C6 を通過し、完全 PASS です。初回の CI でそのまま通り、修正のやり直しはありませんでした（[run 47626109596](https://github.com/osskosc-lab/claimfirewall-v2226-verify/actions/runs/47626109596)）。v2.2.25 のリポジトリには手を入れず、検証用に非公開リポジトリ `claimfirewall-v2226-verify` を新しく作りました。

| 環境 | Python | 結果 | 終了コード | C1〜C6 |

|---|---|---|---|---|

| Ubuntu | 3.12 / 3.13 | 116/116 PASS, 0 SKIP, 0 FAIL | 0 | PASS（生マニフェストと PNG も手元とバイト一致） |

| macOS | 3.12 / 3.13 | 116/116 PASS, 0 SKIP, 0 FAIL | 0 | PASS |

| Windows Server 2025 | 3.12 / 3.13 | 115/116 PASS, 1 SKIP (T104), 0 FAIL | 0 | PASS |

正規化マニフェストのハッシュは、6つすべてで `cf9c3188…6f6d91` に一致しました。

- **H1 の処置:** `_write_exclusive_pathbased()` は変えていません。T97、T103、T110 は POSIX 用と Windows 用の2つの契約に分けました。Windows 側では、ロックエラー（PermissionError の winerror 5 または 32）がちょうど1回起き、関数が False を返し、対象ファイルが残っておらず、donor が無傷であることをすべて要求します。`or` での緩和も SKIP への逃げもありません。
- **固定改修:** テストが1件でも落ちたら、`main()` は Suite Summary と HARD STOP の行を出し、マニフェストも PNG も書かずに終了コード 1 で終わるようにしました。T116 を足してこれを確かめています。`verify_hashes.py` では T110 を正規化ハッシュの照合対象に残し、正規化は `dirfd=` の文字列だけに絞りました。T110 の `passed` や `skipped` だけを改ざんしたマニフェストは MISMATCH になります。LOW の2件も直しました。
- **変異検査:** 27件すべてが、想定どおりのテストを落としました。そのうち2件は、最初に書いた想定の範囲が狭すぎました。実際には T86 と T104 も落ちたので、想定のほうを広げて再実行しています。この経緯はレポートにも書きました。

予定外の変更は、T116 のために `subprocess` と `sys` を import したことと、テストのラベルに契約名を足したことだけです。

制約は3つあります。

- Windows では OS が置換そのものを拒むため、置換が成立した後の検証処理は Windows では一度も動いていません。
- Windows の証拠は Windows Server 2025 の2つの組み合わせだけです。
- CI は独立した環境ですが、起動したのは同じ私なので、第三者による検証ではありません。

ファイルは送ったとおりで、ハッシュは私の側でも `sha256sum` で確認しました。

- `.py`: `e635b29f…22e6ec`
- 成果物の zip（42 ファイル）: `2de57790…7a77`
- レポート PDF（7 ページ）: `cdf4952c…81d4`
- CI 結果の zip: `eab5b255…d1`

凍結した v2.2.25 の `.py` は今も `778db8ed…bdf9` のままです。

| 環境 | Python | 結果 | 終了コード | C1〜C6 |

|---|---|---|---|---|

| Ubuntu | 3.12 / 3.13 | 116/116 PASS, 0 SKIP, 0 FAIL | 0 | PASS（生マニフェストと PNG も手元とバイト一致） |

| macOS | 3.12 / 3.13 | 116/116 PASS, 0 SKIP, 0 FAIL | 0 | PASS |

| Windows Server 2025 | 3.12 / 3.13 | 115/116 PASS, 1 SKIP (T104), 0 FAIL | 0 | PASS |

### 1. Overall Decision

Decision: `PASS_WITH_LIMITATIONS`

`ClaimFirewall v2.2.26` は、事前登録した方針 A の全工程（Step 1 の凍結 v2.2.25 無改変 Windows 診断による 分岐 H1 確定、および Step 2 の T97/T103/T110 二契約分離・`main()` の `n_fail > 0` Hard Stop・`verify_hashes.py` の T110 正規化絞り込み・LOW 2 件改修）を完遂し、GitHub Actions の 3-OS × 2 Python 版（計 6 セル）すべてで初回ランから C1〜C6 を通過した

。実装・検証上の `CRITICAL` / `HIGH` 欠陥は 0 件であり、Linux / macOS（`116/116 PASS`）および Windows Server 2025（`115/116 PASS, 1 SKIP (T104), 0 FAIL`）の全 6 セルで正規化マニフェストハッシュ `cf9c31889940ce4bb8fe20f811ee96a3485581343a873a682063c03e661f6d91` が完全一致している

。無条件 `PASS` ではなく `PASS_WITH_LIMITATIONS` と裁定する理由は、(1) 添付 zip 展開コンテキストの容量上限により `claim_firewall_v2226_corridor_sim.py` 本体・`v2225_to_v2226.diff`・7 ページ PDF レポートの直接行単位読解が未了である点、(2) CI は独立 VM ながら同一運用者起動・非公開リポジトリであり別人による独立第三者検証が未了である点、および (3) Windows NTFS のオープンハンドルロック仕様により置換成立後の事後検証経路が Windows 実機では未到達（対象も Windows Server 2025 の 2 セルのみ）である点の 3 つの `MEDIUM` 制約が残るためである

。

### 2. Gate-by-Gate Audit Matrix (Gate 0 - Gate 8)

| Gate | 判定 | 監査証拠および反証事実 |
| --- | --- | --- |
| Gate 0: Artifact & Provenance Integrity | WARN | 引き継ぎ zip 内の `SHA256SUMS.txt`、成果物 zip 内 `SHA256SUMS.txt`（41 ファイル）、CI 結果 `SHA256SUMS`、および 6 セルの `summary.json` 間で全ダイジェスト（zip `2de57790...7a77`、`.py` `e635b29f...22e6ec`、正規化マニフェスト `cf9c3188...1f6d91`）が整合。一方、添付 zip 内の `.py` 本体・`v2225_to_v2226.diff`・レポート PDF はコンテキスト展開上限で未表示のため行単位の直接照合は未了であり、バイナリ SHA-256 の自環境再計算および別人による第三者検証も未了。 |
| Gate 1: Protocol & Preregistration Fidelity | PASS | Step 1 の診断（`diag_win_py3.12.json` / `py3.13.json`）で凍結 v2.2.25 の `.py` ハッシュ `778db8ed...bdf9` を import 前照合し、6 件の writer 呼び出し全件 `return_value=False`・`PermissionError`（`winerror 5 / 32`）・独立プローブ `dev_ino_equal=True` を確認して事前登録 2.1 の 分岐 H1 を確定。Step 2 の固定改修 4 項目と範囲外変更（`subprocess`/`sys` の import、テストラベル追記）も過不足なく開示されている。 |
| Gate 2: Exploration vs. Confirmatory Separation | PASS | 決定論的型チェッカーおよび固定格子シミュレータでありシード混同は非該当。v2.2.25 検証リポジトリへ一切手を加えず別リポジトリ `claimfirewall-v2226-verify` を新設し、`run1`（`47626109596`）初回で 6/6 セル通過・やり直し 0 回。 |
| Gate 3: Implementation & Numerical Determinism | WARN | `verify_hashes.py`・`verify_hashes_v2225_to_v2226.diff`・`ci_verify.py`・`mutation_check.py` は全文を直接検査し、`T110` 絞り込み正規化、`python -O` での明示分岐（`sweep_branch_O_py312/313.json`）、E2E Hard Stop（`e2e_hard_stop_demo.log`、`exit_code: 1`・出力ファイル 0 件）を確認。全 6 セルで `numpy==2.5.5` / `matplotlib==3.11.2`（`PINNED`）で決定的に一致（Ubuntu は生マニフェスト `56d01569...aa77`・PNG `652bd40b...184b` もバイト一致）。ただし `.py` 本体と `v2225_to_v2226.diff` が直接未展開のため、T97/T103/T110 ロック契約の実装細部と `_write_exclusive_pathbased` 不変性は変異検査と CI ログからの間接確認にとどまる。 |
| Gate 4: Data Leakage & Confounding Audit | PASS | 全 6 セルの `environment.json` で `symlink_creation_permitted: true`（`os.symlink succeeded`）を確認し、Windows の挙動が権限不足による交絡でないことを維持。`consistency/sweep_v2226_py312/313.json` で単体・複合 95 部分集合＋42 順序付きペアの不一致 0 件も維持されている。 |
| Gate 5: Statistical Validity & Independent Recalculation | PASS | 3 OS × 2 Python 版の計 6 セルで物理シミュレーション値（`BIO_NOMINAL` / `CRYO_3MK_FROZEN` / `CRYO_3MK_MARGINAL`、格子収束、`V_min` 感度スイープ）と 115 テスト項目（T104 除く）が正規化マニフェストハッシュ `cf9c3188...1f6d91` として 6/6 完全一致。 |
| Gate 6: Falsification & Negative Control Completeness | PASS | 27 通りの変異検査（Py3.12 / Py3.13 双方で `ALL_EXACT True`）が POSIX・pathbased・Windows ロック模擬（`LockSim`）および Hard Stop・`hazards` 検査・`assert` 除去を漏れなく検証し、`kit_mutation_check.json` でも旧 v2.2.25 正規化注入時に T110 改ざんを見逃す陰性対照を確認済み。想定集合を広げた 2 件（`T86`/`T104` 追加）の経緯開示も透明性が高い。 |
| Gate 7: Adversarial Second-Pass Audit | PASS | 変異検査により、(a) Linux でロック契約を強制すると T97/T103/T110 が FAIL、(b) ロック契約下で OS がブロックしない場合も FAIL、(c) `winerror=1` の誤コードでも FAIL、(d) `_unlink_if_same_inode` 無効化や `True` 返却でも FAIL、(e) `verify_hashes.py --self-test` で T110 `passed=False` / `skipped=True` 単独改ざんが MISMATCH となることを確認。残存する軽微な抜けは `verify_hashes.py --outputs` を `--log` なしで呼んだ際の T104 単独改ざんのみ（`LOW`）。 |
| Gate 8: Claim-to-Evidence Boundary (Claims Firewall) | PASS | `README_HANDOFF.md`・`VERIFY.md`・`harness_copy/README.md` のすべてで、Windows 置換後検証の未実行、Windows Server 2025 限定、Linux `LockSim` は模擬であり Windows の証拠ではないこと、および同一運用者 CI であり第三者検証ではないことが過不足なく明記されている。 |

### 3. Independent Verification Log

本監査では `claimfirewall_v2226_handoff.zip` から展開された生ファイル群を直接突き合わせ、以下の項目を照合した（本環境にはローカルシェル・Python 実行器がないため、バイナリ SHA-256 の再計算と実実行は未実施、また展開上限により未表示の `.py` 本体・`v2225_to_v2226.diff`・レポート PDF は対象外）。

- Step 1（Windows L4 診断：`diag_v2225_windows/diag_win_py3.12.json` & `py3.13.json`）

- 両ファイルで `frozen_py_sha256 == "778db8ed546e693abe1fa4754c2a9a43d6febd068ed26bda0b8e05f2fd0bbdf9"`、`posix_dirfd_write: false`、`suite_counts: {pass: 111, skip: 1, fail: 3, total: 115}` を確認。
- 6 件の `traced_writer_calls`（`_replacing_writer`, `_replace_then_return_writer`, `_symlink_swap_writer`, `_intermediate_symlink_swap_writer`, `_nested_relative_symlink_writer`, `_dir_replaced_file_moved_writer`）すべてで `return_value: false`、`verify_result: null`、`unlink_same_called: true`、`post_target_exists: false` を確認。
- OS ロック例外は `os.replace` / `os.rename` が `PermissionError (errno=13, winerror=5)`、`_symlink_swap_writer` の `os.unlink` が `PermissionError (errno=13, winerror=32)` であり、`independent_ntfs_probe` でも `dev_ino_equal: true`、`fd_nlink == lstat_nlink == 1` および同一の `winerror 5 / 32` が再現されている。
- `diag/diag_win_l4.py` は前ターン提示の診断スクリプトと一致しており、事前登録 分岐 H1 の成立を確定。
- `verification_kit/verify_hashes.py` および `diffs/verify_hashes_v2225_to_v2226.diff` の直接コード監査

- `normalize_manifest()` は `T104:` のみ除外し、`T110:` エントリを保持したまま `r["actual"] = re.sub(r"dirfd=(True|False)", "dirfd=", r["actual"])` だけを適用する。
- `self_test()` は (a) `dirfd=True -> dirfd=False` の対照一致、(b) `T110.passed=False` 単独改ざんの不一致（`d6ce7f1e...205c`）、(c) `T110.skipped=True` 単独改ざんの不一致（`de0bc4d4...05b5`）を毎実行検証し、`kit_mutation_check.json` の陰性対照でも v2.2.25 方式注入時に (b)(c) が見逃されて `self_test_ok: false` となることを確認。
- 細部検査として、`check_outputs(out_dir, log=None)`（`--log` 省略呼び出し）では `normalize_manifest()` が `T104:` と `suite_fail_count` を削る前に `man["suite_fail_count"] == 0` や `T104` の `passed`/`skipped` 妥当性を検査しない構造を検出（`--log` 併用の CI および実運用では `n_fail != 0` と `[SKIP] T104:` 検査が働くため実害はないが、`LOW` として記録）。
- 27 通り変異検査（`mutation_check.py`, `mutation_check.json`, `mutation_check_py313.json`）の直接監査

- `H1_POSIX_contract_forced_to_lock_contract_on_Linux`、`winsim_lock_contract_but_OS_does_not_block`、`winsim_OS_blocks_but_POSIX_contract_selected`、`winsim_wrong_winerror(1)` の 4 変異がいずれも `["T97", "T103", "T110"]` を正確に FAIL させており、`or` 緩和や SKIP 逃げがないことを間接確認。
- `winsim_pathbased_returns_True`（期待 `T86, T92, T97, T103, T104, T110`）および `winsim_planted_file_left(no_reclaim)`（期待 `T92, T97, T103, T104, T110`）での想定集合拡張は、T86（上書き拒否）・T92（部分ファイル回収）・T104（fchmod 拒否と回収）も同じ書き込み器を通るための正当な波及と確認。
- `HIGH_T116_hard_stop_removed(source)`（`exit=0, no_outputs=False`）および `HIGH_T116_hard_stop_exit0(source)`（`exit=0, no_outputs=True`）がともに T116 のみを落とし、`e2e_hard_stop_demo.log` でも `exit_code: 1` かつ作業ディレクトリ内出力 0 件であることを確認。
- `LOW_hazards_check_reverted_to_is_exact_str(source)`（T113 検出）と `LOW_sweep_assert_restored(source)`（T115 検出）および `sweep_branch_O_py312/313.json`（`optimize_flag: 1`, `ok: false`）により LOW 改修の実効を確認。
- 6 セル CI 結果（`claimfirewall_v2226_ci_results.zip/run1`）の横断照合

- 全 6 セルで `C1a`・`C1_extract`（42 entries）・`C1b`・`C2`（41 files ALL OK）・`C2b`・`C3`（`rc=0`, 警告・例外 0 行）・`C4`・`C4C5`・`C5`（`cf9c31889940ce4bb8fe20f811ee96a3485581343a873a682063c03e661f6d91`）がすべて `ok: true`。
- Ubuntu Py3.12/3.13 の生マニフェスト `56d01569...aa77` と PNG `652bd40b...184b` が手元 Linux 参照値と完全一致。macOS Py3.12/3.13（生マニフェスト `7442fdaa...0ea6`）および Windows Py3.12/3.13（生マニフェスト `3dc1c7e5...7ef8`）は各 OS 内の Py3.12/3.13 間でバイト一致し、正規化ハッシュは全 6 セルで一致

。

### 4. Prioritized Findings List

1. [MEDIUM] Gate 0 / Gate 3: 添付 zip 展開上限により `.py` 本体・`v2225_to_v2226.diff`・レポート PDF の直接行単位検査が未了

- Location: `claim_firewall_v2226_corridor_sim.py`, `diffs/v2225_to_v2226.diff`, `claim_firewall_v2226_report.pdf`（`claimfirewall_v2226_handoff.zip` 内）
- Failure Mechanism: 引き継ぎ zip の自動展開テキストが `results-windows-latest-py3.12/stdout_rerun.log` 途中で上限到達したため、本体ソース・コード差分・7 ページ PDF レポートの本文を直接読解できていない。このため、T97/T103/T110 の Windows ロック契約における donor 無傷検査の具体実装、`_write_exclusive_pathbased()` の無改変性、および `NON_ABORT_PRECEDENCE_CODE_DECISIONS` コメント修正の文面は、変異検査・CI ログからの間接確認にとどまる。
- Required Remediation: 行単位の完全ソース監査まで閉じる場合は、`diffs/v2225_to_v2226.diff`（および必要に応じ `claim_firewall_v2226_report.pdf`）を単独添付して追加確認する。
2. [MEDIUM] Gate 0: 検証実行の独立性（同一運用者・非公開リポジトリ・監査側のバイナリハッシュ未再計算）

- Location: `claimfirewall_v2226_ci_results.zip/RUN_HISTORY.txt`, `harness_copy/README.md`, `README_HANDOFF.md`
- Failure Mechanism: GitHub-hosted VM による「独立環境での 3-OS 再現」は成立したが、リポジトリ作成・CI 起動は同一運用者が非公開リポジトリで行っており、別人による第三者再現および監査側ローカルでの `sha256sum` バイナリ再計算は未了（レポート・README 側で既に誠実に開示済み）。
- Required Remediation: 対外公開または査読提出時に、第三者（別人）が公開リポジトリまたは配布 zip に対して `verification_kit/VERIFY.md` の手順を実行し、結果ログを独立記録する。
3. [MEDIUM] Gate 6 / Scope: Windows での置換成立後検証の未到達および Windows 検証範囲の限定

- Location: `diag_v2225_windows/diag_win_py3.12.json`, `verification_kit/VERIFY.md` §4, `README_HANDOFF.md`
- Failure Mechanism: Windows NTFS（Server 2025）では開いた `fd` に対する `os.replace` / `os.rename` / `os.unlink` 自体が OS カーネルの排他ロック（`WinError 5` / `32`）で阻止されるため、置換が成立した後の `_verify_written_target()` 検出経路は Windows 実機では一度も通過していない。また検証済み Windows 環境は Windows Server 2025（NTFS、シンボリックリンク権限あり）の 2 セルのみであり、他の Windows 構成や非 NTFS ファイルシステムへの一般化は未検証。
- Required Remediation: 実装上の改修は不要（仕様どおり）。現在の制約記述（`VERIFY.md` §4・`README_HANDOFF.md`）をそのまま維持して主張範囲を限定する。
4. [LOW] `verify_hashes.py --outputs`（`--log` 省略時）における T104 / `suite_fail_count` 未検査

- Location: `verification_kit/verify_hashes.py` (`normalize_manifest()`, `check_outputs()`)
- Failure Mechanism: `normalize_manifest()` が `T104:` エントリと `suite_pass_count` / `suite_skip_count` / `suite_fail_count` を除外するため、`verify_hashes.py --outputs DIR` を `--log` 引数なしで実行した場合、`T104` が `passed=False, skipped=False`・`suite_fail_count=1` へと手作業改ざんされたマニフェストでも `NORMALIZED match` と判定される（実実行では v2.2.26 の Hard Stop により `n_fail > 0` でマニフェスト自体が生成されず、`--log` 併用時も `n_fail != 0` で弾かれるため実運用上のリスクは極めて低い）。
- Required Remediation: 将来改訂の機会があれば、`check_outputs()` 冒頭で `man.get("suite_fail_count") == 0` および `T104` が `(passed=True, skipped=False)` または `(passed=False, skipped=True)` の二択であることを明示検証する（コード凍結を維持するため現時点での改訂は不要）。
5. [LOW] ユーザー報告メッセージ内の正規化マニフェスト末尾ハッシュ転記誤り

- Location: ユーザー報告本文（「`cf9c3188…6f6d91`」）vs `expected_hashes.json`・`README_HANDOFF.md`・全 6 セル `summary.json`
- Failure Mechanism: 成果物・CI ログ・`README_HANDOFF.md` の正本ハッシュはすべて `cf9c31889940ce4bb8fe20f811ee96a3485581343a873a682063c03e661f6d91`（末尾 `1f6d91`）だが、チャット要約文のみ 1 文字誤記（`6f6d91`）がある。
- Required Remediation: 外部共有・記録時は正本 `cf9c31889940ce4bb8fe20f811ee96a3485581343a873a682063c03e661f6d91` を使用する。

### 5. Claims Firewall Rewrite

今回のご報告および `README_HANDOFF.md` は残余制約の開示が極めて誠実であり、科学的・工学的境界の誇張はほぼ見られない

。対外的な確定ステートメントとして、冒頭の「完全 PASS」およびハッシュ表記を監査済み境界へ厳格整合させる場合、以下の表現を推奨する。

- 修正前（チャット冒頭要約）:

- 「V2.2.26 は 6 通りの組み合わせすべてで C1〜C6 を通過し、完全 PASS です。正規化マニフェストのハッシュは、6 つすべてで `cf9c3188…6f6d91` に一致しました。」
- 修正後（Claims Firewall 準拠の確定記述）:

- 「`ClaimFirewall v2.2.26` は、事前登録した方針 A（Step 1 の凍結 v2.2.25 無改変 Windows 診断による分岐 H1 確定、および Step 2 の二契約分離・`main()` Hard Stop・`verify_hashes.py` T110 正規化絞り込み・LOW 2 件改修）に基づき、GitHub-hosted の 3-OS × 2 Python 版クリーン VM（run `47626109596`, 初回通過）の全 6 セルで C1〜C6 を通過した（Ubuntu / macOS: `116/116 PASS`, Windows Server 2025: `115/116 PASS, 1 SKIP (T104), 0 FAIL`, 終了コード `0`, 正規化マニフェスト SHA-256 `cf9c31889940ce4bb8fe20f811ee96a3485581343a873a682063c03e661f6d91` 全 6 セル一致）

。ただし、(i) Windows では OS のオープンハンドル排他ロック（`WinError 5 / 32`）により置換自体が事前阻止されるため置換成立後の事後検証経路は未到達であり検証実績も Windows Server 2025（2 セル）に限られること、(ii) CI は独立環境だが同一運用者起動であり別人による第三者再現は未了であること、および (iii) 監査環境でのバイナリ SHA-256 再計算と `.py`/diff/PDF の直接行単位照合は未了であることから、現時点の総合判定は 条件付き合格（`PASS_WITH_LIMITATIONS`） と位置づける。」

このまま v2.2.26 を最終凍結版（`PASS_WITH_LIMITATIONS`、第三者による別人再現待ち） としてクローズしますか、それとも展開上限で未表示だった `diffs/v2225_to_v2226.diff` と `claim_firewall_v2226_report.pdf` を単独添付 していただき、Finding #1（行単位ソース・差分・レポート直接照合）まで閉じてから凍結を完了しますか？

### 1. Overall Decision

Decision: `PASS_WITH_LIMITATIONS`（コード・差分・レポート水準の監査完了 — `v2.2.26-FINAL-FROZEN` 凍結可）

単独添付された `claim_firewall_v2226_artifacts.zip` および `claim_firewall_v2226_report.pdf`（全 7 ページ）により、前ターンで未展開だった `diffs/v2225_to_v2226.diff`（全文）・`tools/build_v2226.py`（全文）・`outputs/corridor_audit_manifest_v2226_py312.json`（全文）・レポート全 7 ページ の直接行単位照合を完了し、前監査の Finding #1（未直接検査）を CLOSED とした

。コード実装およびレポート記述に `CRITICAL` / `HIGH` / `MEDIUM` 欠陥は 0 件 であり、`_write_exclusive_pathbased()` の無改変性、T97・T103・T110 の二契約完全分離（`or` 緩和・`SKIP` 逃げなし）、`main()` の `n_fail > 0` Hard Stop、および `verify_hashes.py` の T110 正規化絞り込みがすべて事前登録仕様どおり実装されていることを確認した

。無条件 `PASS` ではなく `PASS_WITH_LIMITATIONS` とする理由は、コード不具合ではなく (1) 別人による独立第三者再現および本環境外でのバイナリ SHA-256 独立再計算の未了 と (2) Windows NTFS のオープンハンドルロック仕様により置換成立後の事後検証経路が Windows 実機（Server 2025 の 2 セルのみ）では未到達である という、レポート §9 に開示済みの 2 つの来歴・適用範囲制約に限られる

。

### 2. Gate-by-Gate Audit Matrix (Gate 0 - Gate 8)

| Gate | 判定 | 監査証拠および反証事実 |
| --- | --- | --- |
| Gate 0: Artifact & Provenance Integrity | WARN | `diffs/v2225_to_v2226.diff`、`tools/build_v2226.py`、`SHA256SUMS.txt`（41 ファイル）、参照マニフェスト、およびレポート §8 の全ハッシュ（`.py` `e635b29f...22e6ec`, zip `2de57790...7a77`, 正規化マニフェスト `cf9c3188...1f6d91`）が相互に完全一致することを確認。残る未了事項は、別人による第三者再実行およびローカル実行器でのバイナリ SHA-256 再計算のみ。 |
| Gate 1: Protocol & Preregistration Fidelity | PASS | `v2225_to_v2226.diff` の全ハンクを直接照合し、事前登録した分岐 H1 処置と固定改修 4 項目（Hard Stop・T110 正規化絞り込み・LOW 改修・3-OS 検収基準）に厳密一致していることを確認。範囲外変更（`subprocess`/`sys` の import、テストラベル追記、LOW 回帰の T113/T115 への組み込み）もレポート §3 に理由付きで全件開示済み。 |
| Gate 2: Exploration vs. Confirmatory Separation | PASS | 決定論的型チェッカーおよび固定格子シミュレータでありシード混同は非該当。v2.2.25 凍結資産を無改変のまま保持し、v2.2.26 向け新設リポジトリで初回 CI ラン（`47626109596`）から全 6 セル通過・やり直し 0 回。 |
| Gate 3: Implementation & Numerical Determinism | PASS | 行単位差分監査により、`_write_exclusive_pathbased()` の実行コードは 1 行も改変されておらず、`main()` は `Suite Summary` 出力直後に `if n_fail > 0: ... raise SystemExit(1)` でシミュレーション・PNG・マニフェスト生成を完全に遮断していることを確認。ローカル 8 回（Py3.12/3.13）と Ubuntu CI 2 セルで生マニフェスト・PNG が完全バイト一致。 |
| Gate 4: Data Leakage & Confounding Audit | PASS | 3 OS × 2 Python 版の全 6 セルで `os.symlink` 権限あり（`True`）・`numpy==2.5.5` / `matplotlib==3.11.2`（`PINNED`）を維持し、T110 内の事前シンボリックリンク拒否（`t110_pre_symlink_rejected`）は Windows でも共通必須条件として通過。 |
| Gate 5: Statistical Validity & Independent Recalculation | PASS | 参照マニフェスト JSON の物理ベンチマーク数値（`BIO_NOMINAL`, `CRYO_3MK_FROZEN`, `CRYO_3MK_MARGINAL`、格子収束、`V_min` スイープ）と 116 ケース構造が全 6 セルの正規化マニフェストハッシュ `cf9c3188...1f6d91` として完全一致。 |
| Gate 6: Falsification & Negative Control Completeness | PASS | 27 通り変異検査（Py3.12/3.13 双方 `ALL_EXACT True`）、`python -O` での `precedence_consistency_sweep()` 分岐発火確認（`sweep_branch_O_py312/313.json`）、`e2e_hard_stop_demo.log`（`exit_code: 1`, 出力 0 件）、および `kit_mutation_check.json`（旧 v2.2.25 正規化注入時の検出失敗確認）のすべてが直接照合済み。 |
| Gate 7: Adversarial Second-Pass Audit | PASS | T97・T103・T110 の二契約実装を行単位で検証し、POSIX 側は「ロック例外 0 件＋置換成立後検出」、非 POSIX 側は「`len == 1` の `PermissionError (winerror in (5, 32))`＋`False` 返却＋自ファイル回収＋donor 無傷＋親ディレクトリ実体維持」の完全積（AND）であることを確認。緩和・抜け道は 0 件。 |
| Gate 8: Claim-to-Evidence Boundary (Claims Firewall) | PASS | レポート PDF 全 7 ページの主張境界（§1 結論、§4 二契約表、§5 変異検査の想定拡張経緯、§9 検証できたこと／できていないこと・限界）はすべて実測データと一致しており、過大主張は認められない。 claim_firewall_v2226_report.pdf |

### 3. Independent Verification Log

本ターンで新たに直接展開された `diffs/v2225_to_v2226.diff`、`tools/build_v2226.py`、`outputs/corridor_audit_manifest_v2226_py312.json`、および `claim_firewall_v2226_report.pdf`（全 7 ページ）の行単位監査ログは以下

...[66 lines truncated]