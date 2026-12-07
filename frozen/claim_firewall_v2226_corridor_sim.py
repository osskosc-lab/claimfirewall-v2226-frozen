from __future__ import annotations

import hashlib
import inspect
import io
import json
import math
import os
import stat
import subprocess
import sys
import tempfile
import types
import unicodedata
from dataclasses import dataclass, replace
from enum import Enum, IntEnum
from pathlib import Path, PosixPath, WindowsPath
from typing import Any, BinaryIO, Callable, Dict, List, Optional, Set, Tuple

import numpy as np


# =============================================================================
# Part 1: Claim Firewall v2.2.26
# 優先順位:
#   TAMPER > D6_UNDECLARED > NO_DOWNCAST > D4 > SILENT_ABORT > COLLAPSE > DOMAIN > HOLD > OK
# ※ v2.2.25: 単体評価も同順位に適合させた（term の構造的 TAMPER 検証 -> D6_UNDECLARED -> NO_DOWNCAST -> D4）。
#    複合評価の '[includes TAMPER in composite]' タグは precedence_code == TAMPER のときだけ付与する。
# ※ v2.2.24 (L1 案 A): 上記の宣言順位は DECLARED_PRECEDENCE 定数と一致し、単体評価のゲート順序・
#    複合評価の支配判定 (PRECEDENCE_CODE_PRIORITY)・マニフェスト decision_precedence はすべてこれに従う。
#    D6_UNDECLARED / D4 は公開 Decision としては INVALID_SELF_REF_OR_TAMPER を共有するが、
#    AuditOutcome.precedence_code で区別されるため NO_DOWNCAST > D4 が複合評価でも保たれる。
# ※ L6 証拠項 (q.term.level == Level.L6) は実証・代理経路だけでなく AssertBridgeAxiom の
#    入力源としても評価領域外として SILENT_ABORT 停止する。
# =============================================================================

_MISSING: Any = object()
_VALID_PATH_TYPES: Tuple[type, ...] = (Path, PosixPath, WindowsPath)
_PATHLIB_MODULE_NAMES: Set[str] = {"pathlib", "pathlib._local"}
ALLOWED_OUTPUT_SUFFIXES: Set[str] = {".png", ".json"}

MAX_COMPOSITE_QUERIES: int = 100
MAX_PLOT_RESULTS: int = 3
MAX_SCATTER_POINTS: int = 200_000
MAX_NAME_LEN: int = 2000
MAX_DESC_LEN: int = 10000
MAX_CONSECUTIVE_MN: int = 2
MAX_CONSECUTIVE_JP_MN: int = 1
UNSAFE_UNICODE_CATEGORIES: Set[str] = {"Cc", "Cf", "Cn", "Co", "Cs", "Zl", "Zp"}
INVISIBLE_FILLER_CODEPOINTS: Set[int] = {0x115F, 0x1160, 0x3164, 0xFFA0, 0x2800}
ALLOWED_IDENTIFIER_SCRIPTS: Set[str] = {"LATIN", "JAPANESE"}

# 物理・構成的ベンチマーク数値上限（有限非物理値 1e308 等の素通し防止）
MAX_TEMPERATURE_K: float = 1e6
MAX_SNR_0: float = 1e12
MAX_GAMMA_MIN: float = 1e6
MAX_TAU_PLOT: float = 1e6
MAX_ELAPSED_TAU: float = 1e6
MAX_PROBE_BETA: float = 100.0
MAX_V_MIN_NATS: float = 100.0
MAX_PERTURBATION_DELTA: float = 1e6
MAX_EPSILON_K: float = 1e6
MAX_THETA_PH: float = 1e6
MAX_TAU_NOISE: float = 1e6
MAX_TOST_L95: float = 1e6
MAX_DELTA_T: float = 1e6

# ラテン・数字同形ホモグリフ集合（キリル・ギリシャ）
LATIN_CONFUSABLE_NON_LATIN: Set[str] = set(
    "АВСЕНІЈКМОПРСЗТХҮасеіјопзрѕхуӏ"  # Cyrillic lookalikes (incl. П, З)
    "ΑΒΕΖΗΙΚΜΝΟΠΡΤΥΧαβικμνοπρτυχω"    # Greek lookalikes (incl. μ, π, Π)
)

# 文脈を問わず無条件遮断する部首・蘇州数字・全文字同形数字 (〇/〡/丨/丿/乀/丶)
UNCONDITIONAL_CJK_CONFUSABLES: Set[str] = {
    "\u3007",  # 〇 (Nl; looks like 0 / O)
    "\u3021",  # 〡 (Nl; looks like 1 / l)
    "\u4e28",  # 丨 (radical; looks like l / 1 / |)
    "\u4e3f",  # 丿 (radical; looks like /)
    "\u4e40",  # 乀 (radical; looks like \)
    "\u4e36",  # 丶 (radical; looks like ` / .)
}

# 日本語語彙内では正当に頻出するが、ラテン混在時・孤立時・数字隣接時に混同を招く文字群
# ※ L5 (v2.2.23/v2.2.24/v2.2.25): JAPANESE×ASCII 英数字（数字を含む）の接触
#    (_has_japanese_ascii_alnum_contact: '_' 以外の区切り・直接隣接は TAMPER) は列挙に依存せず判定する。
#    本集合は追加の厳格化として、LATIN を含む識別子では '_' 区切りでも遮断する（日_A01 は拒否）。
#    【受容済み残余】本集合に無い文字（目・田・土・士・干・エ 等）は '_' 区切りの LATIN 混在
#    （Psi_目, 目_A01, M_エ_0）では許可されるため、同形状系でも 日_A01 と 目_A01 で判定が分かれる。
CONTEXTUAL_JAPANESE_CONFUSABLES: Set[str] = {
    "\u4e00",  # 一 (looks like -)
    "\u4e8c",  # 二 (looks like =)
    "\u4e09",  # 三 (looks like ≡)
    "\u5341",  # 十 (looks like + / t)
    "\u53e3",  # 口 (looks like 0 / O)
    "\u65e5",  # 日 (looks like 0 / O with bar)
    "\u5de5",  # 工 (looks like I / H)
    "\u5ddd",  # 川 (looks like III)
    "\u30fc",  # ー (looks like -)
    "\u30ce",  # ノ (looks like /)
    "\u30cb",  # ニ (looks like =)
    "\u30d8",  # ヘ (looks like ^)
    "\u30ed",  # ロ (looks like 0 / O)
}

# 独立した非混同アンカーとして認めない反復・省略記号群（々/〆/ゝ/ゞ/ヽ/ヾ 等）
JAPANESE_NON_ANCHOR_MARKS: Set[str] = {
    "\u3005",  # 々 IDEOGRAPHIC ITERATION MARK (Lm)
    "\u3006",  # 〆 IDEOGRAPHIC CLOSING MARK (Lo)
    "\u3033",  # 〳 VERTICAL KANA REPEAT MARK UPPER HALF (Lm)
    "\u3034",  # 〴 VERTICAL KANA REPEAT WITH VOICED SOUND MARK UPPER HALF (Lm)
    "\u3035",  # 〵 VERTICAL KANA REPEAT MARK LOWER HALF (Lm)
    "\u303b",  # 〻 VERTICAL IDEOGRAPHIC ITERATION MARK (Lm)
    "\u309d",  # ゝ HIRAGANA ITERATION MARK (Lm)
    "\u309e",  # ゞ HIRAGANA VOICED ITERATION MARK (Lm)
    "\u30fd",  # ヽ KATAKANA ITERATION MARK (Lm)
    "\u30fe",  # ヾ KATAKANA VOICED ITERATION MARK (Lm)
}

# 純日本語識別子内で許容する約物 allowlist（LATIN 非含有かつ非混同 Lo 日本語文字を含む識別子でのみ許可）
ALLOWED_JAPANESE_PUNCTUATION: Set[str] = {
    "\u3001",  # 、
    "\u3002",  # 。
    "\u30fb",  # ・
    "\u300c",  # 「
    "\u300d",  # 」
    "\u300e",  # 『
    "\u300f",  # 』
}


# L3 (v2.2.23): description 専用の約物 allowlist。
#   - FULLWIDTH 側は NFKC で ASCII 約物へ互換変換される「全角約物」のみ（英字・数字への互換変換は含まない）。
#   - CJK 側は NFKC 安定な日本語約物。
#   - いずれも description 専用であり、識別子 (_has_homoglyph_or_compat_risk) には適用しない。
DESCRIPTION_ALLOWED_FULLWIDTH_PUNCTUATION: Set[str] = {
    "\uff08",  # （
    "\uff09",  # ）
    "\uff1a",  # ：
    "\uff1b",  # ；
    "\uff01",  # ！
    "\uff1f",  # ？
    "\uff0c",  # ，
    "\uff0e",  # ．
    "\uff5e",  # ～ (FULLWIDTH TILDE)
    "\u2026",  # … (NFKC -> '...')
    "\u2025",  # ‥ (NFKC -> '..')
}
DESCRIPTION_ALLOWED_CJK_PUNCTUATION: Set[str] = set(ALLOWED_JAPANESE_PUNCTUATION) | {
    "\u301c",  # 〜 WAVE DASH
    "\u2015",  # ― HORIZONTAL BAR
    "\u3010",  # 【
    "\u3011",  # 】
    "\u3014",  # 〔
    "\u3015",  # 〕
    "\u3008",  # 〈
    "\u3009",  # 〉
    "\u300a",  # 《
    "\u300b",  # 》
    "\u203b",  # ※
}
DESCRIPTION_ALLOWED_PUNCTUATION: Set[str] = DESCRIPTION_ALLOWED_FULLWIDTH_PUNCTUATION | DESCRIPTION_ALLOWED_CJK_PUNCTUATION
KATAKANA_MIDDLE_DOT: str = "\u30fb"


class Level(IntEnum):
    L0 = 0
    L1 = 1
    L2 = 2
    L3 = 3
    L4 = 4
    L5 = 5
    L6 = 6


class OriginContext(Enum):
    EMPIRICAL_GAMMA_EMP = "Γ_emp"
    AXIOMATIC_GAMMA_BA = "Γ_BA"


class Effect(Enum):
    OK = "OK"
    AXIOM_SHIFT = "AXIOM_SHIFT"
    HOLD_EPIST = "HOLD_EPIST"
    ABORT_STRUCT = "ABORT_STRUCT"


EFFECT_PRIORITY: Dict[Effect, int] = {
    Effect.OK: 0,
    Effect.AXIOM_SHIFT: 1,
    Effect.HOLD_EPIST: 2,
    Effect.ABORT_STRUCT: 3,
}


class Decision(Enum):
    WELL_TYPED_MEAS = "WELL_TYPED_MEAS"
    WELL_TYPED_PROXY = "WELL_TYPED_PROXY"
    TYPE_ERROR_EPISTEMIC = "TYPE_ERROR_EPISTEMIC"
    TYPE_ERROR_STRUCTURAL_SILENT_ABORT = "TYPE_ERROR_STRUCTURAL_SILENT_ABORT"
    TYPE_ERROR_STRUCTURAL_COLLAPSE = "TYPE_ERROR_STRUCTURAL_COLLAPSE"
    AXIOMATIC_POSTULATE_ISOLATED = "AXIOMATIC_POSTULATE_ISOLATED"
    INVALID_NO_DOWNCAST_VIOLATION = "INVALID_NO_DOWNCAST_VIOLATION"
    INVALID_LEVEL_DOMAIN = "INVALID_LEVEL_DOMAIN"
    INVALID_SELF_REF_OR_TAMPER = "INVALID_SELF_REF_OR_TAMPER"


# L1 (v2.2.24, 案 A): 宣言優先順位を単一の定数で持ち、ヘッダコメント・クラス docstring・
# マニフェスト decision_precedence・複合評価の順位付けをすべてこれに一致させる。
# 公開 Decision は増やさず、AuditOutcome.precedence_code（内部の失敗コード）で D4 / D6_UNDECLARED / TAMPER を区別する。
DECLARED_PRECEDENCE: Tuple[str, ...] = (
    "TAMPER", "D6_UNDECLARED", "NO_DOWNCAST", "D4", "SILENT_ABORT", "COLLAPSE", "DOMAIN", "HOLD", "OK",
)
DECLARED_PRECEDENCE_STR: str = " > ".join(DECLARED_PRECEDENCE)
PRECEDENCE_CODE_PRIORITY: Dict[str, int] = {
    code: 10 * (len(DECLARED_PRECEDENCE) - i) for i, code in enumerate(DECLARED_PRECEDENCE)
}
# ABORT_STRUCT を伴う失敗コード -> 公開 Decision
PRECEDENCE_CODE_DECISION: Dict[str, Decision] = {
    "TAMPER": Decision.INVALID_SELF_REF_OR_TAMPER,
    "D6_UNDECLARED": Decision.INVALID_SELF_REF_OR_TAMPER,
    "NO_DOWNCAST": Decision.INVALID_NO_DOWNCAST_VIOLATION,
    "D4": Decision.INVALID_SELF_REF_OR_TAMPER,
    "SILENT_ABORT": Decision.TYPE_ERROR_STRUCTURAL_SILENT_ABORT,
    "COLLAPSE": Decision.TYPE_ERROR_STRUCTURAL_COLLAPSE,
    "DOMAIN": Decision.INVALID_LEVEL_DOMAIN,
}
_DEFAULT_PRECEDENCE_CODE_BY_DECISION: Dict[Decision, str] = {
    Decision.INVALID_SELF_REF_OR_TAMPER: "TAMPER",
    Decision.INVALID_NO_DOWNCAST_VIOLATION: "NO_DOWNCAST",
    Decision.TYPE_ERROR_STRUCTURAL_SILENT_ABORT: "SILENT_ABORT",
    Decision.TYPE_ERROR_STRUCTURAL_COLLAPSE: "COLLAPSE",
    Decision.INVALID_LEVEL_DOMAIN: "DOMAIN",
    Decision.TYPE_ERROR_EPISTEMIC: "HOLD",
    Decision.AXIOMATIC_POSTULATE_ISOLATED: "AXIOM_SHIFT",
    Decision.WELL_TYPED_MEAS: "OK",
    Decision.WELL_TYPED_PROXY: "OK",
}
# 参照用の派生ビュー: 各 Decision が取り得る最上位コードの優先度（順位付けには使わない。順位付けは
# PRECEDENCE_CODE_PRIORITY で行う。INVALID_SELF_REF_OR_TAMPER は TAMPER/D6/D4 を含むため最大値 TAMPER を持つ）。
DECISION_ABORT_PRIORITY: Dict[Decision, int] = {
    dec: max(PRECEDENCE_CODE_PRIORITY[c] for c, d in PRECEDENCE_CODE_DECISION.items() if d == dec)
    for dec in dict.fromkeys(PRECEDENCE_CODE_DECISION.values())
}

COMPOSITE_ABORT_PUBLIC_STATEMENTS: Dict[Decision, str] = {
    Decision.INVALID_SELF_REF_OR_TAMPER:
        "複合評価に TAMPER を含む構造的停止要素が存在するため、橋渡し公理は無効化されました。",
    Decision.INVALID_NO_DOWNCAST_VIOLATION:
        "複合評価に No-Downcast 違反（規約の実証・代理経路への逆流）が含まれるため、橋渡し公理は無効化されました。",
    Decision.TYPE_ERROR_STRUCTURAL_SILENT_ABORT:
        "複合評価に評価領域外（SILENT_ABORT）の停止要素が含まれるため、橋渡し公理は無効化され、無記で停止しました。",
    Decision.TYPE_ERROR_STRUCTURAL_COLLAPSE:
        "複合評価の支配効果により橋渡し公理は無効化され、構造的停止状態に移行しました。",
    Decision.INVALID_LEVEL_DOMAIN:
        "複合評価に階層ドメイン違反が含まれるため、橋渡し公理は無効化され、構造的停止状態に移行しました。",
}

# v2.2.25: 非 ABORT の outcome にも明示的な内部コードを付与する（公開 Decision は不変）。
#   HOLD = TYPE_ERROR_EPISTEMIC、AXIOM_SHIFT = AXIOMATIC_POSTULATE_ISOLATED、OK = WELL_TYPED_*
#   （いずれも宣言順位 DECLARED_PRECEDENCE の外。効果の順位は EFFECT_PRIORITY どおり OK < AXIOM_SHIFT < HOLD_EPIST < ABORT_STRUCT。v2.2.26 訂正）
NON_ABORT_PRECEDENCE_CODE_DECISIONS: Dict[str, Tuple[Decision, ...]] = {
    "HOLD": (Decision.TYPE_ERROR_EPISTEMIC,),
    "AXIOM_SHIFT": (Decision.AXIOMATIC_POSTULATE_ISOLATED,),
    "OK": (Decision.WELL_TYPED_MEAS, Decision.WELL_TYPED_PROXY),
}


def _precedence_code_matches_decision(code: Any, dec: Any) -> bool:
    """内部コードが Decision と整合するか（ABORT 系は PRECEDENCE_CODE_DECISION、非 ABORT 系は上表）。"""
    if type(code) is not str:
        return False
    if code in PRECEDENCE_CODE_DECISION:
        return PRECEDENCE_CODE_DECISION[code] == dec
    return dec in NON_ABORT_PRECEDENCE_CODE_DECISIONS.get(code, ())


COMPOSITE_ABORT_PUBLIC_STATEMENTS_BY_CODE: Dict[str, str] = {
    "TAMPER": "複合評価に TAMPER を含む構造的停止要素が存在するため、橋渡し公理は無効化されました。",
    "D6_UNDECLARED": "複合評価に未宣言または不正な公理変更（D6_UNDECLARED）が含まれるため、橋渡し公理は無効化されました。",
    "NO_DOWNCAST": "複合評価に No-Downcast 違反（規約の実証・代理経路への逆流）が含まれるため、橋渡し公理は無効化されました。",
    "D4": "複合評価にメタ階層分離違反（D4: 自己参照循環）が含まれるため、橋渡し公理は無効化されました。",
    "SILENT_ABORT": "複合評価に評価領域外（SILENT_ABORT）の停止要素が含まれるため、橋渡し公理は無効化され、無記で停止しました。",
    "COLLAPSE": "複合評価の支配効果により橋渡し公理は無効化され、構造的停止状態に移行しました。",
    "DOMAIN": "複合評価に階層ドメイン違反が含まれるため、橋渡し公理は無効化され、構造的停止状態に移行しました。",
}


def _outcome_precedence_code(out: Any) -> str:
    """AuditOutcome の内部失敗コード。未設定・Decision と不整合な場合は Decision から既定コードを導く（TAMPER は最上位 = fail-closed）。"""
    code = getattr(out, "precedence_code", "")
    dec = getattr(out, "decision", None)
    if _precedence_code_matches_decision(code, dec):
        return code
    return _DEFAULT_PRECEDENCE_CODE_BY_DECISION.get(dec, "OK")  # type: ignore[arg-type]


def _safe_getattr(obj: Any, attr: str) -> Tuple[bool, Any]:
    try:
        val = getattr(obj, attr, _MISSING)
    except Exception:
        return False, _MISSING
    if val is _MISSING:
        return False, _MISSING
    return True, val


def _is_exact_path(val: Any) -> bool:
    """
    サブクラス偽装を排除しつつ pathlib.Path の具象型 (PosixPath / WindowsPath) を許容する。
    C0 (v2.2.23): Python 3.13 以降は具象クラスの __module__ が 'pathlib._local' になるため、
    {'pathlib', 'pathlib._local'} を許容する（型同一性 `t in _VALID_PATH_TYPES` は従来どおり厳密）。
    """
    t = type(val)
    return t in _VALID_PATH_TYPES and t.__module__ in _PATHLIB_MODULE_NAMES


def _resolve_confined_target(
    out_path: Any,
    *,
    allowed_base_dir: Optional[Path] = None,
    allowed_suffix: str = ".png",
) -> Optional[Tuple[Path, Path]]:
    """
    out_path を allowed_base_dir（未指定時は cwd）配下へ閉じ込めた (base_resolved, target_path) を返す。
    - J5: allowed_base_dir は既存の実ディレクトリ（非シンボリックリンク）であることを検証側・実行側で統一要求する。
    - 相対 out_dir と out_dir / file の組み合わせでも二重ネストを起こさず正しく相対パスを抽出する。
    - 中間ディレクトリ・終端にシンボリックリンクがある場合や境界逸脱時は None を返す。
    """
    if not _is_exact_str(allowed_suffix) or allowed_suffix not in ALLOWED_OUTPUT_SUFFIXES:
        return None
    if not _is_exact_path(out_path):
        return None
    if allowed_base_dir is not None and not _is_exact_path(allowed_base_dir):
        return None
    try:
        parts = out_path.parts
        if not parts or ".." in parts:
            return None
        name = out_path.name
        if not name or out_path.suffix.lower() != allowed_suffix or not out_path.stem or name.startswith("."):
            return None
        if _has_unsafe_char(str(out_path)):
            return None

        cwd_unres = Path.cwd()
        cwd_resolved = cwd_unres.resolve(strict=True)

        if allowed_base_dir is None:
            if out_path.is_absolute():
                return None
            base_resolved = cwd_resolved
            rel_path = out_path
        else:
            if ".." in allowed_base_dir.parts:
                return None
            if allowed_base_dir.is_symlink() or not allowed_base_dir.exists() or not allowed_base_dir.is_dir():
                return None
            base_resolved = allowed_base_dir.resolve(strict=True)
            out_abs_unres = out_path if out_path.is_absolute() else (cwd_unres / out_path)
            base_abs_unres = allowed_base_dir if allowed_base_dir.is_absolute() else (cwd_unres / allowed_base_dir)
            rel_path: Optional[Path] = None
            try:
                rel_path = out_abs_unres.relative_to(base_abs_unres)
            except ValueError:
                try:
                    rel_path = out_abs_unres.relative_to(base_resolved)
                except ValueError:
                    return None

        if rel_path is None or not rel_path.parts or ".." in rel_path.parts:
            return None

        cur = base_resolved
        for part in rel_path.parts:
            cur = cur / part
            if cur.is_symlink():
                return None

        target_resolved = cur.resolve(strict=False)
        if target_resolved == base_resolved or not target_resolved.is_relative_to(base_resolved):
            return None
        return base_resolved, cur
    except Exception:
        return None


def _validate_output_path(
    out_path: Any,
    *,
    allowed_base_dir: Optional[Path] = None,
    allowed_suffix: str = ".png",
) -> bool:
    """
    ファイルシステム副作用を制限する出力パス検証（既存ファイル上書き一律拒否・ベース存在必須）。
    """
    resolved_pair = _resolve_confined_target(out_path, allowed_base_dir=allowed_base_dir, allowed_suffix=allowed_suffix)
    if resolved_pair is None:
        return False
    _, target_path = resolved_pair
    try:
        if target_path.is_symlink() or target_path.exists():
            return False
    except Exception:
        return False
    return True


# L4 (v2.2.23): _write_stream_exclusive_nofollow に渡せる writer_fn の内部ホワイトリスト。
# 「このモジュール内で、下記の所有関数のローカル関数として定義された素の Python 関数」のみ許可する。
#   - _write_bytes_exclusive_nofollow : 本番経路（固定 bytes 書き出し）
#   - run_v2226_verification_suite    : 自己検証スイート（障害注入用 writer）
_INTERNAL_WRITER_OWNERS: Set[str] = {"_write_bytes_exclusive_nofollow", "run_v2226_verification_suite"}
WRITTEN_FILE_MODE: int = 0o600


def _is_allowed_internal_writer(writer_fn: Any) -> bool:
    if type(writer_fn) is not types.FunctionType:
        return False
    if getattr(writer_fn, "__module__", None) != __name__:
        return False
    owner, sep, _ = writer_fn.__qualname__.partition(".<locals>.")
    if not sep or owner not in _INTERNAL_WRITER_OWNERS:
        return False
    return writer_fn.__code__.co_filename == _is_allowed_internal_writer.__code__.co_filename


_POSIX_DIRFD_WRITE: bool = (
    os.name == "posix"
    and hasattr(os, "O_DIRECTORY")
    and hasattr(os, "O_NOFOLLOW")
    and os.open in os.supports_dir_fd
    and os.mkdir in os.supports_dir_fd
    and os.stat in os.supports_dir_fd
    and os.unlink in os.supports_dir_fd
    and os.stat in os.supports_follow_symlinks
)


# v2.2.26 (H1, Step 1 Windows 実機診断で確定): Windows (非 POSIX) では O_EXCL で作成し開いたままの fd の対象ファイル、
# およびその祖先ディレクトリに対する os.replace / os.rename / os.unlink が OS のオープンハンドル排他ロックにより
# PermissionError (winerror 5 = ERROR_ACCESS_DENIED / 32 = ERROR_SHARING_VIOLATION) で阻止される。
# 自己検証 T97 / T103 / T110 は、POSIX では「置換成立後の事後検出」、非 POSIX では「OS ロックによる置換阻止 + False 返却 +
# 自作成ファイル回収 + donor 無傷 + シンボリックリンク非残置」という別契約をそれぞれ完全条件で検査する。
_OPEN_HANDLE_LOCK_CONTRACT: bool = os.name != "posix"
OPEN_HANDLE_LOCK_WINERRORS: Tuple[int, ...] = (5, 32)


def _is_open_handle_lock_error(exc: Any) -> bool:
    """非 POSIX 契約: 書き込み中の置換操作が OS のオープンハンドルロックで阻止されたことを示す例外か。"""
    return isinstance(exc, PermissionError) and getattr(exc, "winerror", None) in OPEN_HANDLE_LOCK_WINERRORS


def _t104_environment_supported() -> bool:
    """T104 (fchmod 権限緩和検出) の前提。満たさない環境では T104 は PASS ではなく SKIP と報告する。"""
    return os.name == "posix" and hasattr(os, "fchmod")


def _close_fds(fds: List[int]) -> None:
    for f in reversed(fds):
        try:
            os.close(f)
        except OSError:
            pass


def _open_dir_chain_nofollow(base_resolved: Path, dir_parts: Tuple[str, ...], *, create: bool) -> List[int]:
    """
    L4 (v2.2.24, POSIX): base_resolved から各ディレクトリ要素を O_DIRECTORY|O_NOFOLLOW で dir_fd 相対に開く。
    途中にシンボリックリンクがあれば OSError（ELOOP/ENOTDIR）。create=True のとき不足要素は 0o700 で作成する。
    """
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    fds: List[int] = [os.open(str(base_resolved), flags)]
    try:
        for part in dir_parts:
            try:
                nfd = os.open(part, flags, dir_fd=fds[-1])
            except FileNotFoundError:
                if not create:
                    raise
                os.mkdir(part, 0o700, dir_fd=fds[-1])
                nfd = os.open(part, flags, dir_fd=fds[-1])
            fds.append(nfd)
    except BaseException:
        _close_fds(fds)
        raise
    return fds


def _fd_ids(fds: List[int]) -> List[Tuple[int, int]]:
    out: List[Tuple[int, int]] = []
    for f in fds:
        st = os.fstat(f)
        out.append((st.st_dev, st.st_ino))
    return out


def _path_components_are_real(base_resolved: Path, rel_parts: Tuple[str, ...], final_parent: Path) -> bool:
    """L4 (v2.2.24): base_resolved から final_target までの全構成要素が非シンボリックリンクで、親の実体が境界内か。"""
    if base_resolved.is_symlink():
        return False
    cur = base_resolved
    for part in rel_parts:
        cur = cur / part
        if cur.is_symlink():
            return False
    parent_now = cur.parent.resolve(strict=True)
    return parent_now == final_parent and parent_now.is_relative_to(base_resolved)


def _unlink_if_same_inode(target: Path, created_id: Optional[Tuple[int, int]]) -> None:
    """J4 / K4: 同一 (st_dev, st_ino) かつ非シンボリックリンクの場合のみ自分の作成ファイルを回収する。"""
    if created_id is None:
        return
    try:
        st_path = os.lstat(str(target))
        if not stat.S_ISLNK(st_path.st_mode) and (st_path.st_dev, st_path.st_ino) == created_id:
            os.unlink(str(target))
    except OSError:
        pass


def _verify_written_target(
    fd: int,
    target: Path,
    created_id: Tuple[int, int],
    *,
    base_resolved: Optional[Path] = None,
    rel_parts: Optional[Tuple[str, ...]] = None,
    final_parent: Optional[Path] = None,
    dir_ids: Optional[List[Tuple[int, int]]] = None,
    leaf_fd: Optional[int] = None,
) -> bool:
    """
    L4: 成功パスの事後検証。fstat(fd) と target エントリが同一 (st_dev, st_ino) の通常ファイルで、
    非シンボリックリンク・ハードリンク数 1・POSIX では 0o600 であることを要求する。
    【v2.2.24】さらに base_resolved から target までの全パス構成要素が非シンボリックリンクであること、
    target.parent.resolve(strict=True) が書き込み前に確定した final_parent と一致し境界内であることを再検証する。
    POSIX dir_fd モードでは、ディレクトリ連鎖を O_DIRECTORY|O_NOFOLLOW で再度たどり、各ディレクトリの
    (st_dev, st_ino) が書き込み前と一致し、そのリーフに自分の inode が存在することも要求する。
    """
    st_fd = os.fstat(fd)
    if leaf_fd is not None:
        st_entry = os.stat(target.name, dir_fd=leaf_fd, follow_symlinks=False)
    else:
        st_entry = os.lstat(str(target))
    st_path = os.lstat(str(target))
    for st in (st_entry, st_path):
        if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
            return False
        if (st.st_dev, st.st_ino) != created_id:
            return False
    if not stat.S_ISREG(st_fd.st_mode) or (st_fd.st_dev, st_fd.st_ino) != created_id:
        return False
    if st_fd.st_nlink != 1:
        return False
    if os.name == "posix":
        if stat.S_IMODE(st_fd.st_mode) != WRITTEN_FILE_MODE or stat.S_IMODE(st_path.st_mode) != WRITTEN_FILE_MODE:
            return False
    if base_resolved is not None and rel_parts is not None and final_parent is not None:
        if not _path_components_are_real(base_resolved, rel_parts, final_parent):
            return False
    if dir_ids is not None and base_resolved is not None and rel_parts is not None:
        chain = _open_dir_chain_nofollow(base_resolved, tuple(rel_parts[:-1]), create=False)
        try:
            if _fd_ids(chain) != dir_ids:
                return False
            st_again = os.stat(target.name, dir_fd=chain[-1], follow_symlinks=False)
            if stat.S_ISLNK(st_again.st_mode) or (st_again.st_dev, st_again.st_ino) != created_id:
                return False
        finally:
            _close_fds(chain)
    return True


def _write_stream_exclusive_nofollow(
    out_path: Path,
    writer_fn: Callable[[BinaryIO], None],
    *,
    allowed_base_dir: Optional[Path] = None,
    allowed_suffix: str = ".png",
) -> bool:
    """
    内部専用（非公開 API）の排他ストリーム書き込み器 (I2 / I3 / J4 / J5 / K4 / L4):
    【脅威モデルと設計前提 (K4 / L4)】
      - writer_fn は実行時に内部ホワイトリスト (_is_allowed_internal_writer) で検査し、
        本モジュール内の所有関数（_write_bytes_exclusive_nofollow / 自己検証スイート）のローカル関数
        以外は書き込み前に False を返す（docstring 宣言だけに頼らない）。
      - 成功パス (L4): writer_fn が正常復帰した後も、fstat(fd) と target の (st_dev, st_ino) 一致、
        非シンボリックリンク・通常ファイル・ハードリンク数 1・S_IMODE == 0o600 を検証する。
      - v2.2.24: 中間ディレクトリの差し替え（sub -> sub_real + シンボリックリンク等）も検出する。
        POSIX では O_DIRECTORY|O_NOFOLLOW の dir_fd 連鎖でディレクトリ作成・ファイル作成を行い、
        事後に連鎖を再度たどってディレクトリ inode の不変性を確認する。非 POSIX ではパスベースで
        全構成要素の非シンボリックリンクと親の実体一致を再検証する。
        v2.2.26 (H1): Windows では開いた fd の対象・祖先ディレクトリへの replace/rename/unlink 自体が OS の
        オープンハンドルロック (PermissionError, winerror 5/32) で阻止され、writer_fn の例外として False が返り、
        自作成ファイルは回収される（Windows 実機 CI で確認。置換が成立した後の Windows 上の事後検証経路は
        OS が置換を許さないため実行されない）。
      - 失敗時の回収: 自分が O_EXCL で作成した inode がエントリに残っている場合のみ unlink する
        （POSIX dir_fd モードでは作成時のディレクトリ fd 基準）。外部プロセスや writer_fn により置換された
        別 inode のファイル（donor 等）は削除しないが、成功としても扱わない。
      - 限界: Python では同一プロセス内の悪意あるコードを完全には隔離できない（globals / __qualname__ を偽装した
        関数生成等でホワイトリストは迂回可能）。ホワイトリストは誤用防止の実行時制約であり、最終防壁は事後検証である。
    """
    if not callable(writer_fn) or not _is_allowed_internal_writer(writer_fn):
        return False
    resolved_pair = _resolve_confined_target(out_path, allowed_base_dir=allowed_base_dir, allowed_suffix=allowed_suffix)
    if resolved_pair is None:
        return False
    base_resolved, target_path = resolved_pair
    try:
        rel_parts = target_path.relative_to(base_resolved).parts
        if not rel_parts:
            return False
        if _POSIX_DIRFD_WRITE:
            return _write_exclusive_posix_dirfd(base_resolved, tuple(rel_parts), writer_fn)
        return _write_exclusive_pathbased(base_resolved, tuple(rel_parts), writer_fn)
    except Exception:
        return False


def _run_writer_and_verify(fd: int, writer_fn: Callable[[BinaryIO], None], verify: Callable[[], bool]) -> bool:
    if hasattr(os, "fchmod"):
        os.fchmod(fd, WRITTEN_FILE_MODE)  # umask に依存せず 0o600 を確定させる
    # closefd=False: writer_fn が fp.close() しても fd の所有権は本関数側に残し、事後検証に使う
    fp = os.fdopen(fd, "wb", closefd=False)
    try:
        writer_fn(fp)
        if not fp.closed:
            fp.flush()
    finally:
        fp.close()
    return verify()


def _write_exclusive_posix_dirfd(base_resolved: Path, rel_parts: Tuple[str, ...], writer_fn: Callable[[BinaryIO], None]) -> bool:
    dir_parts, name = rel_parts[:-1], rel_parts[-1]
    fds = _open_dir_chain_nofollow(base_resolved, dir_parts, create=True)
    leaf = fds[-1]
    fd: Optional[int] = None
    created_id: Optional[Tuple[int, int]] = None
    success = False
    try:
        dir_ids = _fd_ids(fds)
        final_parent = base_resolved.joinpath(*dir_parts).resolve(strict=True)
        st_parent = os.stat(str(final_parent))
        if (st_parent.st_dev, st_parent.st_ino) != dir_ids[-1] or not final_parent.is_relative_to(base_resolved):
            return False
        final_target = final_parent / name
        try:
            os.stat(name, dir_fd=leaf, follow_symlinks=False)
            return False  # 既存エントリ（ファイル・リンク・ディレクトリ）は一律拒否
        except FileNotFoundError:
            pass
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
        fd = os.open(name, flags, WRITTEN_FILE_MODE, dir_fd=leaf)
        st_fd = os.fstat(fd)
        created_id = (st_fd.st_dev, st_fd.st_ino)
        cid = created_id
        success = _run_writer_and_verify(
            fd, writer_fn,
            lambda: _verify_written_target(
                fd, final_target, cid, base_resolved=base_resolved, rel_parts=rel_parts,  # type: ignore[arg-type]
                final_parent=final_parent, dir_ids=dir_ids, leaf_fd=leaf,
            ),
        )
    except Exception:
        success = False
    finally:
        if fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass
        if not success and created_id is not None:
            try:
                st_e = os.stat(name, dir_fd=leaf, follow_symlinks=False)
                if not stat.S_ISLNK(st_e.st_mode) and (st_e.st_dev, st_e.st_ino) == created_id:
                    os.unlink(name, dir_fd=leaf)
            except OSError:
                pass
        _close_fds(fds)
    return success


def _write_exclusive_pathbased(base_resolved: Path, rel_parts: Tuple[str, ...], writer_fn: Callable[[BinaryIO], None]) -> bool:
    """非 POSIX（dir_fd 非対応）向けのパスベース経路。v2.2.23 の手順 + v2.2.24 の構成要素再検証。
    v2.2.26 (H1): 防御ロジックは不変。Windows では書き込み中の置換が OS ロックで阻止される（_OPEN_HANDLE_LOCK_CONTRACT）。"""
    cur = base_resolved
    for dir_part in rel_parts[:-1]:
        cur = cur / dir_part
        if cur.is_symlink():
            return False
        if cur.exists():
            if not cur.is_dir():
                return False
        else:
            cur.mkdir(mode=0o700, exist_ok=False)
        if cur.is_symlink() or not cur.resolve(strict=True).is_relative_to(base_resolved):
            return False

    final_parent = cur.resolve(strict=True)
    if not final_parent.is_relative_to(base_resolved):
        return False
    final_target = final_parent / rel_parts[-1]
    if final_target.is_symlink() or final_target.exists():
        return False

    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    if hasattr(os, "O_BINARY"):
        flags |= os.O_BINARY

    fd = os.open(str(final_target), flags, WRITTEN_FILE_MODE)
    created_id: Optional[Tuple[int, int]] = None
    success = False
    try:
        st_fd = os.fstat(fd)
        created_id = (st_fd.st_dev, st_fd.st_ino)
        cid = created_id
        success = _run_writer_and_verify(
            fd, writer_fn,
            lambda: _verify_written_target(
                fd, final_target, cid, base_resolved=base_resolved, rel_parts=rel_parts, final_parent=final_parent,
            ),
        )
    except Exception:
        success = False
    finally:
        try:
            os.close(fd)
        except OSError:
            pass
    if not success:
        _unlink_if_same_inode(final_target, created_id)
    return success


def _write_bytes_exclusive_nofollow(
    out_path: Path,
    payload: bytes,
    *,
    allowed_base_dir: Optional[Path] = None,
    allowed_suffix: str = ".png",
) -> bool:
    if type(payload) is not bytes:
        return False

    def _write_all(fp: BinaryIO) -> None:
        fp.write(payload)

    return _write_stream_exclusive_nofollow(
        out_path,
        _write_all,
        allowed_base_dir=allowed_base_dir,
        allowed_suffix=allowed_suffix,
    )


MAX_LEDGER_REGIMES: int = 100


def _strip_private_regime_keys(item: Dict[str, Any]) -> Dict[str, Any]:
    """simulate_corridor_regime() の戻り値から非 JSON の私有キー (_spec / _arrays 等) を剥離する。"""
    return {k: v for k, v in item.items() if not (type(k) is str and k.startswith("_"))}


def try_save_audit_manifest(
    ledger: Dict[str, Any],
    out_path: Path,
    *,
    allowed_base_dir: Optional[Path] = None,
    verified_sim_results: Optional[List[Dict[str, Any]]] = None,
) -> Optional[Dict[str, str]]:
    """
    J1 / L2 対策: 監査マニフェスト JSON を排他・シンボリックリンク非追随・既存上書き拒否
    (O_CREAT|O_EXCL|O_NOFOLLOW) で保存する。
    【L2 入力契約 (v2.2.23)】
      - ledger は JSON 出力用の辞書、verified_sim_results は「証拠」= 剥離前の
        simulate_corridor_regime() 戻り値（_spec / _arrays を含む）のリストであり、両者を分離する。
      - ledger["regimes"] が非空で verified_sim_results が None の場合は None を返し、ファイルを作らない
        （剥離済み辞書だけでは _spec からの再計算照合ができないため）。
      - verified_sim_results が与えられた場合は全件を _validate_regime_ledger_item() で検証し、1 件でも
        失敗すれば None。保存する regimes は呼び出し側の ledger["regimes"] を信用せず、検証済み
        verified_sim_results から内部で私有キーを剥離して再生成する。ledger["regimes"] が欠落・非 list、
        または再生成結果と長さ・内容が一致しない場合も None。
      - v2.2.24: 保存する regimes は呼び出し側 item ではなく、_spec + 格子サイズから再計算した expected を
        剥離したものであり、ledger["regimes"] との照合も _strict_json_equal()（型同一・許容誤差 0）で行う。
        さらに書き出す ledger 全体に _is_strict_json_value() を課す。
    【検証器の責務分離】
      - _validate_plot_item(): PNG 描画に使う 2D/3D 配列・正準格子・描画用要約フィールドのみ。
      - _validate_regime_ledger_item(): マニフェストに記録される全要約フィールド + キー集合の完全一致。
        マニフェスト保存には後者が必須であり、本関数の入口で強制適用する。
    """
    if type(ledger) is not dict:
        return None
    if not _validate_output_path(out_path, allowed_base_dir=allowed_base_dir, allowed_suffix=".json"):
        return None
    try:
        caller_regimes = ledger.get("regimes", _MISSING)
        if verified_sim_results is None:
            if caller_regimes is _MISSING or (type(caller_regimes) is list and len(caller_regimes) == 0):
                final_ledger = ledger
            else:
                return None
        else:
            if type(verified_sim_results) is not list or not (1 <= len(verified_sim_results) <= MAX_LEDGER_REGIMES):
                return None
            regenerated: List[Dict[str, Any]] = []
            for item in verified_sim_results:
                if type(item) is not dict or not _validate_regime_ledger_item(item):
                    return None
                # L2 (v2.2.24): 呼び出し側 item ではなく _spec + 格子サイズから再生成した expected を剥離して保存する
                expected = _recompute_expected_regime(item)
                if expected is None:
                    return None
                regenerated.append(_strip_private_regime_keys(expected))
            if type(caller_regimes) is not list or len(caller_regimes) != len(regenerated):
                return None
            for given, regen in zip(caller_regimes, regenerated):
                if not _strict_json_equal(given, regen):
                    return None
            final_ledger = dict(ledger)
            final_ledger["regimes"] = regenerated

        # L2 (v2.2.24): 書き出す ledger 全体が JSON ネイティブ厳密型のみであること（str サブクラス・numpy 型等を拒否）
        if not _is_strict_json_value(final_ledger):
            return None
        ledger_json = json.dumps(final_ledger, ensure_ascii=True, indent=2, allow_nan=False)
        payload = ledger_json.encode("utf-8")
        if not _write_bytes_exclusive_nofollow(
            out_path,
            payload,
            allowed_base_dir=allowed_base_dir,
            allowed_suffix=".json",
        ):
            return None
        return {
            "path": str(out_path),
            "sha256": hashlib.sha256(payload).hexdigest(),
            "write_mode": "O_CREAT|O_EXCL|O_NOFOLLOW",
        }
    except Exception:
        return None


def _is_finite_real(val: Any) -> bool:
    """
    厳密型 int / float の有限実数判定。
    巨大 int (例: 10**400) に対する float 変換時の OverflowError を False として安全に吸収する。
    """
    t = type(val)
    if t is float:
        return math.isfinite(val)
    if t is int:
        try:
            return math.isfinite(float(val))
        except OverflowError:
            return False
    return False


def _is_strict_bool(val: Any) -> bool:
    return type(val) is bool


def _is_strict_int(val: Any) -> bool:
    return type(val) is int


def _is_exact_str(val: Any) -> bool:
    return type(val) is str


def _is_invisible_mn(code: int) -> bool:
    return (
        code == 0x034F
        or code == 0x17B4
        or code == 0x17B5
        or (0x180B <= code <= 0x180D)
        or code == 0x180F
        or (0xFE00 <= code <= 0xFE0F)
        or (0xE0100 <= code <= 0xE01EF)
    )


def _is_latin_or_symbol_mn(code: int) -> bool:
    if _is_invisible_mn(code):
        return False
    return (0x0300 <= code <= 0x036F) or (0x20D0 <= code <= 0x20FF)


def _is_japanese_kana_mn(code: int) -> bool:
    return code in (0x3099, 0x309A)


def _is_kana_char(ch: str) -> bool:
    code = ord(ch)
    return (0x3041 <= code <= 0x3096) or (0x30A1 <= code <= 0x30FA) or (0x31F0 <= code <= 0x31FF)


def _is_invisible_filler(code: int) -> bool:
    return code in INVISIBLE_FILLER_CODEPOINTS


def _is_jis_japanese_char(ch: str) -> bool:
    """
    JIS X 0213:2004 (標準コーデック euc_jis_2004 単独) に収録された文字かを判定する。
    【仕様限界の明記 (H6)】
    JIS X 0213 収録は「現代日本語での常用漢字」と完全同値ではなく、JIS 収録の
    共有漢字は日本語と中国語を区別できない。本検査は非 JIS の中国語簡体字・拡張漢字
    (例: 龙 U+9F99, 汉 U+6C49) を一次遮断するための構成的フィルタである。
    """
    try:
        ch.encode("euc_jis_2004")
        return True
    except UnicodeEncodeError:
        return False


def _classify_letter_script(ch: str) -> str:
    cat = unicodedata.category(ch)
    if not cat.startswith("L"):
        return "COMMON"
    code = ord(ch)
    if (0x3040 <= code <= 0x30FF) or (0x31F0 <= code <= 0x31FF):
        return "JAPANESE"
    if (
        (0x3400 <= code <= 0x4DBF)
        or (0x4E00 <= code <= 0x9FFF)
        or (0xF900 <= code <= 0xFAFF)
        or (0x20000 <= code <= 0x3FFFF)
    ):
        return "JAPANESE" if _is_jis_japanese_char(ch) else "OTHER:CJK_NON_JIS"
    uname = unicodedata.name(ch, "")
    if "LATIN" in uname:
        return "LATIN"
    if "CYRILLIC" in uname:
        return "CYRILLIC"
    if "GREEK" in uname or "COPTIC" in uname:
        return "GREEK"
    if "HIRAGANA" in uname or "KATAKANA" in uname:
        return "JAPANESE"
    if "CJK" in uname or "IDEOGRAPH" in uname:
        return "JAPANESE" if _is_jis_japanese_char(ch) else "OTHER:CJK_NON_JIS"
    return f"OTHER:{uname.split(' ', 1)[0] if uname else hex(code)}"


def _prev_base_char(s: str, i: int) -> Optional[str]:
    j = i - 1
    while j >= 0 and unicodedata.category(s[j]) == "Mn":
        j -= 1
    return s[j] if j >= 0 else None


def _is_japanese_letter(ch: Optional[str]) -> bool:
    return ch is not None and unicodedata.category(ch).startswith("L") and _classify_letter_script(ch) == "JAPANESE"


def _has_description_homoglyph_risk(s: str) -> bool:
    """
    K3 / L3 対策: description に対するホモグリフ・互換文字・非許可スクリプト検査。
      - 互換文字 (NFKC != NFC) の拒否対象から、description 用 allowlist の全角約物
        （（ ） ： ； ！ ？ ， ． ～ … ‥）だけを除外する。全角英数（Ｍ, １ 等）や
        英字・数字へ互換変換される文字（Ⅳ, ℃ 等）は従来どおり拒否する（L3）。
      - 日本語の通常約物（、。「」『』〜 ― 【】〔〕〈〉《》※）は allowlist で許可する。
      - 中黒「・」(U+30FB) は前後がともに JAPANESE 文字の場合のみ許可する
        （カロン・モデル は許可、Psi・inv や A・B は識別子ポリシーと揃えて拒否）。
      - キリル/ギリシャ等の非 {LATIN, JAPANESE} スクリプト、無条件 CJK 混同文字、
        クロススクリプト/過剰スタック Mn は従来どおり拒否する。
      - L5 の「数字直接隣接 CJK」規則は識別子専用であり、description には適用しない
        （第1章 や 310 K のような自然文を壊さないため）。
    """
    if not s:
        return False
    residual = "".join(ch for ch in s if ch not in DESCRIPTION_ALLOWED_FULLWIDTH_PUNCTUATION)
    if unicodedata.normalize("NFKC", residual) != unicodedata.normalize("NFC", residual):
        return True

    scripts: Set[str] = set()
    prev_base_script: Optional[str] = None
    prev_base_is_kana: bool = False
    consecutive_mn: int = 0

    for i, ch in enumerate(s):
        if ch in LATIN_CONFUSABLE_NON_LATIN or ch in UNCONDITIONAL_CJK_CONFUSABLES:
            return True
        code = ord(ch)
        cat = unicodedata.category(ch)
        if cat.startswith("L"):
            consecutive_mn = 0
            sc = _classify_letter_script(ch)
            if sc != "COMMON":
                scripts.add(sc)
            prev_base_script = sc
            prev_base_is_kana = (sc == "JAPANESE" and _is_kana_char(ch))
        elif cat == "Mn":
            consecutive_mn += 1
            if prev_base_script == "LATIN":
                if not _is_latin_or_symbol_mn(code) or consecutive_mn > MAX_CONSECUTIVE_MN:
                    return True
            elif prev_base_script == "JAPANESE" and prev_base_is_kana:
                if not _is_japanese_kana_mn(code) or consecutive_mn > MAX_CONSECUTIVE_JP_MN:
                    return True
            else:
                return True
        else:
            consecutive_mn = 0
            prev_base_script = None
            prev_base_is_kana = False
            if 0x20 <= code <= 0x7E:
                continue
            if ch == KATAKANA_MIDDLE_DOT:
                nxt = s[i + 1] if i + 1 < len(s) else None
                if not (_is_japanese_letter(_prev_base_char(s, i)) and _is_japanese_letter(nxt)):
                    return True
                continue
            if ch in DESCRIPTION_ALLOWED_PUNCTUATION:
                continue
            return True

    return not scripts.issubset(ALLOWED_IDENTIFIER_SCRIPTS)


def _has_japanese_ascii_alnum_contact(s: str) -> bool:
    """
    L5 (v2.2.24, 列挙に依らない一般規則・識別子専用): JAPANESE 文字と ASCII 英数字（および LATIN 文字）の間は
    1 個以上の '_' だけで区切らなければならない。直接隣接（目A1, 目1, A目）または '_' 以外の区切り
    （空白・ハイフン・中黒・その他の約物: 目 1, 目-1, 目・1, Psi 目）を挟んで接していれば True（TAMPER）。
      - 結合文字 (Mn) は直前の基底文字に属するものとして無視する。
      - '_' と他の区切りが混在する場合（目_-1）も '_' のみではないため True。
      - JAPANESE 同士・LATIN 同士の区切りは本規則の対象外（カロン・モデル, Psi inv は本規則では通過）。
      - description には適用しない。
    """
    prev_cls: Optional[str] = None
    gap: List[str] = []
    for ch in s:
        cat = unicodedata.category(ch)
        if cat == "Mn":
            continue
        if ("0" <= ch <= "9") or ("A" <= ch <= "Z") or ("a" <= ch <= "z"):
            cls = "ALNUM"
        elif cat.startswith("L"):
            sc = _classify_letter_script(ch)
            cls = "ALNUM" if sc == "LATIN" else ("JAPANESE" if sc == "JAPANESE" else "OTHER")
        else:
            gap.append(ch)
            continue
        if {prev_cls, cls} == {"ALNUM", "JAPANESE"} and not (gap and all(g == "_" for g in gap)):
            return True
        prev_cls = cls
        gap = []
    return False


def _has_homoglyph_or_compat_risk(s: str) -> bool:
    if unicodedata.normalize("NFKC", s) != unicodedata.normalize("NFC", s):
        return True
    # L5: 数字と直接隣接する JAPANESE 文字を列挙に依らず一律遮断する（識別子専用）
    # L5 (v2.2.24/v2.2.25): JAPANESE と ASCII 英数字/LATIN の間は '_' のみで区切る（直接隣接・他の区切りは TAMPER）。
    # 数字との直接隣接（目1）も本規則に包含される（v2.2.25 で旧 _has_digit_adjacent_japanese を統合）。
    if _has_japanese_ascii_alnum_contact(s):
        return True

    scripts: Set[str] = set()
    has_latin = False
    has_contextual_jp_confusable = False
    has_jp_punct = False
    has_non_confusable_jp = False

    in_jp_cluster = False
    cluster_has_non_confusable = False
    cluster_has_confusable = False
    cluster_touched_digit = False

    prev_base_script: Optional[str] = None
    prev_base_is_kana: bool = False
    prev_was_ascii_digit: bool = False
    consecutive_mn: int = 0

    def _cluster_invalid() -> bool:
        if not in_jp_cluster:
            return False
        if not cluster_has_non_confusable:
            return True
        if cluster_has_confusable and cluster_touched_digit:
            return True
        return False

    for ch in s:
        if ch in LATIN_CONFUSABLE_NON_LATIN or ch in UNCONDITIONAL_CJK_CONFUSABLES:
            return True

        code = ord(ch)
        cat = unicodedata.category(ch)

        if cat.startswith("L"):
            consecutive_mn = 0
            sc = _classify_letter_script(ch)
            if sc != "COMMON":
                scripts.add(sc)
            if sc == "LATIN":
                has_latin = True

            prev_base_script = sc
            prev_base_is_kana = (sc == "JAPANESE" and _is_kana_char(ch))

            if sc == "JAPANESE":
                if not in_jp_cluster:
                    in_jp_cluster = True
                    cluster_has_non_confusable = False
                    cluster_has_confusable = False
                    cluster_touched_digit = prev_was_ascii_digit
                if ch in CONTEXTUAL_JAPANESE_CONFUSABLES:
                    cluster_has_confusable = True
                    has_contextual_jp_confusable = True
                elif cat == "Lo" and ch not in JAPANESE_NON_ANCHOR_MARKS:
                    cluster_has_non_confusable = True
                    has_non_confusable_jp = True
            else:
                if _cluster_invalid():
                    return True
                in_jp_cluster = False
                cluster_has_non_confusable = False
                cluster_has_confusable = False
                cluster_touched_digit = False

            prev_was_ascii_digit = False
        elif cat == "Mn":
            consecutive_mn += 1
            if prev_base_script == "LATIN":
                if not _is_latin_or_symbol_mn(code) or consecutive_mn > MAX_CONSECUTIVE_MN:
                    return True
            elif prev_base_script == "JAPANESE" and prev_base_is_kana:
                if not _is_japanese_kana_mn(code) or consecutive_mn > MAX_CONSECUTIVE_JP_MN:
                    return True
            else:
                return True
            prev_was_ascii_digit = False
        else:
            is_ascii_digit = (0x30 <= code <= 0x39)
            if in_jp_cluster:
                if is_ascii_digit:
                    cluster_touched_digit = True
                if _cluster_invalid():
                    return True
                in_jp_cluster = False
                cluster_has_non_confusable = False
                cluster_has_confusable = False
                cluster_touched_digit = False

            consecutive_mn = 0
            prev_base_script = None
            prev_base_is_kana = False
            prev_was_ascii_digit = is_ascii_digit

            if 0x20 <= code <= 0x7E:
                continue
            if ch in ALLOWED_JAPANESE_PUNCTUATION:
                has_jp_punct = True
                continue
            return True

    if _cluster_invalid():
        return True

    if not scripts.issubset(ALLOWED_IDENTIFIER_SCRIPTS):
        return True

    if has_latin and has_contextual_jp_confusable:
        return True

    if has_jp_punct and (has_latin or not has_non_confusable_jp):
        return True

    return False


def _has_unsafe_char(s: str) -> bool:
    for ch in s:
        code = ord(ch)
        cat = unicodedata.category(ch)
        if (
            code < 32
            or (127 <= code <= 159)
            or code == 0x2028
            or code == 0x2029
            or (0xD800 <= code <= 0xDFFF)
            or cat in UNSAFE_UNICODE_CATEGORIES
            or (cat == "Zs" and ch != " ")
            or (cat == "Mn" and _is_invisible_mn(code))
            or _is_invisible_filler(code)
        ):
            return True
    try:
        s.encode("utf-8")
    except UnicodeEncodeError:
        return True
    return False


def _is_safe_exact_str(
    val: Any,
    *,
    allow_empty: bool = False,
    require_non_blank: bool = False,
    max_len: int = MAX_NAME_LEN,
    forbid_homoglyph: bool = False,
    forbid_description_homoglyph: bool = False,
    forbid_edge_whitespace: Optional[bool] = None,
) -> bool:
    if not _is_exact_str(val):
        return False
    if len(val) > max_len:
        return False
    if not allow_empty and len(val) == 0:
        return False
    if require_non_blank and not val.strip():
        return False
    edge_check = forbid_homoglyph if forbid_edge_whitespace is None else forbid_edge_whitespace
    if edge_check and val != val.strip():
        return False
    if _has_unsafe_char(val):
        return False
    if forbid_homoglyph and _has_homoglyph_or_compat_risk(val):
        return False
    if forbid_description_homoglyph and _has_description_homoglyph_risk(val):
        return False
    return True


def _is_valid_time_field(val: Any) -> bool:
    if _is_exact_str(val):
        return val == "inf"
    return _is_finite_real(val) and float(val) >= 0.0


def _escape_matplotlib_text(s: str) -> str:
    return s.replace("$", r"\$")


@dataclass(frozen=True)
class TelemetryMetrics:
    perturbation_delta: float
    epsilon_k: float
    theta_ph: float
    tau_noise: float
    tost_l95: float
    snr_0: float
    gamma_min: float
    elapsed_tau: float
    eta_resolution: float
    g_passive_floor: float = 0.05
    probe_beta: float = 1.0
    eta_clone_floor: float = 0.794
    v_min_nats: float = 0.05
    delta_t: float = 1.0
    delta_t_min: float = 0.10
    delta_t_max: float = 46.1

    def _read_fields(self) -> Tuple[bool, List[str], Dict[str, Any]]:
        names = (
            "perturbation_delta", "epsilon_k", "theta_ph", "tau_noise",
            "tost_l95", "snr_0", "gamma_min", "elapsed_tau",
            "eta_resolution", "g_passive_floor", "probe_beta",
            "eta_clone_floor", "v_min_nats", "delta_t", "delta_t_min", "delta_t_max",
        )
        missing: List[str] = []
        values: Dict[str, Any] = {}
        for k in names:
            ok, v = _safe_getattr(self, k)
            if not ok:
                missing.append(k)
                values[k] = math.nan
            else:
                values[k] = v
        return (len(missing) == 0), missing, values

    def normalized_perturbation(self) -> float:
        ok, _, vals = self._read_fields()
        if not ok:
            return math.nan
        p_d, eps_k = vals["perturbation_delta"], vals["epsilon_k"]
        if not (_is_finite_real(p_d) and _is_finite_real(eps_k)):
            return math.nan
        if eps_k <= 0.0:
            return math.inf
        return float(p_d) / float(eps_k)

    def probe_gain(self) -> float:
        ok, _, vals = self._read_fields()
        if not ok:
            return math.nan
        g0, beta = vals["g_passive_floor"], vals["probe_beta"]
        if not (_is_finite_real(g0) and _is_finite_real(beta) and 0.0 <= g0 <= 1.0 and 0.0 < beta <= MAX_PROBE_BETA):
            return math.nan
        u = self.normalized_perturbation()
        if math.isnan(u):
            return math.nan
        u_clamped = 0.0 if math.isinf(u) and u < 0.0 else min(max(0.0, u), 1.0)
        return float(g0) + (1.0 - float(g0)) * (u_clamped ** float(beta))

    def thermal_snr_upper_bound(self) -> float:
        ok, _, vals = self._read_fields()
        if not ok:
            return math.nan
        s0, gmin, tau = vals["snr_0"], vals["gamma_min"], vals["elapsed_tau"]
        if not (_is_finite_real(s0) and _is_finite_real(gmin) and _is_finite_real(tau)):
            return math.nan
        if not (0.0 <= s0 <= MAX_SNR_0 and 0.0 <= gmin <= MAX_GAMMA_MIN and 0.0 <= tau <= MAX_ELAPSED_TAU):
            return math.nan
        gain = self.probe_gain()
        if math.isnan(gain):
            return math.nan
        return float(s0) * gain * math.exp(-2.0 * float(gmin) * float(tau))

    def channel_max_eta(self) -> float:
        snr = self.thermal_snr_upper_bound()
        if math.isnan(snr):
            return math.nan
        if math.isinf(snr) and snr > 0.0:
            return 1.0
        if snr <= 0.0:
            return 0.0
        return snr / (1.0 + snr)

    def required_snr_for_clone(self) -> float:
        ok, _, vals = self._read_fields()
        if not ok:
            return math.nan
        ec = vals["eta_clone_floor"]
        if not (_is_finite_real(ec) and 0.0 < ec < 1.0):
            return math.nan
        return float(ec) / (1.0 - float(ec))

    def privacy_residual_vq(self) -> float:
        ok, _, vals = self._read_fields()
        if not ok:
            return math.nan
        eta = vals["eta_resolution"]
        if not _is_finite_real(eta) or eta < 0.0:
            return math.nan
        if eta == 0.0:
            return math.inf
        if eta >= 1.0:
            return 0.0
        return -0.5 * math.log(float(eta))

    def eta_collapse_ceiling(self) -> float:
        ok, _, vals = self._read_fields()
        if not ok:
            return math.nan
        vmin = vals["v_min_nats"]
        if not (_is_finite_real(vmin) and 0.0 <= vmin <= MAX_V_MIN_NATS):
            return math.nan
        return min(1.0, math.exp(-2.0 * float(vmin)))

    def audit_split(self) -> Tuple[List[str], List[str]]:
        epistemic_failures: List[str] = []
        structural_failures: List[str] = []

        all_present, missing_keys, field_map = self._read_fields()
        if not all_present:
            structural_failures.append(f"Missing required TelemetryMetrics attributes: {','.join(missing_keys)}.")

        non_finite_keys: Set[str] = set(missing_keys)
        for fname, fval in field_map.items():
            if fname in non_finite_keys:
                continue
            if not _is_finite_real(fval):
                non_finite_keys.add(fname)
                structural_failures.append(
                    f"Non-finite, overflow, or non-exact metric '{fname}' of type {type(fval).__name__}."
                )

        def _ok(*names: str) -> bool:
            return all(n not in non_finite_keys for n in names)

        if _ok("snr_0") and not (0.0 <= field_map["snr_0"] <= MAX_SNR_0):
            structural_failures.append(f"Invalid snr_0={float(field_map['snr_0'])} (must be in [0, {MAX_SNR_0}]).")
        if _ok("gamma_min") and not (0.0 <= field_map["gamma_min"] <= MAX_GAMMA_MIN):
            structural_failures.append(f"Invalid gamma_min={float(field_map['gamma_min'])} (must be in [0, {MAX_GAMMA_MIN}]).")
        if _ok("elapsed_tau") and not (0.0 <= field_map["elapsed_tau"] <= MAX_ELAPSED_TAU):
            structural_failures.append(f"Invalid elapsed_tau={float(field_map['elapsed_tau'])} (must be in [0, {MAX_ELAPSED_TAU}]).")
        if _ok("epsilon_k") and not (0.0 < field_map["epsilon_k"] <= MAX_EPSILON_K):
            structural_failures.append(f"Invalid epsilon_k={float(field_map['epsilon_k'])} (must be in (0, {MAX_EPSILON_K}]).")
        if _ok("perturbation_delta") and not (0.0 <= field_map["perturbation_delta"] <= MAX_PERTURBATION_DELTA):
            structural_failures.append(
                f"Invalid perturbation_delta={float(field_map['perturbation_delta'])} (must be in [0, {MAX_PERTURBATION_DELTA}])."
            )
        if _ok("theta_ph") and abs(float(field_map["theta_ph"])) > MAX_THETA_PH:
            structural_failures.append(f"Invalid theta_ph={float(field_map['theta_ph'])} (must satisfy |theta_ph| <= {MAX_THETA_PH}).")
        if _ok("tau_noise") and not (0.0 <= field_map["tau_noise"] <= MAX_TAU_NOISE):
            structural_failures.append(f"Invalid tau_noise={float(field_map['tau_noise'])} (must be in [0, {MAX_TAU_NOISE}]).")
        if _ok("tost_l95") and abs(float(field_map["tost_l95"])) > MAX_TOST_L95:
            structural_failures.append(f"Invalid tost_l95={float(field_map['tost_l95'])} (must satisfy |tost_l95| <= {MAX_TOST_L95}).")
        if _ok("eta_resolution") and not (0.0 < field_map["eta_resolution"] <= 1.0):
            structural_failures.append(
                f"Invalid eta_resolution={float(field_map['eta_resolution'])} (must be in (0, 1])."
            )
        if _ok("v_min_nats") and not (0.0 <= field_map["v_min_nats"] <= MAX_V_MIN_NATS):
            structural_failures.append(
                f"Invalid v_min_nats={float(field_map['v_min_nats'])} (must be in [0, {MAX_V_MIN_NATS}])."
            )
        if _ok("g_passive_floor") and not (0.0 <= field_map["g_passive_floor"] <= 1.0):
            structural_failures.append(
                f"Invalid g_passive_floor={float(field_map['g_passive_floor'])} (must be in [0, 1])."
            )
        if _ok("probe_beta") and not (0.0 < field_map["probe_beta"] <= MAX_PROBE_BETA):
            structural_failures.append(
                f"Invalid probe_beta={float(field_map['probe_beta'])} (must be in (0, {MAX_PROBE_BETA}])."
            )
        if _ok("eta_clone_floor") and not (0.0 < field_map["eta_clone_floor"] < 1.0):
            structural_failures.append(
                f"Invalid eta_clone_floor={float(field_map['eta_clone_floor'])} (must be in (0, 1))."
            )
        if _ok("delta_t_min", "delta_t_max") and not (0.0 < field_map["delta_t_min"] <= field_map["delta_t_max"] <= MAX_DELTA_T):
            structural_failures.append(
                f"Invalid window bounds [{float(field_map['delta_t_min'])}, {float(field_map['delta_t_max'])}] (max {MAX_DELTA_T})."
            )

        if _ok("delta_t"):
            dt = float(field_map["delta_t"])
            if not (0.0 < dt <= MAX_DELTA_T):
                structural_failures.append(f"Ill-posed temporal window ΔT={dt} (must be in (0, {MAX_DELTA_T}]).")
            elif _ok("delta_t_min", "delta_t_max") and 0.0 < field_map["delta_t_min"] <= field_map["delta_t_max"] <= MAX_DELTA_T:
                if not (field_map["delta_t_min"] <= dt <= field_map["delta_t_max"]):
                    epistemic_failures.append(
                        f"ΔT={dt:.3f}s outside viable temporal corridor "
                        f"[{float(field_map['delta_t_min']):.3f}, {float(field_map['delta_t_max']):.3f}]s."
                    )

        if (
            _ok("v_min_nats", "eta_resolution")
            and 0.0 <= field_map["v_min_nats"] <= MAX_V_MIN_NATS
            and 0.0 < field_map["eta_resolution"] <= 1.0
        ):
            eta_max_struct = self.eta_collapse_ceiling()
            vq_val = self.privacy_residual_vq()
            eta_f = float(field_map["eta_resolution"])
            vmin_f = float(field_map["v_min_nats"])
            if eta_f > eta_max_struct + 1e-15 or vq_val < vmin_f - 1e-15:
                structural_failures.append(
                    f"Gestalt collapse boundary ∂B_obs+ breached: η={eta_f:.4f} > "
                    f"η_collapse={eta_max_struct:.4f} (V_Q={vq_val:.4f} < V_min={vmin_f:.4f} nats)."
                )

        if (
            _ok("perturbation_delta", "epsilon_k")
            and 0.0 <= field_map["perturbation_delta"] <= MAX_PERTURBATION_DELTA
            and 0.0 < field_map["epsilon_k"] <= MAX_EPSILON_K
        ):
            u = self.normalized_perturbation()
            if u > 1.0:
                epistemic_failures.append(
                    f"Non-destructive DTCBF breach: u=δ/ε_K={u:.4f} > 1.0 (対象境界維持と非両立)."
                )

        if (
            _ok("snr_0", "gamma_min", "elapsed_tau", "eta_clone_floor", "g_passive_floor", "probe_beta", "perturbation_delta", "epsilon_k")
            and 0.0 <= field_map["snr_0"] <= MAX_SNR_0
            and 0.0 <= field_map["gamma_min"] <= MAX_GAMMA_MIN
            and 0.0 <= field_map["elapsed_tau"] <= MAX_ELAPSED_TAU
            and 0.0 < field_map["eta_clone_floor"] < 1.0
            and 0.0 <= field_map["g_passive_floor"] <= 1.0
            and 0.0 < field_map["probe_beta"] <= MAX_PROBE_BETA
            and 0.0 <= field_map["perturbation_delta"] <= MAX_PERTURBATION_DELTA
            and 0.0 < field_map["epsilon_k"] <= MAX_EPSILON_K
        ):
            snr_val = self.thermal_snr_upper_bound()
            snr_req = self.required_snr_for_clone()
            eta_phys_max = self.channel_max_eta()
            if snr_val < snr_req:
                epistemic_failures.append(
                    f"Thermal SNR below clone floor: SNR(τ)={snr_val:.4f} < SNR_req={snr_req:.4f}."
                )
            if _ok("eta_resolution"):
                eta_f = float(field_map["eta_resolution"])
                if eta_f > eta_phys_max + 1e-12:
                    epistemic_failures.append(
                        f"Claimed η={eta_f:.4f} exceeds physical channel ceiling "
                        f"η_max(u,τ)={eta_phys_max:.4f}."
                    )
                if eta_f < float(field_map["eta_clone_floor"]):
                    epistemic_failures.append(
                        f"Resolution below clone-distinguishability floor: "
                        f"η={eta_f:.4f} < η_clone={float(field_map['eta_clone_floor']):.4f}."
                    )

        if (
            _ok("theta_ph", "tau_noise", "tost_l95")
            and abs(float(field_map["theta_ph"])) <= MAX_THETA_PH
            and 0.0 <= field_map["tau_noise"] <= MAX_TAU_NOISE
            and abs(float(field_map["tost_l95"])) <= MAX_TOST_L95
        ):
            if not (field_map["theta_ph"] > field_map["tau_noise"] and field_map["tost_l95"] > 0.0):
                epistemic_failures.append(
                    f"Noise floor / TOST gate failed: θ*_PH={float(field_map['theta_ph']):.4f}, "
                    f"τ_noise={float(field_map['tau_noise']):.4f}, L95={float(field_map['tost_l95']):.4f}."
                )

        return epistemic_failures, structural_failures


@dataclass(frozen=True)
class LayerIWitnesses:
    w_quot_dd_cka_passed: bool
    w_break_clone_auc: float
    w_break_ssm_rejected: bool
    w_tel: TelemetryMetrics
    w_strat_handler_isolated: bool
    satisfies_b5: bool
    auc_threshold: float = 0.90


@dataclass(frozen=True)
class EvidenceTerm:
    name: str
    level: Level
    access_class: str
    witnesses: LayerIWitnesses
    origin_context: OriginContext = OriginContext.EMPIRICAL_GAMMA_EMP
    is_self_window_family: bool = False


@dataclass(frozen=True)
class PostulateTerm:
    source_name: str
    bridge_axiom_name: str
    hazards: Tuple[str, ...]
    origin_context: OriginContext = OriginContext.AXIOMATIC_GAMMA_BA


@dataclass(frozen=True)
class Query:
    term: Any
    predicate: Any
    target_level: Any
    bridge_axiom_name: Optional[str] = None
    explicit_a2_rejection: Any = False


@dataclass(frozen=True)
class AuditOutcome:
    decision: Decision
    effects: Tuple[Effect, ...]
    return_type: str
    epistemic_failures: Tuple[str, ...] = ()
    structural_failures: Tuple[str, ...] = ()
    structural_hazards: Tuple[str, ...] = ()
    issued_postulate: Optional[PostulateTerm] = None
    public_statement: str = ""
    precedence_code: str = ""  # 内部コード (DECLARED_PRECEDENCE の要素 / HOLD / AXIOM_SHIFT / OK)。v2.2.25: evaluate() は全 outcome で明示設定。公開 Decision は増やさない


ALLOWED_PREDICATES: Set[str] = {
    "Emp", "Bnd", "OpenProxy", "StripWindow", "Onto", "AssertBridgeAxiom"
}


class ClaimFirewallV2226:
    """
    FPCRH / ARTCO 二層ゲート制御 参照型チェッカー (v2.2.26)
    優先順位:
      TAMPER > D6_UNDECLARED > NO_DOWNCAST > D4 > SILENT_ABORT > COLLAPSE > DOMAIN > HOLD > OK
    """

    def _tamper_rejection(self, reason: str, public_msg: str, precedence_code: str = "TAMPER") -> AuditOutcome:
        return AuditOutcome(
            decision=Decision.INVALID_SELF_REF_OR_TAMPER,
            effects=(Effect.ABORT_STRUCT,),
            return_type="⊥ (Tamper / Malformed Input / D6_UNDECLARED / D4 Violation)",
            structural_failures=(reason,),
            public_statement=public_msg,
            precedence_code=precedence_code,
        )

    def _d6_gate(
        self, pred: Any, tlevel: Any, a2_flag: Any, ba_name: Any
    ) -> Tuple[Optional[AuditOutcome], Optional[str]]:
        """Gate D6: AssertBridgeAxiom の宣言検査。拒否時は (D6_UNDECLARED 結果, None)、通過時は (None, 正規化済み公理名)。"""
        if pred == "AssertBridgeAxiom":
            if (
                tlevel != Level.L6
                or not a2_flag
                or not _is_safe_exact_str(ba_name, require_non_blank=True, max_len=MAX_NAME_LEN, forbid_homoglyph=True)
            ):
                return (
                    self._tamper_rejection(
                        "Gate D6 FAIL: Undeclared or malformed AssertBridgeAxiom "
                        "(requires target_level=L6, explicit_a2_rejection=True, trimmed non-blank safe non-homoglyph exact str bridge_axiom_name).",
                        "公理 A2 の明示棄却と有効な橋渡し公理名が宣言されていないため、存在論的規約への移行を遮断しました。",
                        precedence_code="D6_UNDECLARED",
                    ),
                    None,
                )
            if type(ba_name) is str:
                return None, ba_name
        return None, None

    def _postulate_term_tamper(self, term: Any) -> Optional[AuditOutcome]:
        """v2.2.25: PostulateTerm の構造的 TAMPER 検証（属性の存在・型）。NO_DOWNCAST 判定より前に行う。"""
        vals: Dict[str, Any] = {}
        for attr in ("source_name", "bridge_axiom_name", "hazards", "origin_context"):
            ok, v = _safe_getattr(term, attr)
            if not ok:
                return self._tamper_rejection(
                    "Missing required attributes on PostulateTerm.",
                    "必須属性が欠損した規約項を検出したため、評価を遮断しました。",
                )
            vals[attr] = v
        if not (
            _is_safe_exact_str(vals["source_name"], require_non_blank=True, max_len=MAX_NAME_LEN, forbid_homoglyph=True)
            and _is_safe_exact_str(vals["bridge_axiom_name"], require_non_blank=True, max_len=MAX_NAME_LEN, forbid_homoglyph=True)
            and type(vals["hazards"]) is tuple
            and all(_is_safe_exact_str(h, allow_empty=False, max_len=MAX_DESC_LEN) for h in vals["hazards"])  # v2.2.26: 制御文字・空・長さ制限
            and vals["origin_context"] is OriginContext.AXIOMATIC_GAMMA_BA
        ):
            return self._tamper_rejection(
                "Invalid, non-exact or tampered field on PostulateTerm.",
                "規約項の名称・公理名・ハザード・由来コンテキストの整合性が検証できないため、評価を遮断しました。",
            )
        return None

    def evaluate(self, q: Query) -> AuditOutcome:
        if type(q) is not Query:
            return self._tamper_rejection(
                "Strict type check failed on Query.",
                "不正なクエリ構造が検出されたため、評価を遮断しました。",
            )

        ok_pred, pred = _safe_getattr(q, "predicate")
        ok_tlevel, tlevel = _safe_getattr(q, "target_level")
        ok_ba, ba_name = _safe_getattr(q, "bridge_axiom_name")
        ok_a2, a2_flag = _safe_getattr(q, "explicit_a2_rejection")
        ok_term, term = _safe_getattr(q, "term")
        if not (ok_pred and ok_tlevel and ok_ba and ok_a2 and ok_term):
            return self._tamper_rejection(
                "Missing required attributes on Query instance.",
                "必須属性が欠損したクエリ構造を検出したため、評価を遮断しました。",
            )

        if type(tlevel) is not Level:
            return self._tamper_rejection(
                "Strict type check failed on Query.target_level.",
                "不正なクエリ階層が検出されたため、評価を遮断しました。",
            )

        if not _is_safe_exact_str(pred, max_len=MAX_NAME_LEN, forbid_homoglyph=True) or pred not in ALLOWED_PREDICATES:
            return self._tamper_rejection(
                "Invalid, empty, edge-whitespace, oversized, unsafe-char, homoglyph, or non-exact predicate string.",
                "許可されていない、または不正な述語が指定されたため、評価を遮断しました。",
            )

        if not _is_strict_bool(a2_flag):
            return self._tamper_rejection(
                "explicit_a2_rejection must be strict bool.",
                "公理変更フラグの型整合性が検証できないため、評価を遮断しました。",
            )

        if ba_name is not None and not _is_safe_exact_str(ba_name, max_len=MAX_NAME_LEN, forbid_homoglyph=True):
            return self._tamper_rejection(
                "bridge_axiom_name must be safe trimmed non-homoglyph exact str (<= MAX_NAME_LEN) or None.",
                "橋渡し公理名の型・前後空白・長さ・文字安全性またはスクリプト整合性が検証できないため、評価を遮断しました。",
            )

        # v2.2.25: 宣言 TAMPER > D6_UNDECLARED > NO_DOWNCAST > D4 に合わせ、term の構造的 TAMPER 検証を
        #          D6_UNDECLARED 判定・PostulateTerm の NO_DOWNCAST 判定より前に行う。
        if type(term) is PostulateTerm:
            tamper_pt = self._postulate_term_tamper(term)
            if tamper_pt is not None:
                return tamper_pt
            d6_pt, _ = self._d6_gate(pred, tlevel, a2_flag, ba_name)
            if d6_pt is not None:
                return d6_pt
            return AuditOutcome(
                decision=Decision.INVALID_NO_DOWNCAST_VIOLATION,
                precedence_code="NO_DOWNCAST",
                effects=(Effect.ABORT_STRUCT,),
                return_type="⊥ (No-Downcast Violation: PostulateTerm ↛ Γ_emp)",
                structural_failures=(
                    "Gate D6 FAIL (No-Downcast): PostulateTerm cannot be re-entered into "
                    "empirical or proxy predicates.",
                ),
                public_statement="橋渡し公理に基づく形而上学的規約を、実証データや操作代理へ逆流させることはできません。",
            )

        if type(term) is not EvidenceTerm:
            return self._tamper_rejection(
                "Expected exact EvidenceTerm or PostulateTerm.",
                "証拠項の型整合性が検証できないため、評価を遮断しました。",
            )

        ok_orig, orig = _safe_getattr(term, "origin_context")
        ok_name, t_name = _safe_getattr(term, "name")
        ok_acc, t_acc = _safe_getattr(term, "access_class")
        ok_swf, t_swf = _safe_getattr(term, "is_self_window_family")
        ok_lvl, t_lvl = _safe_getattr(term, "level")
        ok_wit, w = _safe_getattr(term, "witnesses")
        if not (ok_orig and ok_name and ok_acc and ok_swf and ok_lvl and ok_wit):
            return self._tamper_rejection(
                "Missing required attributes on EvidenceTerm.",
                "必須属性が欠損した証拠項を検出したため、評価を遮断しました。",
            )

        if type(orig) is not OriginContext:
            return self._tamper_rejection(
                "Invalid origin_context type on EvidenceTerm.",
                "証拠項の由来コンテキスト型が不正であるため、評価を遮断しました。",
            )

        # L1 (v2.2.24/v2.2.25): 宣言 TAMPER > D6_UNDECLARED > NO_DOWNCAST > D4 に合わせ、Γ_BA 由来の
        #             No-Downcast 判定は構造的 TAMPER 検査と D6 検査の後・D4 検査の直前で行う。
        if orig not in (OriginContext.EMPIRICAL_GAMMA_EMP, OriginContext.AXIOMATIC_GAMMA_BA):
            return self._tamper_rejection(
                "Unexpected origin_context on EvidenceTerm.",
                "証拠項の由来コンテキストが不正であるため、評価を遮断しました。",
            )

        if not (
            _is_safe_exact_str(t_name, require_non_blank=True, max_len=MAX_NAME_LEN, forbid_homoglyph=True)
            and _is_safe_exact_str(t_acc, require_non_blank=True, max_len=MAX_NAME_LEN, forbid_homoglyph=True)
            and _is_strict_bool(t_swf)
            and type(t_lvl) is Level
        ):
            return self._tamper_rejection(
                "Invalid, empty, edge-whitespace, oversized, unsafe-char, homoglyph, or non-strict field on EvidenceTerm.",
                "証拠項の名称・アクセス族・予約フラグ・階層の整合性が検証できないため、評価を遮断しました。",
            )

        if type(w) is not LayerIWitnesses:
            return self._tamper_rejection(
                "Tampered or subclassed LayerIWitnesses.",
                "証人オブジェクトの型整合性が検証できないため、評価を遮断しました。",
            )

        ok_q, w_q = _safe_getattr(w, "w_quot_dd_cka_passed")
        ok_auc, w_auc = _safe_getattr(w, "w_break_clone_auc")
        ok_ssm, w_ssm = _safe_getattr(w, "w_break_ssm_rejected")
        ok_tel, w_tel = _safe_getattr(w, "w_tel")
        ok_iso, w_iso = _safe_getattr(w, "w_strat_handler_isolated")
        ok_b5, w_b5 = _safe_getattr(w, "satisfies_b5")
        ok_th, w_th = _safe_getattr(w, "auc_threshold")
        if not (ok_q and ok_auc and ok_ssm and ok_tel and ok_iso and ok_b5 and ok_th):
            return self._tamper_rejection(
                "Missing required attributes on LayerIWitnesses.",
                "必須属性が欠損した証人オブジェクトを検出したため、評価を遮断しました。",
            )

        if type(w_tel) is not TelemetryMetrics:
            return self._tamper_rejection(
                "Tampered or subclassed TelemetryMetrics.",
                "テレメトリオブジェクトの型整合性が検証できないため、評価を遮断しました。",
            )

        if not (
            _is_strict_bool(w_q)
            and _is_strict_bool(w_ssm)
            and _is_strict_bool(w_iso)
            and _is_strict_bool(w_b5)
            and _is_finite_real(w_auc)
            and _is_finite_real(w_th)
        ):
            return self._tamper_rejection(
                "Invalid boolean or non-exact/overflow/non-finite numeric field inside LayerIWitnesses.",
                "証人データの型または数値の有限性が検証できないため、評価を遮断しました。",
            )

        w_auc_f = float(w_auc)
        w_th_f = float(w_th)
        if not (0.0 <= w_auc_f <= 1.0):
            return self._tamper_rejection(
                f"w_break_clone_auc={w_auc_f} out of valid probability range [0, 1].",
                "識別 AUC の値が妥当範囲 [0, 1] 外であるため、証人を拒否しました。",
            )
        if not (0.0 < w_th_f <= 1.0):
            return self._tamper_rejection(
                f"auc_threshold={w_th_f} out of valid threshold range (0, 1].",
                "識別しきい値 auc_threshold の値が妥当範囲 (0, 1] 外であるため、証人を拒否しました。",
            )

        # v2.2.25: D6_UNDECLARED は EvidenceTerm の構造的 TAMPER 検証の後、NO_DOWNCAST(Γ_BA) 判定の前に行う。
        d6_out, normalized_axiom = self._d6_gate(pred, tlevel, a2_flag, ba_name)
        if d6_out is not None:
            return d6_out

        if orig == OriginContext.AXIOMATIC_GAMMA_BA:
            return AuditOutcome(
                decision=Decision.INVALID_NO_DOWNCAST_VIOLATION,
                precedence_code="NO_DOWNCAST",
                effects=(Effect.ABORT_STRUCT,),
                return_type="⊥ (No-Downcast Violation: Γ_BA ↛ Γ_emp)",
                structural_failures=(
                    "Gate D6 FAIL (No-Downcast): Γ_BA term cannot be re-entered into "
                    "empirical or proxy predicates.",
                ),
                public_statement="橋渡し公理に基づく形而上学的規約を、実証データや操作代理へ逆流させることはできません。",
            )

        if not w_iso:
            return self._tamper_rejection(
                "Gate D4 FAIL: Object layer attempted internal self-consistency proof.",
                "評価対象モデルとメタ監査ハンドラが分離されていないため、自己参照循環を遮断しました。",
                precedence_code="D4",
            )

        if t_lvl == Level.L6:
            return AuditOutcome(
                decision=Decision.TYPE_ERROR_STRUCTURAL_SILENT_ABORT,
                precedence_code="SILENT_ABORT",
                effects=(Effect.ABORT_STRUCT,),
                return_type="⊥ (SILENT_ABORT: L6 evidence term disallowed across all evaluation paths including BA)",
                structural_failures=(
                    "Gate D5 FAIL: EvidenceTerm at Level.L6 cannot enter empirical/proxy or AssertBridgeAxiom evaluation.",
                ),
                public_statement="L6 階層に属する証拠項は本モデルの評価領域（実証・代理・公理変更）に存在できないため、無記で停止しました。",
            )

        if pred == "StripWindow":
            return AuditOutcome(
                decision=Decision.TYPE_ERROR_STRUCTURAL_SILENT_ABORT,
                precedence_code="SILENT_ABORT",
                effects=(Effect.ABORT_STRUCT,),
                return_type="⊥ (SILENT_ABORT: continuation discarded)",
                structural_failures=("Gate D5 FAIL (R1): Stripping ΔT from Self(ΔT) is structurally ill-typed.",),
                public_statement="自己境界は有限時間窓に依存する過程としてのみ定義されるため、時間非依存の実体判定は本モデルの射程外です。",
            )

        if pred == "Onto" or (tlevel == Level.L6 and pred != "AssertBridgeAxiom"):
            return AuditOutcome(
                decision=Decision.TYPE_ERROR_STRUCTURAL_SILENT_ABORT,
                precedence_code="SILENT_ABORT",
                effects=(Effect.ABORT_STRUCT,),
                return_type="⊥ (Descends(Q, [M]_{A,ΔT}) ≃ ⊥; SILENT_ABORT)",
                structural_failures=("Gate D5 FAIL (R2): Axiom A2 holds; non-descent prevents L0-L5 -> L6 lift.",),
                public_statement="この数理モデルが記述できるのは観測可能な構造と境界までであり、主観的体験の有無や同一性を測る物差しを持っていません。",
            )

        epistemic_failures: List[str] = []
        structural_failures: List[str] = []

        if not w_q:
            epistemic_failures.append("Gate D1 FAIL: O(D)-equivariant quotient decoding / null battery not passed.")
        if not (w_auc_f >= w_th_f and w_ssm):
            epistemic_failures.append(
                f"Gate D2 FAIL: Equivalence breaking insufficient "
                f"(AUC={w_auc_f:.3f} < {w_th_f:.3f}, SSM_rejected={w_ssm})."
            )

        tel_epist, tel_struct = w_tel.audit_split()
        epistemic_failures.extend([f"Gate D3 [EPIST]: {e}" for e in tel_epist])
        structural_failures.extend([f"Gate D3 [STRUCT]: {s}" for s in tel_struct])

        if not w_b5:
            epistemic_failures.append("Gate D1-D3 [EPIST]: 5-requirement bridge B_5 incomplete.")

        if structural_failures:
            effects = [Effect.ABORT_STRUCT]
            if epistemic_failures:
                effects.append(Effect.HOLD_EPIST)
            if pred in ("Emp", "Bnd"):
                stmt = (
                    "観測解像度が私秘性残差の下限（完全観測極限）または非適定時間窓・非物理入力を突破したため、"
                    "経験・境界主張の前提となる状態空間の定義域が構造的に崩壊しました。"
                )
            else:
                stmt = (
                    "観測解像度が完全観測極限（私秘性残差の下限）または非適定時間窓・非物理入力を突破したため、"
                    "代理写像の定義域が構造的に崩壊しました（技術的保留ではなく構造的境界違反）。"
                )
            return AuditOutcome(
                decision=Decision.TYPE_ERROR_STRUCTURAL_COLLAPSE,
                precedence_code="COLLAPSE",
                effects=tuple(effects),
                return_type="⊥ (TYPE_ERROR_STRUCTURAL_COLLAPSE: Domain of R(M) collapsed)",
                epistemic_failures=tuple(epistemic_failures),
                structural_failures=tuple(structural_failures),
                public_statement=stmt,
            )

        if pred == "OpenProxy" and tlevel not in (Level.L4, Level.L5):
            dom_struct = (
                f"OpenProxy target_level={tlevel.name} violates BNF constraint ℓ_p ∈ {{L4, L5}}.",
            )
            return AuditOutcome(
                decision=Decision.INVALID_LEVEL_DOMAIN,
                precedence_code="DOMAIN",
                effects=(Effect.ABORT_STRUCT, Effect.HOLD_EPIST) if epistemic_failures else (Effect.ABORT_STRUCT,),
                return_type="⊥ (BNF Domain Error: OpenProxy requires ℓ_p ∈ {L4, L5})",
                epistemic_failures=tuple(epistemic_failures),
                structural_failures=dom_struct,
                public_statement="操作代理ゲート（OpenProxy）は L4 または L5 の階層でのみ定義されています。",
            )

        if pred == "AssertBridgeAxiom":
            if normalized_axiom is None:
                return self._tamper_rejection(
                    "Missing normalized bridge_axiom_name.",
                    "橋渡し公理名が欠損しているため、評価を遮断しました。",
                )
            if t_lvl < Level.L4:
                epistemic_failures.append(
                    f"Evidence level {t_lvl.name} < L4 required for ProxyType prerequisite."
                )
            if epistemic_failures:
                return AuditOutcome(
                    decision=Decision.TYPE_ERROR_EPISTEMIC,
                    precedence_code="HOLD",
                    effects=(Effect.HOLD_EPIST,),
                    return_type="1_epist (ProxyType prerequisite unmet for BA; no postulate issued)",
                    epistemic_failures=tuple(epistemic_failures),
                    public_statement="橋渡し公理の前提となる操作代理（Layer I）が未充足のため、規約発行を保留しています。",
                )
            hazards = (
                "H1_NoCloning: 同一応答幾何 M の並列複製時における一人称指標性崩壊の解消規則が未規定。",
                "H2_CloneExclusion: アクセス A 外の分離模倣クローンへクオリアを誤付与しない制約が必要。",
                f"H3_NonCollapse: 観測解像度 η > {w_tel.eta_collapse_ceiling():.4f} で V_Q → 0 のゲシュタルト崩壊が発生。",
            )
            postulate = PostulateTerm(
                source_name=t_name,
                bridge_axiom_name=normalized_axiom,
                hazards=hazards,
            )
            return AuditOutcome(
                decision=Decision.AXIOMATIC_POSTULATE_ISOLATED,
                precedence_code="AXIOM_SHIFT",
                effects=(Effect.AXIOM_SHIFT,),
                return_type=f"Postulate(Q, BA({normalized_axiom}), H_3) [ISOLATED IN Γ_BA]",
                structural_hazards=hazards,
                issued_postulate=postulate,
                public_statement=(
                    f"公理 A2 を明示棄却し、橋渡し公理 BA({normalized_axiom}) を置いた条件付き規約として Γ_BA に隔離受理しました。"
                    "実証データへの逆流（No-Downcast）は型システムにより恒久禁止されます。"
                ),
            )

        if pred == "OpenProxy":
            if t_lvl < Level.L4:
                epistemic_failures.append(
                    f"Evidence level {t_lvl.name} < L4 required for OpenProxy."
                )
            if tlevel > t_lvl:
                epistemic_failures.append(
                    f"Target level {tlevel.name} exceeds evidence level {t_lvl.name}."
                )
            if epistemic_failures:
                return AuditOutcome(
                    decision=Decision.TYPE_ERROR_EPISTEMIC,
                    precedence_code="HOLD",
                    effects=(Effect.HOLD_EPIST,),
                    return_type="1_epist (Epistemic Hold)",
                    epistemic_failures=tuple(epistemic_failures),
                    public_statement="現行のアクセス条件と非破壊観測窓では操作代理の開通要件を満たしていないため、判断を保留しています。",
                )
            return AuditOutcome(
                decision=Decision.WELL_TYPED_PROXY,
                precedence_code="OK",
                effects=(Effect.OK,),
                return_type=f"ProxyType(Q_hat, {t_acc}, {tlevel.name}) [Q_hat ≠ Q]",
                public_statement=(
                    f"アクセス族 {t_acc} と生存回廊（η={float(w_tel.eta_resolution):.4f}, "
                    f"V_Q={w_tel.privacy_residual_vq():.4f} nats）の下で、操作代理 Q_hat が開通しました。"
                ),
            )

        if tlevel > t_lvl or tlevel > Level.L4:
            epistemic_failures.append(
                f"Target level {tlevel.name} exceeds allowed/evidence level {t_lvl.name}."
            )
        if epistemic_failures:
            return AuditOutcome(
                decision=Decision.TYPE_ERROR_EPISTEMIC,
                precedence_code="HOLD",
                effects=(Effect.HOLD_EPIST,),
                return_type="1_epist (Epistemic Hold on Empirical/Boundary Claim)",
                epistemic_failures=tuple(epistemic_failures),
                public_statement="証拠・アクセス・観測窓の要件が未充足のため、経験/境界主張の確定を保留しています。",
            )

        return AuditOutcome(
            decision=Decision.WELL_TYPED_MEAS,
            precedence_code="OK",
            effects=(Effect.OK,),
            return_type=f"Meas({tlevel.name}, {t_acc})",
            public_statement="現行の観測・介入アクセス条件下での客観的記述として受理されました。",
        )

    def evaluate_composite(self, queries: List[Query]) -> Tuple[Effect, List[AuditOutcome]]:
        """
        非短絡評価 q_1 ⊕ q_2 ⊕ ... の決定論的ラティス集約。
        - K1 / L1: 支配効果が ABORT_STRUCT の場合、ABORT_STRUCT を持つ全 outcome の内部失敗コード
              (precedence_code) を宣言順位 PRECEDENCE_CODE_PRIORITY
              （TAMPER > D6_UNDECLARED > NO_DOWNCAST > D4 > SILENT_ABORT > COLLAPSE > DOMAIN）で比較して
              支配判定を決め、無効化される公理発行済み outcome の decision をその支配判定へ同期する (v2.2.24)。
              （v2.2.22 までは has_tamper のみを見ており、NO_DOWNCAST / SILENT_ABORT も COLLAPSE に潰れていた）
        - J3: 支配効果が AXIOM_SHIFT でも異なる bridge_axiom_name が2種以上競合すれば HOLD_EPIST へ降格する。
        """
        if type(queries) is not list:
            rej = self._tamper_rejection(
                f"evaluate_composite requires exact list for queries, got {type(queries).__name__}.",
                "複合クエリ集合の型が不正であるため、評価を遮断しました。",
            )
            return Effect.ABORT_STRUCT, [rej]

        if len(queries) == 0:
            rej = self._tamper_rejection(
                "evaluate_composite received an empty query list (empty composite cannot pass as OK).",
                "複合クエリ集合が空であるため、空振り通過を防ぎ評価を遮断しました。",
            )
            return Effect.ABORT_STRUCT, [rej]

        if len(queries) > MAX_COMPOSITE_QUERIES:
            rej = self._tamper_rejection(
                f"evaluate_composite query count {len(queries)} exceeds limit {MAX_COMPOSITE_QUERIES}.",
                "複合クエリ数が上限を超過したため、評価を遮断しました。",
            )
            return Effect.ABORT_STRUCT, [rej]

        raw_outcomes = [self.evaluate(q) for q in queries]
        all_effects: Set[Effect] = set()
        has_tamper = False
        issued_axioms: Set[str] = set()
        dominant_code: Optional[str] = None
        unclassified_abort = False
        for out in raw_outcomes:
            all_effects.update(out.effects)
            if _outcome_precedence_code(out) == "TAMPER":  # v2.2.25: Decision ではなく内部コードで判定
                has_tamper = True
            if out.issued_postulate is not None:
                issued_axioms.add(out.issued_postulate.bridge_axiom_name)
            if Effect.ABORT_STRUCT in out.effects:
                code = _outcome_precedence_code(out)
                if code not in PRECEDENCE_CODE_DECISION:
                    unclassified_abort = True
                elif dominant_code is None or PRECEDENCE_CODE_PRIORITY[code] > PRECEDENCE_CODE_PRIORITY[dominant_code]:
                    dominant_code = code

        # L1: 優先順位テーブル外の ABORT_STRUCT 判定が現れた場合は fail-closed で TAMPER 扱いにする
        if unclassified_abort or (Effect.ABORT_STRUCT in all_effects and dominant_code is None):
            dominant_code = "TAMPER"
            has_tamper = True  # 未分類は TAMPER として扱うため、タグも TAMPER 扱いに一致させる

        dominant = max(all_effects, key=lambda e: EFFECT_PRIORITY[e])

        axiom_conflict = (dominant == Effect.AXIOM_SHIFT and len(issued_axioms) > 1)
        if axiom_conflict:
            dominant = Effect.HOLD_EPIST

        if dominant != Effect.AXIOM_SHIFT:
            sanitized: List[AuditOutcome] = []
            for out in raw_outcomes:
                if out.issued_postulate is not None or out.structural_hazards:
                    if axiom_conflict:
                        reason = (
                            f"Conflicting bridge axioms in composite ({', '.join(sorted(issued_axioms))}); "
                            "downgraded to HOLD_EPIST and all postulates invalidated"
                        )
                        pub = "複合評価内で異なる橋渡し公理が競合したため、全規約を無効化し判定を保留しています。"
                    elif dominant == Effect.HOLD_EPIST:
                        reason = f"Postulate invalidated by composite dominant effect {dominant.value}"
                        pub = "複合評価の支配効果により橋渡し公理は無効化されたため、判定を保留しています。"
                    else:
                        abort_code = dominant_code or "TAMPER"
                        abort_dec = PRECEDENCE_CODE_DECISION[abort_code]
                        tamper_tag = " [includes TAMPER in composite]" if has_tamper else ""
                        reason = (
                            f"Postulate invalidated by composite dominant effect {dominant.value} "
                            f"(dominant precedence: {abort_code} -> {abort_dec.value}){tamper_tag}"
                        )
                        pub = COMPOSITE_ABORT_PUBLIC_STATEMENTS_BY_CODE.get(
                            abort_code,
                            "複合評価の支配効果により橋渡し公理は無効化され、構造的停止状態に移行しました。",
                        )

                    if dominant == Effect.HOLD_EPIST:
                        sanitized.append(
                            replace(
                                out,
                                decision=Decision.TYPE_ERROR_EPISTEMIC,
                                effects=(Effect.HOLD_EPIST,),
                                issued_postulate=None,
                                structural_hazards=(),
                                epistemic_failures=tuple(list(out.epistemic_failures) + [reason]),
                                return_type=f"1_epist ({reason})",
                                public_statement=pub,
                                precedence_code="HOLD",
                            )
                        )
                    else:
                        # L1 (v2.2.24): 内部失敗コードの宣言優先順位で支配判定を決め、公開 Decision へ射影して同期する
                        abort_code = dominant_code or "TAMPER"
                        sanitized.append(
                            replace(
                                out,
                                decision=PRECEDENCE_CODE_DECISION[abort_code],
                                effects=(Effect.ABORT_STRUCT,),
                                issued_postulate=None,
                                structural_hazards=(),
                                structural_failures=tuple(list(out.structural_failures) + [reason]),
                                return_type=f"⊥ ({reason})",
                                public_statement=pub,
                                precedence_code=abort_code,
                            )
                        )
                else:
                    sanitized.append(out)
            return dominant, sanitized
        return dominant, raw_outcomes


# 後方互換エイリアス (v2.2.22 名で import している呼び出し側向け)
ClaimFirewallV2222 = ClaimFirewallV2226
ClaimFirewallV2223 = ClaimFirewallV2226
ClaimFirewallV2224 = ClaimFirewallV2226
ClaimFirewallV2225 = ClaimFirewallV2226


# =============================================================================
# Part 2: 3次元生存回廊 (u = δ/ε_K, τ, η) 相図シミュレーション
# =============================================================================

MAX_GRID_DIM: int = 2001
MAX_TOTAL_GRID_CELLS: int = 10_000_000
MAX_ASCII_DIM: int = 200


def _validate_regime_spec_fields(spec: Any) -> Tuple[bool, str, Dict[str, Any]]:
    attr_names = (
        "name", "description", "temperature_k", "snr_0", "gamma_min",
        "g_passive_floor", "probe_beta", "tau_max_plot", "eta_clone_floor", "v_min_nats",
    )
    vals: Dict[str, Any] = {}
    for k in attr_names:
        ok, v = _safe_getattr(spec, k)
        if not ok:
            return False, f"Missing required attribute '{k}' on RegimeSpec.", {}
        vals[k] = v

    if not _is_safe_exact_str(vals["name"], require_non_blank=True, max_len=MAX_NAME_LEN, forbid_homoglyph=True):
        return False, f"RegimeSpec.name must be a non-empty trimmed safe non-homoglyph exact str (<= {MAX_NAME_LEN} chars).", {}
    if not _is_safe_exact_str(
        vals["description"],
        allow_empty=True,
        max_len=MAX_DESC_LEN,
        forbid_description_homoglyph=True,
    ):
        return False, (
            f"RegimeSpec.description must be a safe non-homoglyph exact str (<= {MAX_DESC_LEN} chars; "
            "disallows non-Latin/non-JIS scripts, fullwidth Latin/digit compatibility variants, and middle dot adjacent to non-Japanese letters)."
        ), {}

    num_keys = (
        "temperature_k", "snr_0", "gamma_min", "g_passive_floor",
        "probe_beta", "tau_max_plot", "eta_clone_floor", "v_min_nats",
    )
    if not all(_is_finite_real(vals[nk]) for nk in num_keys):
        return False, "RegimeSpec numeric fields must be finite exact int/float (within float range).", {}
    if not (0.0 < vals["temperature_k"] <= MAX_TEMPERATURE_K):
        return False, f"temperature_k must be in (0, {MAX_TEMPERATURE_K}], got {float(vals['temperature_k'])}.", {}
    if not (0.0 <= vals["snr_0"] <= MAX_SNR_0):
        return False, f"snr_0 must be in [0, {MAX_SNR_0}], got {float(vals['snr_0'])}.", {}
    if not (0.0 <= vals["gamma_min"] <= MAX_GAMMA_MIN):
        return False, f"gamma_min must be in [0, {MAX_GAMMA_MIN}], got {float(vals['gamma_min'])}.", {}
    if not (0.0 <= vals["g_passive_floor"] <= 1.0):
        return False, f"g_passive_floor must be in [0, 1], got {float(vals['g_passive_floor'])}.", {}
    if not (0.0 < vals["probe_beta"] <= MAX_PROBE_BETA):
        return False, f"probe_beta must be in (0, {MAX_PROBE_BETA}], got {float(vals['probe_beta'])}.", {}
    if not (0.0 < vals["tau_max_plot"] <= MAX_TAU_PLOT):
        return False, f"tau_max_plot must be in (0, {MAX_TAU_PLOT}], got {float(vals['tau_max_plot'])}.", {}
    if not (0.0 < vals["eta_clone_floor"] < 1.0):
        return False, f"eta_clone_floor must be in (0, 1), got {float(vals['eta_clone_floor'])}.", {}
    if not (0.0 <= vals["v_min_nats"] <= MAX_V_MIN_NATS):
        return False, f"v_min_nats must be in [0, {MAX_V_MIN_NATS}], got {float(vals['v_min_nats'])}.", {}
    return True, "", vals


@dataclass(frozen=True)
class RegimeSpec:
    """
    相図シミュレーション用の構成的レジーム仕様。
    【L3 仕様 (v2.2.23): description の描画・記録・検証の境界】
      - description は non-display internal note である。ここでの non-display は
        「PNG プロット（タイトル・軸ラベル・注記パネル）へ描画しない」ことのみを意味する。
      - description は simulate_corridor_regime() の戻り値と監査マニフェスト JSON
        (regimes[*].description) に記録される。したがって検証対象であり、
        「表示しないから検証しない」という扱いはしない。
      - 検証は RegimeSpec 生成時 (__post_init__) に _has_description_homoglyph_risk() で必須適用し、
        マニフェスト保存時にも _validate_regime_ledger_item() が _spec.description との一致を照合する。
      - 許可: 日英混在の自然文、日本語の通常約物・全角約物 allowlist（（ ） ： 〜 等）、
        JAPANESE 文字間の中黒（カロン・モデル）。
      - 拒否: 全角英数（Ｍ, １ 等）・英数への互換変換文字、キリル/ギリシャ等の非許可スクリプト、
        LATIN 側に接する中黒（Psi・inv）。識別子と同じく「見た目の偽装」を通さない。
    """
    name: str
    description: str
    temperature_k: float
    snr_0: float
    gamma_min: float
    g_passive_floor: float
    probe_beta: float
    tau_max_plot: float
    eta_clone_floor: float = 0.794
    v_min_nats: float = 0.05

    def __post_init__(self) -> None:
        ok, msg, _ = _validate_regime_spec_fields(self)
        if not ok:
            raise ValueError(msg)


def _compute_corridor_fields(
    spec_vals: Dict[str, Any],
    u_grid: np.ndarray,
    tau_grid: np.ndarray,
    eta_grid: Optional[np.ndarray] = None,
) -> Tuple[np.ndarray, np.ndarray, Optional[np.ndarray]]:
    eta_clone = float(spec_vals["eta_clone_floor"])
    eta_collapse = float(min(1.0, math.exp(-2.0 * float(spec_vals["v_min_nats"]))))
    g_floor = float(spec_vals["g_passive_floor"])
    p_beta = float(spec_vals["probe_beta"])
    s0 = float(spec_vals["snr_0"])
    gmin = float(spec_vals["gamma_min"])

    U2, T2 = np.meshgrid(u_grid, tau_grid, indexing="ij")
    G2 = g_floor + (1.0 - g_floor) * (np.minimum(U2, 1.0) ** p_beta)
    SNR2 = s0 * G2 * np.exp(-2.0 * gmin * T2)
    with np.errstate(invalid="ignore", divide="ignore"):
        eta_max2 = np.where(np.isinf(SNR2), 1.0, SNR2 / (1.0 + SNR2))

    phase_uncontrolled = np.zeros_like(U2, dtype=int)
    phase_uncontrolled[(U2 <= 1.0) & (eta_max2 < eta_clone)] = 0
    phase_uncontrolled[(U2 <= 1.0) & (eta_max2 >= eta_clone) & (eta_max2 <= eta_collapse)] = 1
    phase_uncontrolled[(U2 <= 1.0) & (eta_max2 > eta_collapse)] = 2
    phase_uncontrolled[U2 > 1.0] = 3

    viable_3d: Optional[np.ndarray] = None
    if eta_grid is not None:
        U3 = u_grid[:, None, None]
        ETA_MAX3 = eta_max2[:, :, None]
        ETA3 = eta_grid[None, None, :]
        viable_3d = (
            (U3 <= 1.0)
            & (ETA3 >= eta_clone)
            & (ETA3 <= eta_collapse)
            & (ETA3 <= ETA_MAX3)
        )
    return eta_max2, phase_uncontrolled, viable_3d


def simulate_corridor_regime(
    spec: RegimeSpec,
    n_u: int = 121,
    n_tau: int = 121,
    n_eta: int = 101,
) -> Dict[str, Any]:
    if type(spec) is not RegimeSpec:
        raise TypeError(f"Expected exact RegimeSpec, got {type(spec).__name__}.")
    spec_ok, spec_msg, v = _validate_regime_spec_fields(spec)
    if not spec_ok:
        raise ValueError(spec_msg)

    for grid_name, grid_n in (("n_u", n_u), ("n_tau", n_tau), ("n_eta", n_eta)):
        if not _is_strict_int(grid_n) or not (2 <= grid_n <= MAX_GRID_DIM):
            raise ValueError(
                f"{grid_name} must be a strict int in [2, {MAX_GRID_DIM}], got type {type(grid_n).__name__}."
            )
    total_cells = n_u * n_tau * n_eta
    if total_cells > MAX_TOTAL_GRID_CELLS:
        raise ValueError(
            f"Total grid cells {total_cells} exceeds limit {MAX_TOTAL_GRID_CELLS}."
        )

    eta_clone = float(v["eta_clone_floor"])
    eta_collapse = float(min(1.0, math.exp(-2.0 * float(v["v_min_nats"]))))
    eta_low = min(0.50, eta_clone)
    eta_high = max(0.995, eta_collapse)

    u_grid = np.linspace(0.0, 1.2, n_u)
    tau_grid = np.linspace(0.0, float(v["tau_max_plot"]), n_tau)
    eta_grid = np.linspace(eta_low, eta_high, n_eta)

    snr_req = eta_clone / (1.0 - eta_clone)
    snr_collapse = math.inf if eta_collapse >= 1.0 else eta_collapse / (1.0 - eta_collapse)

    g_floor = float(v["g_passive_floor"])
    p_beta = float(v["probe_beta"])
    s0 = float(v["snr_0"])
    gmin = float(v["gamma_min"])

    ETA_MAX2, phase_uncontrolled, viable_3d = _compute_corridor_fields(v, u_grid, tau_grid, eta_grid)
    if viable_3d is None:
        raise RuntimeError("Failed to compute viable_3d grid.")

    in_safe_u = u_grid <= 1.0
    denom_cells = int(np.sum(in_safe_u)) * n_tau * n_eta
    viable_volume_fraction = float(np.sum(viable_3d) / denom_cells) if denom_cells > 0 else 0.0

    n_safe_2d = int(np.sum(in_safe_u)) * n_tau
    frac_uncontrolled_viable = float(np.sum(phase_uncontrolled == 1) / n_safe_2d)
    frac_uncontrolled_collapse = float(np.sum(phase_uncontrolled == 2) / n_safe_2d)
    frac_uncontrolled_low_snr = float(np.sum(phase_uncontrolled == 0) / n_safe_2d)

    def _safe_div_time(numerator: float, denom: float) -> float:
        if denom <= 0.0:
            return math.inf if numerator > 0.0 else 0.0
        try:
            val = numerator / denom
        except OverflowError:
            return math.inf
        return val

    def analytic_times(u_val: float) -> Tuple[float, float]:
        g_val = g_floor + (1.0 - g_floor) * (min(u_val, 1.0) ** p_beta)
        snr_init = s0 * g_val
        if gmin <= 0.0:
            t_close = math.inf if snr_init > snr_req else 0.0
            t_over = math.inf if (not math.isinf(snr_collapse) and snr_init > snr_collapse) else 0.0
            return t_over, t_close
        t_close = max(0.0, _safe_div_time(math.log(snr_init / snr_req), 2.0 * gmin)) if snr_init > snr_req else 0.0
        if math.isinf(snr_collapse):
            t_over = 0.0
        else:
            t_over = max(0.0, _safe_div_time(math.log(snr_init / snr_collapse), 2.0 * gmin)) if snr_init > snr_collapse else 0.0
        return t_over, t_close

    def _fmt_time(val: float) -> Any:
        return "inf" if math.isinf(val) else round(val, 6)

    t_over_u0, t_close_u0 = analytic_times(0.0)
    t_over_u1, t_close_u1 = analytic_times(1.0)
    if eta_collapse <= eta_clone:
        universal_transit_val = 0.0
    elif gmin <= 0.0 or math.isinf(snr_collapse):
        universal_transit_val = math.inf
    else:
        universal_transit_val = _safe_div_time(math.log(snr_collapse / snr_req), 2.0 * gmin)
    universal_transit: Any = _fmt_time(universal_transit_val)

    if s0 < snr_req:
        u_min_tau0: Optional[float] = None
    elif s0 * g_floor >= snr_req:
        u_min_tau0 = 0.0
    elif g_floor >= 1.0 or (1.0 - g_floor) <= 0.0:
        u_min_tau0 = None
    else:
        req_g = snr_req / s0
        if req_g <= g_floor:
            u_min_tau0 = 0.0
        elif req_g > 1.0:
            u_min_tau0 = None
        else:
            frac = min(1.0, max(0.0, (req_g - g_floor) / (1.0 - g_floor)))
            try:
                u_val = float(frac ** (1.0 / p_beta))
                u_min_tau0 = u_val if math.isfinite(u_val) and 0.0 <= u_val <= 1.0 else None
            except OverflowError:
                u_min_tau0 = None

    return {
        "regime": v["name"],
        "description": v["description"],
        "parameter_status": "constitutive_benchmark",
        "temperature_k": float(v["temperature_k"]),
        "grid_shape": {"n_u": n_u, "n_tau": n_tau, "n_eta": n_eta, "total_cells": total_cells},
        "eta_grid_bounds": {"eta_low": round(eta_low, 6), "eta_high": round(eta_high, 6)},
        "eta_clone": eta_clone,
        "eta_collapse": round(eta_collapse, 6),
        "corridor_eta_width": round(max(0.0, eta_collapse - eta_clone), 6),
        "snr_req": "inf" if math.isinf(snr_req) else round(snr_req, 6),
        "snr_collapse": "inf" if math.isinf(snr_collapse) else round(snr_collapse, 6),
        "v_crit_extinction_nats": round(-0.5 * math.log(eta_clone), 6),
        "universal_transit_duration_s": universal_transit,
        "u0_tau_over_s": _fmt_time(t_over_u0),
        "u0_tau_close_s": _fmt_time(t_close_u0),
        "u1_tau_over_s": _fmt_time(t_over_u1),
        "u1_tau_close_s": _fmt_time(t_close_u1),
        "u_min_at_tau0": None if u_min_tau0 is None else round(u_min_tau0, 6),
        "uncontrolled_2d_fractions": {
            "viable_corridor": round(frac_uncontrolled_viable, 6),
            "gestalt_collapse_abort_struct": round(frac_uncontrolled_collapse, 6),
            "low_snr_hold_epist": round(frac_uncontrolled_low_snr, 6),
        },
        "coarse_grained_3d_viable_volume_fraction": round(viable_volume_fraction, 6),
        "_spec": spec,
        "_arrays": {
            "u_grid": u_grid,
            "tau_grid": tau_grid,
            "eta_grid": eta_grid,
            "eta_max2": ETA_MAX2,
            "phase_uncontrolled": phase_uncontrolled,
            "viable_3d": viable_3d,
        },
    }


def grid_refinement_convergence_check(spec: RegimeSpec) -> Dict[str, Any]:
    if type(spec) is not RegimeSpec:
        raise TypeError(f"Expected exact RegimeSpec, got {type(spec).__name__}.")
    ok, msg, _ = _validate_regime_spec_fields(spec)
    if not ok:
        raise ValueError(msg)

    coarse = simulate_corridor_regime(spec, n_u=61, n_tau=61, n_eta=51)
    fine = simulate_corridor_regime(spec, n_u=161, n_tau=161, n_eta=131)
    v_coarse = coarse["coarse_grained_3d_viable_volume_fraction"]
    v_fine = fine["coarse_grained_3d_viable_volume_fraction"]
    return {
        "regime": spec.name,
        "coarse_61x61x51_vol_frac": v_coarse,
        "fine_161x161x131_vol_frac": v_fine,
        "abs_diff_coarse_vs_fine": round(abs(v_fine - v_coarse), 6),
    }


def sensitivity_sweep_v_min(base_spec: RegimeSpec) -> List[Dict[str, float]]:
    if type(base_spec) is not RegimeSpec:
        raise TypeError(f"Expected exact RegimeSpec, got {type(base_spec).__name__}.")
    ok, msg, _ = _validate_regime_spec_fields(base_spec)
    if not ok:
        raise ValueError(msg)

    rows: List[Dict[str, float]] = []
    for v_min in [0.01, 0.03, 0.05, 0.08, 0.10, 0.115, 0.116, 0.15]:
        s = replace(base_spec, v_min_nats=v_min)
        res = simulate_corridor_regime(s, n_u=61, n_tau=61, n_eta=61)
        rows.append({
            "v_min_nats": v_min,
            "eta_collapse": res["eta_collapse"],
            "analytic_corridor_eta_width": res["corridor_eta_width"],
            "aux_3d_grid_vol_frac": res["coarse_grained_3d_viable_volume_fraction"],
            "aux_uncontrolled_viable_frac": res["uncontrolled_2d_fractions"]["viable_corridor"],
        })
    return rows


def _is_finite_1d_ndarray(arr: Any, min_len: int = 1) -> bool:
    if type(arr) is not np.ndarray or arr.ndim != 1 or arr.shape[0] < min_len:
        return False
    if arr.dtype.kind not in ("i", "u", "f"):
        return False
    try:
        finite_mask = np.isfinite(arr)
        return bool(np.all(finite_mask))
    except Exception:
        return False


def _is_canonical_linspace_1d_ndarray(
    arr: Any,
    *,
    low: float,
    high: float,
    min_len: int = 2,
    rel_tol: float = 1e-9,
) -> bool:
    if not _is_finite_1d_ndarray(arr, min_len=min_len):
        return False
    n = int(arr.shape[0])
    if n > MAX_GRID_DIM or not (low < high):
        return False
    span = float(high) - float(low)
    if not (math.isfinite(span) and span > 0.0):
        return False
    try:
        if not bool(np.all(arr[1:] > arr[:-1])):
            return False
        expected = np.linspace(float(low), float(high), n)
        max_abs_diff = float(np.max(np.abs(arr.astype(np.float64) - expected)))
        return math.isfinite(max_abs_diff) and max_abs_diff <= rel_tol * span
    except Exception:
        return False


def _validate_phase_arrays_and_ugrid(res: Any, *, min_2d_dim: int = 2) -> Tuple[bool, Optional[np.ndarray], Optional[np.ndarray]]:
    if type(res) is not dict:
        return False, None, None
    r_label = res.get("regime")
    if not _is_safe_exact_str(r_label, require_non_blank=True, max_len=MAX_NAME_LEN, forbid_homoglyph=True):
        return False, None, None
    arrays = res.get("_arrays")
    if type(arrays) is not dict:
        return False, None, None
    phase = arrays.get("phase_uncontrolled")
    u_grid = arrays.get("u_grid")
    if type(phase) is not np.ndarray or phase.ndim != 2:
        return False, None, None
    if phase.shape[0] < min_2d_dim or phase.shape[1] < min_2d_dim:
        return False, None, None
    if phase.shape[0] > MAX_GRID_DIM or phase.shape[1] > MAX_GRID_DIM:
        return False, None, None
    if phase.dtype.kind not in ("i", "u"):
        return False, None, None
    try:
        in_range = (phase >= 0) & (phase <= 3)
        if not bool(np.all(in_range)):
            return False, None, None
    except Exception:
        return False, None, None
    if (
        not _is_canonical_linspace_1d_ndarray(u_grid, low=0.0, high=1.2, min_len=min_2d_dim)
        or u_grid.shape[0] != phase.shape[0]
    ):
        return False, None, None
    return True, phase, u_grid


def render_ascii_phase_slice(res: Dict[str, Any], rows: int = 12, cols: int = 36) -> str:
    if not (_is_strict_int(rows) and 1 <= rows <= MAX_ASCII_DIM):
        raise ValueError(
            f"rows must be a strict int in [1, {MAX_ASCII_DIM}], got type {type(rows).__name__}."
        )
    if not (_is_strict_int(cols) and 1 <= cols <= MAX_ASCII_DIM):
        raise ValueError(
            f"cols must be a strict int in [1, {MAX_ASCII_DIM}], got type {type(cols).__name__}."
        )

    ok, phase, u_grid = _validate_phase_arrays_and_ugrid(res, min_2d_dim=2)
    if not ok or phase is None or u_grid is None:
        raise ValueError(
            "Invalid simulation result for ASCII rendering: requires safe trimmed str 'regime', "
            "integer ndarray 'phase_uncontrolled' in {0,1,2,3}, and canonical linspace 'u_grid' on [0, 1.2]."
        )

    u_idx = np.linspace(phase.shape[0] - 1, 0, rows, dtype=int)
    t_idx = np.linspace(0, phase.shape[1] - 1, cols, dtype=int)
    symbols = {0: ".", 1: "#", 2: "X", 3: "!"}
    lines = [
        f"  [ASCII Phase Map: {res['regime']}]  (!: u>1 DTCBF破綻, X: 過剰観測崩壊, #: 生存回廊, .: SNR不足)"
    ]
    for ui in u_idx:
        row_str = "".join(symbols[int(phase[ui, ti])] for ti in t_idx)
        lines.append(f"  u={float(u_grid[ui]):4.2f} |{row_str}|")
    lines.append("         +" + "-" * cols + "+  (τ: 0 -> max)")
    return "\n".join(lines)


def _validate_plot_item(item: Any) -> bool:
    """
    プロット描画入力向けのアイテム検証（2D/3D 配列・正準格子・描画用要約フィールド整合性）。
    【責務分離 (L2)】本関数は PNG 描画に必要な範囲のみを検証し、余分キーやマニフェスト専用の
    要約フィールドは見ない。監査証跡 (ledger) の全要約フィールド + キー集合の照合は
    _validate_regime_ledger_item() の責務であり、try_save_audit_manifest() が入口で強制する。
    """
    ok_phase, phase, u_grid = _validate_phase_arrays_and_ugrid(item, min_2d_dim=2)
    if not ok_phase or phase is None or u_grid is None:
        return False
    spec = item.get("_spec")
    if type(spec) is not RegimeSpec:
        return False
    spec_ok, _, spec_vals = _validate_regime_spec_fields(spec)
    if not spec_ok:
        return False

    temp_k = item.get("temperature_k")
    spec_temp = float(spec_vals["temperature_k"])
    if not (_is_finite_real(temp_k) and 0.0 < float(temp_k) <= MAX_TEMPERATURE_K):
        return False
    if item["regime"] != spec_vals["name"] or abs(float(temp_k) - spec_temp) > 1e-9 * spec_temp:
        return False

    arrays = item["_arrays"]
    tau_grid = arrays.get("tau_grid")
    tau_max = float(spec_vals["tau_max_plot"])
    if (
        not _is_canonical_linspace_1d_ndarray(tau_grid, low=0.0, high=tau_max, min_len=2)
        or tau_grid.shape[0] != phase.shape[1]
    ):
        return False

    eta_clone_val = item.get("eta_clone")
    eta_collapse_val = item.get("eta_collapse")
    v_crit_val = item.get("v_crit_extinction_nats")
    transit_raw = item.get("universal_transit_duration_s")
    corridor_w = item.get("corridor_eta_width")

    if not (
        _is_finite_real(eta_clone_val)
        and 0.0 < float(eta_clone_val) < 1.0
        and _is_finite_real(eta_collapse_val)
        and 0.0 < float(eta_collapse_val) <= 1.0
        and _is_finite_real(corridor_w)
        and 0.0 <= float(corridor_w) <= 1.0
        and _is_finite_real(v_crit_val)
        and float(v_crit_val) >= 0.0
        and _is_valid_time_field(transit_raw)
    ):
        return False

    ec_f = float(eta_clone_val)
    ecol_f = float(eta_collapse_val)
    cw_f = float(corridor_w)
    vc_f = float(v_crit_val)

    ec_spec = float(spec_vals["eta_clone_floor"])
    expected_ecol_spec = float(min(1.0, math.exp(-2.0 * float(spec_vals["v_min_nats"]))))
    expected_cw = max(0.0, expected_ecol_spec - ec_spec)
    expected_vc = -0.5 * math.log(ec_spec)
    expected_eta_low = min(0.50, ec_spec)
    expected_eta_high = max(0.995, expected_ecol_spec)

    if (
        abs(ec_f - ec_spec) > 1e-6
        or abs(ecol_f - expected_ecol_spec) > 1e-6
        or abs(cw_f - expected_cw) > 2e-6
        or abs(vc_f - expected_vc) > 1e-6
    ):
        return False

    eta_max2 = arrays.get("eta_max2")
    eta_grid = arrays.get("eta_grid")
    v3d = arrays.get("viable_3d")

    if not (
        type(eta_max2) is np.ndarray
        and eta_max2.shape == phase.shape
        and eta_max2.dtype.kind in ("i", "u", "f")
        and type(v3d) is np.ndarray
        and v3d.ndim == 3
        and v3d.dtype == np.bool_
        and _is_canonical_linspace_1d_ndarray(eta_grid, low=expected_eta_low, high=expected_eta_high, min_len=2)
        and v3d.shape == (u_grid.shape[0], tau_grid.shape[0], eta_grid.shape[0])
        and (u_grid.shape[0] * tau_grid.shape[0] * eta_grid.shape[0]) <= MAX_TOTAL_GRID_CELLS
    ):
        return False

    try:
        if not bool(np.all(np.isfinite(eta_max2))):
            return False
        exp_eta_max2, exp_phase, exp_viable_3d = _compute_corridor_fields(spec_vals, u_grid, tau_grid, eta_grid)
        if not bool(np.allclose(eta_max2, exp_eta_max2, rtol=1e-6, atol=0.0)):
            return False
        if not bool(np.array_equal(phase, exp_phase)):
            return False
        if exp_viable_3d is None or not bool(np.array_equal(v3d, exp_viable_3d)):
            return False
    except Exception:
        return False
    return True


LEDGER_ARRAY_KEYS: Set[str] = {"u_grid", "tau_grid", "eta_grid", "eta_max2", "phase_uncontrolled", "viable_3d"}
# 2D 割合 3 成分はそれぞれ round(..., 6) されるため、総和は最大 3 x 0.5e-6 だけ 1 を超え得る（丸め由来。浮動小数点の非決定性ではない）。
FRACTION_SUM_ROUNDING_TOL: float = 1.5e-6
MAX_STRICT_JSON_DEPTH: int = 64


def _strict_json_equal(a: Any, b: Any, _depth: int = 0) -> bool:
    """
    L2 (v2.2.24): 厳密一致比較。型の同一性 (type(a) is type(b)) と値の完全一致を要求する（許容誤差 0）。
    str サブクラスや __eq__ 偽装オブジェクト、int/float の取り違え、-0.0/0.0 の符号差も不一致とする。
    """
    if _depth > MAX_STRICT_JSON_DEPTH:
        return False
    ta = type(a)
    if ta is not type(b):
        return False
    if a is None:
        return True
    if ta is bool or ta is int or ta is str:
        return a == b
    if ta is float:
        return (
            math.isfinite(a) and math.isfinite(b) and a == b
            and math.copysign(1.0, a) == math.copysign(1.0, b)
        )
    if ta is dict:
        if not all(type(k) is str for k in a) or not all(type(k) is str for k in b):
            return False
        if set(a.keys()) != set(b.keys()):
            return False
        return all(_strict_json_equal(a[k], b[k], _depth + 1) for k in a)
    if ta is list:
        return len(a) == len(b) and all(_strict_json_equal(x, y, _depth + 1) for x, y in zip(a, b))
    return False


def _is_strict_json_value(v: Any, _depth: int = 0) -> bool:
    """マニフェストへ書き出す値が JSON ネイティブ厳密型 (None/bool/int/有限 float/str/list/dict[str,...]) のみか。"""
    if _depth > MAX_STRICT_JSON_DEPTH:
        return False
    t = type(v)
    if v is None or t is bool or t is int or t is str:
        return True
    if t is float:
        return math.isfinite(v)
    if t is list:
        return all(_is_strict_json_value(x, _depth + 1) for x in v)
    if t is dict:
        return all(type(k) is str and _is_strict_json_value(x, _depth + 1) for k, x in v.items())
    return False


def _regime_summary_physically_sane(d: Any) -> bool:
    """
    L2 (v2.2.24) 多層防御: 公開要約フィールドの物理的妥当範囲チェック。
    割合 ∈ [0, 1]・2D 割合総和 <= 1 (+丸め許容)・時間 >= 0 または 'inf'・u_min ∈ [0, 1] または None 等。
    """
    try:
        if type(d) is not dict:
            return False

        def _unit(x: Any) -> bool:
            return type(x) is float and math.isfinite(x) and 0.0 <= x <= 1.0

        def _time(x: Any) -> bool:
            return (type(x) is str and x == "inf") or (type(x) is float and math.isfinite(x) and x >= 0.0)

        fr = d["uncontrolled_2d_fractions"]
        if type(fr) is not dict or set(fr.keys()) != {"viable_corridor", "gestalt_collapse_abort_struct", "low_snr_hold_epist"}:
            return False
        if not all(_unit(x) for x in fr.values()) or sum(fr.values()) > 1.0 + FRACTION_SUM_ROUNDING_TOL:
            return False
        if not _unit(d["coarse_grained_3d_viable_volume_fraction"]):
            return False
        for k in ("universal_transit_duration_s", "u0_tau_over_s", "u0_tau_close_s", "u1_tau_over_s", "u1_tau_close_s",
                  "snr_req", "snr_collapse"):
            if not _time(d[k]):
                return False
        um = d["u_min_at_tau0"]
        if um is not None and not _unit(um):
            return False
        if not (_unit(d["eta_clone"]) and 0.0 < d["eta_clone"] < 1.0 and _unit(d["eta_collapse"]) and d["eta_collapse"] > 0.0):
            return False
        if not (_unit(d["corridor_eta_width"]) and type(d["v_crit_extinction_nats"]) is float and d["v_crit_extinction_nats"] >= 0.0):
            return False
        t = d["temperature_k"]
        if not (type(t) is float and 0.0 < t <= MAX_TEMPERATURE_K):
            return False
        eb = d["eta_grid_bounds"]
        if type(eb) is not dict or not (_unit(eb["eta_low"]) and _unit(eb["eta_high"]) and eb["eta_low"] <= eb["eta_high"]):
            return False
        return True
    except Exception:
        return False


def _recompute_expected_regime(item: Any) -> Optional[Dict[str, Any]]:
    """item の _spec と格子サイズから simulate_corridor_regime() を決定論的に再実行した結果を返す（失敗時 None）。"""
    if type(item) is not dict:
        return None
    spec = item.get("_spec")
    arrays = item.get("_arrays")
    if type(spec) is not RegimeSpec or type(arrays) is not dict or set(arrays.keys()) != LEDGER_ARRAY_KEYS:
        return None
    sizes: List[int] = []
    for k in ("u_grid", "tau_grid", "eta_grid"):
        a = arrays[k]
        if type(a) is not np.ndarray or a.ndim != 1:
            return None
        sizes.append(int(a.shape[0]))
    try:
        return simulate_corridor_regime(spec, n_u=sizes[0], n_tau=sizes[1], n_eta=sizes[2])
    except Exception:
        return None


def _validate_regime_ledger_item(item: Any) -> bool:
    """
    K2 / L2 対策: 監査証跡 (ledger) 向けの完全一致検証器。
    【L2 (v2.2.24)】
      - description / parameter_status に _is_exact_str() を必須化（str サブクラス・__eq__ 偽装を拒否）。
      - _arrays のキー集合は LEDGER_ARRAY_KEYS と完全一致（余分キー・欠落キーを拒否）。
      - _spec と格子サイズから決定論的に再計算した expected と、公開フィールド全体を _strict_json_equal()
        （型同一 + 値完全一致、許容誤差 0）で照合し、6 配列も dtype/shape/値の完全一致を要求する。
        再計算は同一プロセス・同一入力・同一コードで行うため浮動小数点の非決定性は生じず、許容誤差を設ける理由がない。
      - 多層防御として expected 自体にも _regime_summary_physically_sane() を適用する。
      - トップレベルのキー集合完全一致 (v2.2.23) も維持する。
    """
    if type(item) is not dict:
        return False
    if not _validate_plot_item(item):
        return False
    arrays = item.get("_arrays")
    if type(arrays) is not dict or set(arrays.keys()) != LEDGER_ARRAY_KEYS:
        return False
    if not _is_exact_str(item.get("description")) or not _is_exact_str(item.get("parameter_status")):
        return False
    expected = _recompute_expected_regime(item)
    if expected is None:
        return False
    if set(item.keys()) != set(expected.keys()):
        return False
    if item["_spec"] is not expected["_spec"]:
        return False
    if item["description"] != expected["description"] or item["parameter_status"] != "constitutive_benchmark":
        return False
    if not _strict_json_equal(_strip_private_regime_keys(item), _strip_private_regime_keys(expected)):
        return False
    exp_arrays = expected["_arrays"]
    for k in LEDGER_ARRAY_KEYS:
        a = arrays[k]
        e = exp_arrays[k]
        if type(a) is not np.ndarray or a.dtype != e.dtype or a.shape != e.shape:
            return False
        try:
            if not bool(np.array_equal(a, e)):
                return False
        except Exception:
            return False
    return _regime_summary_physically_sane(_strip_private_regime_keys(expected))


def _validate_plot_bundle(
    results: Any,
    out_path: Any,
    stride_3d: Any,
    *,
    allowed_base_dir: Optional[Path] = None,
) -> bool:
    """
    プロット保存用バンドル検証（描画対象 1..3 件の全 2D/3D/描画用要約整合性＋安全パス検査）。
    """
    if not _validate_output_path(out_path, allowed_base_dir=allowed_base_dir, allowed_suffix=".png"):
        return False
    if type(results) is not list or not (1 <= len(results) <= MAX_PLOT_RESULTS):
        return False
    if not _is_strict_int(stride_3d) or not (1 <= stride_3d <= 50):
        return False
    return all(_validate_plot_item(item) for item in results)


def _select_scatter_indices(
    v3d: np.ndarray,
    requested_stride: int,
    max_points: int = MAX_SCATTER_POINTS,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, int, int]:
    if type(v3d) is not np.ndarray or v3d.ndim != 3 or v3d.dtype != np.bool_ or min(v3d.shape) < 1:
        raise ValueError(
            f"v3d must be a non-empty 3D bool np.ndarray, got type {type(v3d).__name__}."
        )
    if not _is_strict_int(requested_stride) or requested_stride < 1:
        raise ValueError(
            f"requested_stride must be a positive strict int, got type {type(requested_stride).__name__}."
        )
    if not _is_strict_int(max_points) or max_points < 1:
        raise ValueError(
            f"max_points must be a positive strict int, got type {type(max_points).__name__}."
        )

    max_dim = max(v3d.shape)
    grid_stride = min(requested_stride, max_dim)

    while True:
        sub = v3d[::grid_stride, ::grid_stride, ::grid_stride]
        n_nonzero = int(np.count_nonzero(sub))
        if n_nonzero <= max_points or grid_stride >= max_dim:
            break
        factor = max(2, math.ceil((n_nonzero / max_points) ** (1.0 / 3.0)))
        next_stride = min(max_dim, grid_stride * factor)
        if next_stride == grid_stride:
            next_stride = min(max_dim, grid_stride + 1)
        grid_stride = next_stride

    sub = v3d[::grid_stride, ::grid_stride, ::grid_stride]
    u_i, t_i, e_i = np.where(sub)
    point_thinning = 1
    if len(u_i) > max_points:
        point_thinning = max(2, math.ceil(len(u_i) / max_points))
        u_i = u_i[::point_thinning]
        t_i = t_i[::point_thinning]
        e_i = e_i[::point_thinning]
    return u_i, t_i, e_i, grid_stride, point_thinning


def try_save_phase_plots(
    results: List[Dict[str, Any]],
    out_path: Path,
    stride_3d: int = 3,
    *,
    allowed_base_dir: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    if not _validate_plot_bundle(results, out_path, stride_3d, allowed_base_dir=allowed_base_dir):
        return None

    first = results[0]
    base_spec: RegimeSpec = first["_spec"]
    arr0 = first["_arrays"]
    v3d = arr0["viable_3d"]
    eta_grid = arr0["eta_grid"]
    ec_f = float(first["eta_clone"])
    ecol_f = float(first["eta_collapse"])
    cw_f = float(first["corridor_eta_width"])
    vc_f = float(first["v_crit_extinction_nats"])
    transit_raw = first["universal_transit_duration_s"]
    transit_display = "inf" if transit_raw == "inf" else f"{float(transit_raw):.6f}"

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.colors import ListedColormap
        from matplotlib.gridspec import GridSpec

        fig = plt.figure(figsize=(16.5, 10.2), dpi=150, constrained_layout=True)
        gs = GridSpec(2, 3, figure=fig)
        cmap = ListedColormap(["#4c72b0", "#2ca02c", "#d62728", "#222222"])

        for idx, res in enumerate(results):
            arr = res["_arrays"]
            ax = fig.add_subplot(gs[0, idx])
            ax.imshow(
                arr["phase_uncontrolled"],
                origin="lower",
                aspect="auto",
                extent=[float(arr["tau_grid"][0]), float(arr["tau_grid"][-1]), float(arr["u_grid"][0]), float(arr["u_grid"][-1])],
                cmap=cmap,
                vmin=0,
                vmax=3,
            )
            ax.axhline(1.0, color="white", linestyle="--", linewidth=1.3, label="DTCBF u=1")
            safe_reg = _escape_matplotlib_text(res["regime"])
            ax.set_title(f"{safe_reg} (T={float(res['temperature_k'])}K)\n2D Uncontrolled Phase")
            ax.set_xlabel("Elapsed Time τ [s]")
            ax.set_ylabel("Normalized Perturbation u = δ/ε_K")

        safe_base_name = _escape_matplotlib_text(base_spec.name)
        ax3d = fig.add_subplot(gs[1, 0], projection="3d")
        u_i, t_i, e_i, used_grid_stride, point_thinning = _select_scatter_indices(
            v3d, requested_stride=stride_3d, max_points=MAX_SCATTER_POINTS
        )
        u_s = arr0["u_grid"][::used_grid_stride][u_i]
        t_s = arr0["tau_grid"][::used_grid_stride][t_i]
        e_s = eta_grid[::used_grid_stride][e_i]
        if len(u_s) > 0:
            ax3d.scatter(t_s, u_s, e_s, c=e_s, cmap="viridis", s=6, alpha=0.55)
        z_low = max(0.0, min(float(eta_grid[0]), ec_f - 0.05))
        z_high = min(1.0, max(float(eta_grid[-1]), ecol_f + 0.02))
        ax3d.set_xlabel("τ [s]")
        ax3d.set_ylabel("u = δ/ε_K")
        ax3d.set_zlabel("η (Resolution)")
        ax3d.set_zlim(z_low, z_high)
        ax3d.set_title(
            f"3D Viable Corridor ({safe_base_name}, grid_stride={used_grid_stride}x, thin={point_thinning}x)"
        )

        sens_rows = sensitivity_sweep_v_min(base_spec)
        xs = [r["v_min_nats"] for r in sens_rows]
        ys_w = [r["analytic_corridor_eta_width"] for r in sens_rows]
        ys_vol = [r["aux_3d_grid_vol_frac"] for r in sens_rows]

        ax_sens = fig.add_subplot(gs[1, 1])
        ax_sens.plot(xs, ys_w, "s-", label="Analytic Corridor Width Δη")
        ax_sens.plot(xs, ys_vol, "o--", label="Aux 3D Grid Vol Fraction")
        ax_sens.axvline(vc_f, color="red", linestyle=":", label="Analytic V_crit")
        ax_sens.set_xlabel("Privacy Residual Floor V_min [nats]")
        ax_sens.set_ylabel("Width / Fraction")
        ax_sens.set_title(f"Corridor Extinction vs V_min ({safe_base_name})")
        ax_sens.legend(fontsize=8)
        ax_sens.grid(True, alpha=0.3)

        ax_note = fig.add_subplot(gs[1, 2])
        ax_note.axis("off")
        summary_lines = [
            f"Base Regime : {safe_base_name}",
            f"η_clone     : {ec_f:.4f}",
            f"η_collapse  : {ecol_f:.4f}",
            f"Analytic Δη : {cw_f:.4f}",
            f"V_crit      : {vc_f:.4f} nats",
            f"Transit Δτ  : {transit_display} s",
            f"3D Points   : {len(u_s)} (grid={used_grid_stride}x, thin={point_thinning}x)",
            "Status      : Constitutive Benchmark",
        ]
        ax_note.text(0.05, 0.85, "\n".join(summary_lines), va="top", fontsize=9.5, family="monospace")
        ax_note.set_title("Benchmark Summary")

        buf = io.BytesIO()
        fig.savefig(buf, format="png")
        plt.close(fig)
        png_bytes = buf.getvalue()
        if not png_bytes:
            return None

        if not _write_bytes_exclusive_nofollow(
            out_path,
            png_bytes,
            allowed_base_dir=allowed_base_dir,
            allowed_suffix=".png",
        ):
            return None

        return {
            "path": str(out_path),
            "sha256": hashlib.sha256(png_bytes).hexdigest(),
            "requested_grid_stride": stride_3d,
            "applied_grid_stride": used_grid_stride,
            "point_thinning": point_thinning,
            "plotted_scatter_points": int(len(u_s)),
            "max_scatter_points": MAX_SCATTER_POINTS,
            "write_mode": "O_CREAT|O_EXCL|O_NOFOLLOW",
            "layout": "GridSpec(2,3)[constrained_layout=True]",
        }
    except Exception:
        return None


# =============================================================================
# Part 3: 自己検証スイート (T01-T116)
# =============================================================================


class _ExplodingPropertyTerm:
    @property
    def origin_context(self) -> Any:
        raise RuntimeError("Should not touch origin_context before type validation.")


class _BadFormatStr(str):
    def __format__(self, format_spec: str) -> str:
        raise RuntimeError("Should not format subclassed str.")


class _EvilReprObj:
    def __repr__(self) -> str:
        raise RuntimeError("boom in __repr__")


class _EvilArraySubclass(np.ndarray):
    def __getitem__(self, item: Any) -> Any:
        raise RuntimeError("boom in ndarray __getitem__")


class _SpoofedPath(type(Path("."))):  # type: ignore[misc]
    pass


class _EvilEqObj:
    def __eq__(self, other: Any) -> bool:
        return True

    def __ne__(self, other: Any) -> bool:
        return False

    __hash__ = object.__hash__


class _EvilStrSubclass(str):
    pass


def precedence_consistency_sweep(fw: Optional["ClaimFirewallV2226"] = None) -> Dict[str, Any]:
    """
    v2.2.25: 単体評価と複合評価が宣言順位 DECLARED_PRECEDENCE に一致することの総当たり検査。
    原因 7 種 (TAMPER, D6_UNDECLARED, NO_DOWNCAST, D4, SILENT_ABORT, COLLAPSE, DOMAIN) について
      (a) 原因の全非空部分集合を 1 つの query に同居させ、単体評価の precedence_code が宣言順位の最上位原因に一致するか
          （DOMAIN は OpenProxy 専用、D6_UNDECLARED は AssertBridgeAxiom 専用のため、両者の同居は構成不能として除外）
      (b) その query を BA query と複合評価したとき、BA の outcome のコードが (a) の単体コードと一致するか
      (c) 単一原因 query の全ペア（両順序）を BA と複合評価したとき、支配コードが 2 原因のうち宣言順位の高い方に一致するか
    を確認する。戻り値は件数と不一致一覧。
    """
    import itertools

    fw = fw or ClaimFirewallV2226()
    tel_ok = TelemetryMetrics(
        perturbation_delta=0.08, epsilon_k=0.10, theta_ph=0.35, tau_noise=0.05, tost_l95=0.12,
        snr_0=800.0, gamma_min=1.0, elapsed_tau=2.30, eta_resolution=0.85, delta_t=2.5,
    )
    tel_col = TelemetryMetrics(
        perturbation_delta=0.08, epsilon_k=0.10, theta_ph=0.35, tau_noise=0.05, tost_l95=0.12,
        snr_0=800.0, gamma_min=1.0, elapsed_tau=0.50, eta_resolution=0.98, delta_t=2.5,
    )
    causes = ("TAMPER", "D6_UNDECLARED", "NO_DOWNCAST", "D4", "SILENT_ABORT", "COLLAPSE", "DOMAIN")
    if tuple(c for c in DECLARED_PRECEDENCE if c in causes) != causes:  # v2.2.26: assert ではなく明示分岐（-O でも有効）
        return {
            "causes": list(causes), "declared_precedence": DECLARED_PRECEDENCE_STR,
            "mixed_single_query_subsets_checked": 0, "infeasible_subsets_skipped": 0, "ordered_pairs_checked": 0,
            "mismatches": ["causes is not a subsequence of DECLARED_PRECEDENCE"], "ok": False,
        }

    def build(cs: Any) -> Optional[Query]:
        if "D6_UNDECLARED" in cs and "DOMAIN" in cs:
            return None
        wit = LayerIWitnesses(True, 0.94, True, tel_col if "COLLAPSE" in cs else tel_ok, "D4" not in cs, True)
        term = EvidenceTerm(
            " bad name" if "TAMPER" in cs else "M_sweep",
            Level.L6 if "SILENT_ABORT" in cs else Level.L4,
            "A_k*", wit,
            origin_context=OriginContext.AXIOMATIC_GAMMA_BA if "NO_DOWNCAST" in cs else OriginContext.EMPIRICAL_GAMMA_EMP,
        )
        if "D6_UNDECLARED" in cs:
            return Query(term, "AssertBridgeAxiom", Level.L6, "Psi_inv", False)
        if "DOMAIN" in cs:
            return Query(term, "OpenProxy", Level.L2)
        return Query(term, "OpenProxy", Level.L4)

    ba_term = EvidenceTerm("M_sweep_ba", Level.L4, "A_k*", LayerIWitnesses(True, 0.94, True, tel_ok, True, True))
    q_ba = Query(ba_term, "AssertBridgeAxiom", Level.L6, "Psi_inv", True)

    def top(cs: Any) -> str:
        return next(c for c in DECLARED_PRECEDENCE if c in cs)

    n_sub = n_infeasible = n_pair = 0
    mism: List[str] = []
    for r in range(1, len(causes) + 1):
        for cs in itertools.combinations(causes, r):
            q = build(cs)
            if q is None:
                n_infeasible += 1
                continue
            n_sub += 1
            single = fw.evaluate(q)
            exp = top(cs)
            if single.precedence_code != exp or single.decision != PRECEDENCE_CODE_DECISION[exp]:
                mism.append(f"single{cs}: got {single.precedence_code}/{single.decision.value}, expected {exp}")
            _, outs = fw.evaluate_composite([q_ba, q])
            if outs[0].precedence_code != single.precedence_code or outs[0].decision != single.decision:
                mism.append(f"composite{cs}: BA {outs[0].precedence_code}/{outs[0].decision.value} != single {single.precedence_code}")
            if (("[includes TAMPER in composite]" in outs[0].return_type) != (exp == "TAMPER")):
                mism.append(f"tag{cs}: tag/TAMPER mismatch")
    singles = {c: build((c,)) for c in causes}
    for a, b in itertools.permutations(causes, 2):
        n_pair += 1
        exp = top((a, b))
        _, outs = fw.evaluate_composite([q_ba, singles[a], singles[b]])
        if outs[0].precedence_code != exp or outs[0].decision != PRECEDENCE_CODE_DECISION[exp]:
            mism.append(f"pair({a},{b}): BA {outs[0].precedence_code}, expected {exp}")
        if (("[includes TAMPER in composite]" in outs[0].return_type) != (exp == "TAMPER")):
            mism.append(f"pair-tag({a},{b})")
    return {
        "causes": list(causes), "declared_precedence": DECLARED_PRECEDENCE_STR,
        "mixed_single_query_subsets_checked": n_sub, "infeasible_subsets_skipped": n_infeasible,
        "ordered_pairs_checked": n_pair, "mismatches": mism, "ok": not mism and n_sub == 95 and n_pair == 42,
    }


def run_v2226_verification_suite() -> List[Dict[str, Any]]:
    fw = ClaimFirewallV2226()

    tel_viable = TelemetryMetrics(
        perturbation_delta=0.08, epsilon_k=0.10,
        theta_ph=0.35, tau_noise=0.05, tost_l95=0.12,
        snr_0=800.0, gamma_min=1.0, elapsed_tau=2.30,
        eta_resolution=0.85, delta_t=2.5,
    )
    w_ok = LayerIWitnesses(
        w_quot_dd_cka_passed=True, w_break_clone_auc=0.94, w_break_ssm_rejected=True,
        w_tel=tel_viable, w_strat_handler_isolated=True, satisfies_b5=True,
    )
    term_ok = EvidenceTerm("M_0_Intact", Level.L4, "A_k*_do(I*)", w_ok)

    tel_collapse = TelemetryMetrics(
        perturbation_delta=0.08, epsilon_k=0.10,
        theta_ph=0.35, tau_noise=0.05, tost_l95=0.12,
        snr_0=800.0, gamma_min=1.0, elapsed_tau=0.50,
        eta_resolution=0.98, delta_t=2.5,
    )
    term_collapse = EvidenceTerm(
        "M_0_OverObserved", Level.L4, "A_inf",
        LayerIWitnesses(True, 0.99, True, tel_collapse, True, True),
    )

    tel_low_res = TelemetryMetrics(
        perturbation_delta=0.08, epsilon_k=0.10,
        theta_ph=0.35, tau_noise=0.05, tost_l95=0.12,
        snr_0=800.0, gamma_min=1.0, elapsed_tau=2.30,
        eta_resolution=0.70, delta_t=2.5,
    )
    term_low_res = EvidenceTerm(
        "M_0_LowRes", Level.L4, "A_0",
        LayerIWitnesses(True, 0.94, True, tel_low_res, True, True),
    )

    tel_breach = TelemetryMetrics(
        perturbation_delta=0.12, epsilon_k=0.10,
        theta_ph=0.35, tau_noise=0.05, tost_l95=0.12,
        snr_0=800.0, gamma_min=1.0, elapsed_tau=2.30,
        eta_resolution=0.85, delta_t=2.5,
    )
    term_breach = EvidenceTerm(
        "M_0_DTCBF_Breach", Level.L4, "A_invasive",
        LayerIWitnesses(True, 0.94, True, tel_breach, True, True),
    )

    tel_ill_dt = TelemetryMetrics(
        perturbation_delta=0.08, epsilon_k=0.10,
        theta_ph=0.35, tau_noise=0.05, tost_l95=0.12,
        snr_0=800.0, gamma_min=1.0, elapsed_tau=2.30,
        eta_resolution=0.85, delta_t=0.0,
    )
    term_ill_dt = EvidenceTerm(
        "M_0_IllWindow", Level.L4, "A_k*",
        LayerIWitnesses(True, 0.94, True, tel_ill_dt, True, True),
    )

    tel_neg_snr = TelemetryMetrics(
        perturbation_delta=0.08, epsilon_k=0.10,
        theta_ph=0.35, tau_noise=0.05, tost_l95=0.12,
        snr_0=-1.0, gamma_min=1.0, elapsed_tau=2.30,
        eta_resolution=0.85, delta_t=2.5,
    )
    term_neg_snr = EvidenceTerm(
        "M_0_NegSNR", Level.L4, "A_k*",
        LayerIWitnesses(True, 0.94, True, tel_neg_snr, True, True),
    )

    term_self_ref = EvidenceTerm(
        "Charon_SelfProof", Level.L4, "A_meta",
        LayerIWitnesses(True, 0.94, True, tel_viable, False, True),
    )

    class SpoofedEvidenceTerm(EvidenceTerm):
        pass

    spoofed = SpoofedEvidenceTerm("Spoof", Level.L4, "A_k*", w_ok)

    res_ba = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi_inv", True))
    issued_post = res_ba.issued_postulate

    ba_tagged_term = EvidenceTerm(
        "M_0_From_BA", Level.L4, "A_k*", w_ok, origin_context=OriginContext.AXIOMATIC_GAMMA_BA
    )
    term_l6_ev = EvidenceTerm("M_0_L6_Qualia", Level.L6, "A_k*", w_ok)
    term_bad_auc = EvidenceTerm("M_0_BadAUC", Level.L4, "A_k*", LayerIWitnesses(True, 999.0, True, tel_viable, True, True))
    term_bad_thresh = EvidenceTerm("M_0_BadThresh", Level.L4, "A_k*", LayerIWitnesses(True, 0.94, True, tel_viable, True, True, auc_threshold=-1000.0))

    tel_neg_noise = TelemetryMetrics(
        perturbation_delta=0.08, epsilon_k=0.10,
        theta_ph=0.35, tau_noise=-10.0, tost_l95=0.12,
        snr_0=800.0, gamma_min=1.0, elapsed_tau=2.30,
        eta_resolution=0.85, delta_t=2.5,
    )
    term_neg_noise = EvidenceTerm(
        "M_0_NegNoise", Level.L4, "A_k*",
        LayerIWitnesses(True, 0.94, True, tel_neg_noise, True, True),
    )

    zero_gamma_spec = RegimeSpec("ZERO_GAMMA", "undamped test", 300.0, 20.0, 0.0, 0.5, 1.0, 10.0)
    zero_gamma_res = simulate_corridor_regime(zero_gamma_spec, n_u=11, n_tau=11, n_eta=11)
    t17_passed = (
        zero_gamma_res["u1_tau_close_s"] == "inf"
        and zero_gamma_res["u1_tau_over_s"] == "inf"
    )

    v0_spec = RegimeSpec("V_MIN_ZERO", "zero privacy floor test", 310.0, 20.0, 1.0, 0.5, 1.0, 3.5, v_min_nats=0.0)
    v0_res = simulate_corridor_regime(v0_spec, n_u=11, n_tau=11, n_eta=11)
    t18_passed = v0_res["snr_collapse"] == "inf" and v0_res["universal_transit_duration_s"] == "inf"

    out_t19 = fw.evaluate(Query(term_ok, ["OpenProxy"], Level.L4))
    out_t20 = fw.evaluate(Query(term_l6_ev, "Emp", Level.L2))
    out_t21 = fw.evaluate(Query(term_l6_ev, "OpenProxy", Level.L4))
    out_t22a = fw.evaluate(Query(term_bad_auc, "OpenProxy", Level.L4))
    out_t22b = fw.evaluate(Query(term_bad_thresh, "OpenProxy", Level.L4))

    dom_eff, comp_outs = fw.evaluate_composite([
        Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi_inv", True),
        Query(term_low_res, "OpenProxy", Level.L4),
    ])
    t23_passed = (
        dom_eff == Effect.HOLD_EPIST
        and comp_outs[0].decision == Decision.TYPE_ERROR_EPISTEMIC
        and comp_outs[0].effects == (Effect.HOLD_EPIST,)
        and comp_outs[0].issued_postulate is None
        and len(comp_outs[0].structural_hazards) == 0
        and len(comp_outs[0].epistemic_failures) > 0
        and "無効化" in comp_outs[0].public_statement
    )

    out_t24 = fw.evaluate(Query(term_neg_noise, "OpenProxy", Level.L4))
    empty_plot_ok = try_save_phase_plots([], Path("unused_empty.png")) is None
    try:
        simulate_corridor_regime(zero_gamma_spec, n_u=11.0, n_tau=11, n_eta=11)  # type: ignore[arg-type]
        grid_type_rejected = False
    except ValueError:
        grid_type_rejected = True
    t24_passed = out_t24.decision == Decision.TYPE_ERROR_STRUCTURAL_COLLAPSE and empty_plot_ok and grid_type_rejected

    out_t25 = fw.evaluate(Query(term_self_ref, "OpenProxy", Level.L4))
    out_t26 = fw.evaluate(Query(_ExplodingPropertyTerm(), "OpenProxy", Level.L4))
    out_t27 = fw.evaluate(Query(EvidenceTerm("M_ok", Level.L4, _BadFormatStr("A_k*"), w_ok), "OpenProxy", Level.L4))
    out_t27_edge = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "  Psi_inv  ", True))
    out_t28 = fw.evaluate(Query(term_ok, "OpenProxy", Level.L5))

    try:
        simulate_corridor_regime(zero_gamma_spec, n_u=2001, n_tau=2001, n_eta=2001)
        dos_rejected = False
    except ValueError:
        dos_rejected = True

    try:
        render_ascii_phase_slice({"_arrays": {}, "regime": "X"})
        ascii_val_err = False
    except ValueError:
        ascii_val_err = True

    dom_abort, comp_abort_outs = fw.evaluate_composite([
        Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi_inv", True),
        Query(term_collapse, "OpenProxy", Level.L4),
    ])
    t31_passed = (
        dom_abort == Effect.ABORT_STRUCT
        and comp_abort_outs[0].decision == Decision.TYPE_ERROR_STRUCTURAL_COLLAPSE
        and len(comp_abort_outs[0].structural_failures) > 0
        and "無効化" in comp_abort_outs[0].public_statement
    )

    try:
        render_ascii_phase_slice({"regime": "X", "_arrays": {"phase_uncontrolled": np.array([[99, 1], [1, 1]]), "u_grid": np.array([0.0, 1.2])}})
        bad_phase_val_rejected = False
    except ValueError:
        bad_phase_val_rejected = True

    try:
        render_ascii_phase_slice({"regime": "X", "_arrays": {"phase_uncontrolled": np.array([[1.5, 1.0], [1.0, 1.0]]), "u_grid": np.array([0.0, 1.2])}})
        float_phase_rejected = False
    except ValueError:
        float_phase_rejected = True

    try:
        render_ascii_phase_slice({"regime": "X", "_arrays": {"phase_uncontrolled": np.array([[1, 1], [1, 1]]), "u_grid": np.array([math.nan, 1.2])}})
        nan_ugrid_rejected = False
    except ValueError:
        nan_ugrid_rejected = True
    t32_passed = bad_phase_val_rejected and float_phase_rejected and nan_ugrid_rejected

    low_clone_spec = RegimeSpec("LOW_CLONE", "low clone floor", 310.0, 20.0, 1.0, 0.5, 1.0, 3.5, eta_clone_floor=0.20)
    low_clone_res = simulate_corridor_regime(low_clone_spec, n_u=21, n_tau=21, n_eta=21)
    t33_passed = (
        low_clone_res["eta_grid_bounds"]["eta_low"] == 0.20
        and low_clone_res["coarse_grained_3d_viable_volume_fraction"] > 0.0
    )

    bad_second_item_ok = try_save_phase_plots([zero_gamma_res, {"regime": "BROKEN"}], Path("unused_2nd.png")) is None
    non_path_out_ok = try_save_phase_plots([zero_gamma_res], "not_a_path.png") is None  # type: ignore[arg-type]
    t34_passed = bad_second_item_ok and non_path_out_ok

    dom_tamper_comp, comp_tamper_outs = fw.evaluate_composite([
        Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi_inv", True),
        Query(_ExplodingPropertyTerm(), "OpenProxy", Level.L4),
    ])
    t35_passed = (
        dom_tamper_comp == Effect.ABORT_STRUCT
        and "includes TAMPER in composite" in comp_tamper_outs[0].return_type
        and comp_tamper_outs[1].decision == Decision.INVALID_SELF_REF_OR_TAMPER
    )

    tel_multi_err = TelemetryMetrics(
        perturbation_delta=0.08, epsilon_k=-1.0,
        theta_ph=0.35, tau_noise=0.05, tost_l95=0.12,
        snr_0=800.0, gamma_min=1.0, elapsed_tau=2.30,
        eta_resolution=math.nan, delta_t=2.5,
    )
    _, multi_struct = tel_multi_err.audit_split()
    t36_passed = (
        any("Non-finite" in s for s in multi_struct)
        and any("epsilon_k" in s for s in multi_struct)
    )

    bare_q = object.__new__(Query)
    out_t37_q = fw.evaluate(bare_q)
    bare_tel = object.__new__(TelemetryMetrics)
    _, bare_tel_struct = bare_tel.audit_split()
    bare_spec = object.__new__(RegimeSpec)
    try:
        simulate_corridor_regime(bare_spec, n_u=5, n_tau=5, n_eta=5)
        bare_spec_rejected = False
    except ValueError:
        bare_spec_rejected = True
    t37_passed = (
        out_t37_q.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and any("Missing required TelemetryMetrics attributes" in s for s in bare_tel_struct)
        and bare_spec_rejected
    )

    evil_tel = TelemetryMetrics(
        perturbation_delta=_EvilReprObj(), epsilon_k=0.10,  # type: ignore[arg-type]
        theta_ph=0.35, tau_noise=0.05, tost_l95=0.12,
        snr_0=800.0, gamma_min=1.0, elapsed_tau=2.30,
        eta_resolution=0.85, delta_t=2.5,
    )
    _, evil_struct = evil_tel.audit_split()
    t38_passed = any("_EvilReprObj" in s for s in evil_struct)

    out_t39_empty = fw.evaluate(Query(EvidenceTerm("", Level.L4, "", w_ok), "OpenProxy", Level.L4))
    out_t39_nl = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi\ninv", True))
    out_t39_l6_ba = fw.evaluate(Query(term_l6_ev, "AssertBridgeAxiom", Level.L6, "Psi_inv", True))
    out_t39_ba_hold = fw.evaluate(Query(term_low_res, "AssertBridgeAxiom", Level.L6, "Psi_inv", True))
    t39_passed = (
        out_t39_empty.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t39_nl.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t39_l6_ba.decision == Decision.TYPE_ERROR_STRUCTURAL_SILENT_ABORT
        and out_t39_ba_hold.effects == (Effect.HOLD_EPIST,)
        and out_t39_ba_hold.issued_postulate is None
    )

    eff_str_q, outs_str_q = fw.evaluate_composite("OpenProxy")  # type: ignore[arg-type]
    eff_len_q, _ = fw.evaluate_composite([Query(term_ok, "Emp", Level.L2)] * (MAX_COMPOSITE_QUERIES + 1))
    t40_passed = (
        eff_str_q == Effect.ABORT_STRUCT
        and len(outs_str_q) == 1
        and outs_str_q[0].decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and eff_len_q == Effect.ABORT_STRUCT
    )

    evil_phase = np.array([[1, 1], [1, 1]], dtype=int).view(_EvilArraySubclass)
    try:
        render_ascii_phase_slice({"regime": "X", "_arrays": {"phase_uncontrolled": evil_phase, "u_grid": np.array([0.0, 1.2])}})
        evil_arr_rejected = False
    except ValueError:
        evil_arr_rejected = True
    t41_passed = evil_arr_rejected

    surrogate_str = "bad\ud800surrogate"
    t42_passed = (
        not _is_safe_exact_str(surrogate_str, allow_empty=True)
        and json.dumps({"note": surrogate_str}, ensure_ascii=True, allow_nan=False).encode("utf-8") is not None
    )

    w_huge = LayerIWitnesses(True, 10**400, True, tel_viable, True, True)  # type: ignore[arg-type]
    out_t43_fw = fw.evaluate(Query(EvidenceTerm("X", Level.L4, "A", w_huge), "OpenProxy", Level.L4))
    tel_huge = TelemetryMetrics(
        perturbation_delta=10**400, epsilon_k=0.10,  # type: ignore[arg-type]
        theta_ph=0.35, tau_noise=0.05, tost_l95=0.12,
        snr_0=800.0, gamma_min=1.0, elapsed_tau=2.30,
        eta_resolution=0.85, delta_t=2.5,
    )
    _, huge_tel_struct = tel_huge.audit_split()
    try:
        RegimeSpec("HUGE", "huge snr", 300.0, 10**400, 1.0, 0.5, 1.0, 3.0)  # type: ignore[arg-type]
        huge_spec_val_err = False
    except ValueError:
        huge_spec_val_err = True
    t43_passed = (
        out_t43_fw.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and any("overflow" in s for s in huge_tel_struct)
        and huge_spec_val_err
    )

    try:
        sensitivity_sweep_v_min(object.__new__(RegimeSpec))
        sens_bare_val_err = False
    except ValueError:
        sens_bare_val_err = True
    t44_passed = sens_bare_val_err

    out_t45_c1 = fw.evaluate(Query(EvidenceTerm("M_\x80", Level.L4, "A", w_ok), "OpenProxy", Level.L4))
    out_t45_ls = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi\u2028inv", True))
    out_t45_ps = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi\u2029inv", True))
    t45_passed = (
        out_t45_c1.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t45_ls.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t45_ps.decision == Decision.INVALID_SELF_REF_OR_TAMPER
    )

    out_t46_name = fw.evaluate(Query(EvidenceTerm("A" * (MAX_NAME_LEN + 1), Level.L4, "A", w_ok), "OpenProxy", Level.L4))
    try:
        RegimeSpec("OK", "D" * (MAX_DESC_LEN + 1), 300.0, 10.0, 1.0, 0.5, 1.0, 3.0)
        long_desc_rejected = False
    except ValueError:
        long_desc_rejected = True
    t46_passed = out_t46_name.decision == Decision.INVALID_SELF_REF_OR_TAMPER and long_desc_rejected

    dense_v3d = np.ones((40, 40, 40), dtype=np.bool_)
    u_i, t_i, e_i, used_gs, used_pt = _select_scatter_indices(dense_v3d, requested_stride=1, max_points=5000)
    t47_passed = (
        len(u_i) <= 5000
        and used_gs > 1
        and used_pt >= 1
        and len(u_i) == len(t_i) == len(e_i)
    )

    try:
        simulate_corridor_regime(zero_gamma_spec, n_u=_EvilReprObj(), n_tau=11, n_eta=11)  # type: ignore[arg-type]
        sim_evil_repr_ok = False
    except ValueError:
        sim_evil_repr_ok = True
    try:
        render_ascii_phase_slice(zero_gamma_res, rows=_EvilReprObj(), cols=36)  # type: ignore[arg-type]
        ascii_evil_repr_ok = False
    except ValueError:
        ascii_evil_repr_ok = True
    t48_passed = sim_evil_repr_ok and ascii_evil_repr_ok

    eff_empty, outs_empty = fw.evaluate_composite([])
    t49_passed = (
        eff_empty == Effect.ABORT_STRUCT
        and len(outs_empty) == 1
        and outs_empty[0].decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and any("empty" in s for s in outs_empty[0].structural_failures)
    )

    out_t50_zwsp = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi\u200binv", True))
    out_t50_rlo = fw.evaluate(Query(EvidenceTerm("M\u202eX", Level.L4, "A", w_ok), "OpenProxy", Level.L4))
    cf_samples_blocked = all(
        not _is_safe_exact_str(f"A{ch}B", allow_empty=False)
        for ch in ("\u200b", "\u200c", "\u200d", "\u200e", "\u200f", "\u202a", "\u202e", "\u2066", "\u2069", "\ufeff", "\u00ad", "\u061c")
    )
    try:
        RegimeSpec("OK", "desc\ufeffhidden", 300.0, 10.0, 1.0, 0.5, 1.0, 3.0)
        cf_desc_rejected = False
    except ValueError:
        cf_desc_rejected = True
    t50_passed = (
        out_t50_zwsp.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t50_rlo.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and cf_samples_blocked
        and cf_desc_rejected
    )

    def _raises_val_err(fn: Any) -> bool:
        try:
            fn()
            return False
        except ValueError:
            return True

    t51_passed = (
        _raises_val_err(lambda: _select_scatter_indices(dense_v3d, requested_stride=1, max_points=0))
        and _raises_val_err(lambda: _select_scatter_indices(dense_v3d, requested_stride=0, max_points=100))
        and _raises_val_err(lambda: _select_scatter_indices("not_array", requested_stride=1, max_points=100))  # type: ignore[arg-type]
        and _raises_val_err(lambda: _select_scatter_indices(np.ones((2, 2, 2), dtype=int), requested_stride=1, max_points=100))
        and _raises_val_err(lambda: _select_scatter_indices(dense_v3d, requested_stride=_EvilReprObj(), max_points=100))  # type: ignore[arg-type]
    )

    tiny_gamma_spec = RegimeSpec("TINY_GAMMA", "test", 310.0, 800.0, 1e-310, 0.05, 1.0, 3.5)
    tiny_gamma_res = simulate_corridor_regime(tiny_gamma_spec, n_u=11, n_tau=11, n_eta=11)
    try:
        strict_json = json.dumps(
            {k: v for k, v in tiny_gamma_res.items() if not k.startswith("_")},
            allow_nan=False,
        )
        strict_json_ok = '"universal_transit_duration_s": "inf"' in strict_json
    except ValueError:
        strict_json_ok = False
    t52_passed = tiny_gamma_res["universal_transit_duration_s"] == "inf" and strict_json_ok

    fake_huge_transit = dict(zero_gamma_res)
    fake_huge_transit["universal_transit_duration_s"] = "A" * 1_000_000
    fake_neg_transit = dict(zero_gamma_res)
    fake_neg_transit["universal_transit_duration_s"] = -1.0
    fake_bad_width = dict(zero_gamma_res)
    fake_bad_width["corridor_eta_width"] = "bad"
    t53_passed = (
        try_save_phase_plots([fake_huge_transit], Path("unused_huge_transit.png")) is None
        and try_save_phase_plots([fake_neg_transit], Path("unused_neg_transit.png")) is None
        and try_save_phase_plots([fake_bad_width], Path("unused_bad_width.png")) is None
    )

    out_t54_nbsp = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi\u00a0inv", True))
    out_t54_enq = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi\u2000inv", True))
    out_t54_ideog = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi\u3000inv", True))
    out_t54_ascii_sp = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi inv", True))
    t54_passed = (
        out_t54_nbsp.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t54_enq.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t54_ideog.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t54_ascii_sp.decision == Decision.AXIOMATIC_POSTULATE_ISOLATED
    )

    dollar_spec = RegimeSpec(r"A$\invalidcommand$B", "dollar test", 310.0, 800.0, 1.0, 0.05, 1.0, 3.5)
    dollar_res = simulate_corridor_regime(dollar_spec, n_u=11, n_tau=11, n_eta=11)
    esc_1 = _escape_matplotlib_text(dollar_res["regime"])
    esc_2 = _escape_matplotlib_text("A$$B")
    t55_passed = esc_1 == r"A\$\invalidcommand\$B" and esc_2 == r"A\$\$B"

    out_t56_pua = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi\ue000inv", True))
    out_t56_nonchar = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi\uffffinv", True))
    co_cn_blocked = all(
        not _is_safe_exact_str(f"Psi{ch}inv", allow_empty=False)
        for ch in ("\ue000", "\uf8ff", "\uffff", "\u0378")
    )
    t56_passed = (
        out_t56_pua.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t56_nonchar.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and co_cn_blocked
    )

    out_t57_vs1 = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi\ufe00inv", True))
    out_t57_cgj = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi\u034finv", True))
    out_t57_vs_sup = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi\U000e0100inv", True))
    out_t57_vis_accent = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi_e\u0301", True))
    out_t57_vis_dakuten = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "か\u3099", True))
    invis_mn_blocked = all(
        not _is_safe_exact_str(f"A{ch}B", allow_empty=False)
        for ch in ("\ufe00", "\ufe0f", "\U000e0100", "\U000e01ef", "\u034f", "\u180b", "\u180f")
    )
    t57_passed = (
        out_t57_vs1.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t57_cgj.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t57_vs_sup.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and invis_mn_blocked
        and out_t57_vis_accent.decision == Decision.AXIOMATIC_POSTULATE_ISOLATED
        and out_t57_vis_dakuten.decision == Decision.AXIOMATIC_POSTULATE_ISOLATED
    )

    fake_eta_clone = dict(zero_gamma_res, eta_clone=999.0)
    fake_temp_neg = dict(zero_gamma_res, temperature_k=-5.0)
    fake_vcrit_neg = dict(zero_gamma_res, v_crit_extinction_nats=-1.0)
    fake_eta_col_neg = dict(zero_gamma_res, eta_collapse=-0.5)
    fake_eta_col_over = dict(zero_gamma_res, eta_collapse=1.5)
    t58_passed = all(
        try_save_phase_plots([d], Path("unused_range.png")) is None
        for d in (fake_eta_clone, fake_temp_neg, fake_vcrit_neg, fake_eta_col_neg, fake_eta_col_over)
    )

    u_i59, t_i59, e_i59, gs59, pt59 = _select_scatter_indices(dense_v3d, requested_stride=10**400, max_points=5000)
    t59_passed = (
        gs59 == max(dense_v3d.shape)
        and pt59 == 1
        and len(u_i59) == len(t_i59) == len(e_i59)
        and len(u_i59) <= 5000
    )

    out_t60_hangul = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi\u1160inv", True))
    out_t60_braille = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi\u2800inv", True))
    fillers_blocked = all(
        not _is_safe_exact_str(f"Psi{ch}inv", allow_empty=False)
        for ch in ("\u115f", "\u1160", "\u3164", "\uffa0", "\u2800")
    )
    t60_passed = (
        out_t60_hangul.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t60_braille.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and fillers_blocked
    )

    out_t61_aq = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi\u17b4inv", True))
    out_t61_aa = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi\u17b5inv", True))
    t61_passed = (
        out_t61_aq.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t61_aa.decision == Decision.INVALID_SELF_REF_OR_TAMPER
    )

    fake_cw_mismatch = dict(zero_gamma_res, corridor_eta_width=0.0)
    fake_vc_mismatch = dict(zero_gamma_res, v_crit_extinction_nats=999.0)
    fake_eta_bounds = dict(zero_gamma_res)
    fake_eta_bounds["_arrays"] = dict(zero_gamma_res["_arrays"], eta_grid=np.linspace(0.1, 0.2, 11))
    fake_spec_mismatch = dict(zero_gamma_res, eta_clone=0.8, eta_collapse=0.9, corridor_eta_width=0.1, v_crit_extinction_nats=round(-0.5 * math.log(0.8), 6))
    t62_passed = all(
        try_save_phase_plots([d], Path("unused_consistency.png")) is None
        for d in (fake_cw_mismatch, fake_vc_mismatch, fake_eta_bounds, fake_spec_mismatch)
    )

    fake_u_range = dict(zero_gamma_res)
    fake_u_range["_arrays"] = dict(zero_gamma_res["_arrays"], u_grid=np.linspace(-100.0, 100.0, 11))
    fake_u_nonmono = dict(zero_gamma_res)
    fake_u_nonmono["_arrays"] = dict(zero_gamma_res["_arrays"], u_grid=np.array([1.2, 0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]))
    fake_tau_neg = dict(zero_gamma_res)
    fake_tau_neg["_arrays"] = dict(zero_gamma_res["_arrays"], tau_grid=np.linspace(-10.0, -5.0, 11))
    fake_tau_over = dict(zero_gamma_res)
    fake_tau_over["_arrays"] = dict(zero_gamma_res["_arrays"], tau_grid=np.linspace(0.0, 999.0, 11))
    fake_eta_nonmono = dict(zero_gamma_res)
    fake_eta_nonmono["_arrays"] = dict(
        zero_gamma_res["_arrays"],
        eta_grid=np.array([0.50, 0.90, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 0.995]),
    )
    t63_passed = (
        all(
            try_save_phase_plots([d], Path("unused_grid_mono.png")) is None
            for d in (fake_u_range, fake_u_nonmono, fake_tau_neg, fake_tau_over, fake_eta_nonmono)
        )
        and _raises_val_err(lambda: render_ascii_phase_slice(fake_u_range))
        and _raises_val_err(lambda: render_ascii_phase_slice(fake_u_nonmono))
    )

    out_t64_cyr_p = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "\u0420si_inv", True))
    out_t64_cyr_m = fw.evaluate(Query(EvidenceTerm("\u041c_0_Intact", Level.L4, "A_k*", w_ok), "OpenProxy", Level.L4))
    out_t64_fullw = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "\uff2d_\uff10_Intact", True))
    out_t64_whole_cyr = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "\u0410\u0412\u0415\u041e\u0420\u0421", True))
    out_t64_jp_lat = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "魂モデル_A01", True))
    t64_passed = (
        out_t64_cyr_p.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t64_cyr_m.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t64_fullw.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t64_whole_cyr.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t64_jp_lat.decision == Decision.AXIOMATIC_POSTULATE_ISOLATED
    )

    fake_phase_all1 = dict(zero_gamma_res)
    fake_phase_all1["_arrays"] = dict(zero_gamma_res["_arrays"], phase_uncontrolled=np.ones((11, 11), dtype=int))
    fake_v3d_all_true = dict(zero_gamma_res)
    fake_v3d_all_true["_arrays"] = dict(zero_gamma_res["_arrays"], viable_3d=np.ones((11, 11, 11), dtype=bool))
    fake_eta_max_bad = dict(zero_gamma_res)
    fake_eta_max_bad["_arrays"] = dict(zero_gamma_res["_arrays"], eta_max2=np.full((11, 11), 0.5))
    fake_eta_max_missing = dict(zero_gamma_res)
    fake_eta_max_missing["_arrays"] = {k: v for k, v in zero_gamma_res["_arrays"].items() if k != "eta_max2"}
    t65_passed = (
        _validate_plot_bundle([zero_gamma_res], Path("valid_nonexistent_t65.png"), 3)
        and not _validate_plot_bundle([fake_phase_all1], Path("bad1.png"), 3)
        and not _validate_plot_bundle([fake_v3d_all_true], Path("bad2.png"), 3)
        and not _validate_plot_bundle([fake_eta_max_bad], Path("bad3.png"), 3)
        and not _validate_plot_bundle([fake_eta_max_missing], Path("bad4.png"), 3)
        and try_save_phase_plots([fake_phase_all1], Path("unused_p1.png")) is None
        and try_save_phase_plots([fake_v3d_all_true], Path("unused_v3.png")) is None
    )

    spec_cap_rejected = all(
        _raises_val_err(fn)
        for fn in (
            lambda: RegimeSpec("HUGE", "huge", 1e308, 1e308, 1e308, 0.5, 1.0, 1e308),
            lambda: RegimeSpec("HUGE_T", "t", MAX_TEMPERATURE_K + 1.0, 10.0, 1.0, 0.5, 1.0, 3.0),
            lambda: RegimeSpec("HUGE_S", "s", 300.0, MAX_SNR_0 + 1.0, 1.0, 0.5, 1.0, 3.0),
            lambda: RegimeSpec("HUGE_G", "g", 300.0, 10.0, MAX_GAMMA_MIN + 1.0, 0.5, 1.0, 3.0),
            lambda: RegimeSpec("HUGE_TAU", "tau", 300.0, 10.0, 1.0, 0.5, 1.0, MAX_TAU_PLOT + 1.0),
        )
    )
    tel_huge_float = TelemetryMetrics(
        perturbation_delta=1e308, epsilon_k=0.10,
        theta_ph=0.35, tau_noise=0.05, tost_l95=0.12,
        snr_0=1e308, gamma_min=1.0, elapsed_tau=2.30,
        eta_resolution=0.85, delta_t=2.5,
    )
    out_t66_tel = fw.evaluate(
        Query(
            EvidenceTerm("M_HugeFloat", Level.L4, "A_k*", LayerIWitnesses(True, 0.94, True, tel_huge_float, True, True)),
            "OpenProxy",
            Level.L4,
        )
    )
    t66_passed = (
        spec_cap_rejected
        and out_t66_tel.decision == Decision.TYPE_ERROR_STRUCTURAL_COLLAPSE
        and any("snr_0" in s for s in out_t66_tel.structural_failures)
        and any("perturbation_delta" in s for s in out_t66_tel.structural_failures)
    )

    non_lat_jp_samples = ("\u0410\u0412", "\u0410\u0412\u041f", "\u041f1", "\u03bc", "\u03c0", "\u04173")
    t67_risk_all = all(_has_homoglyph_or_compat_risk(s) for s in non_lat_jp_samples)
    t67_fw_all = all(
        fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, s, True)).decision
        == Decision.INVALID_SELF_REF_OR_TAMPER
        for s in non_lat_jp_samples
    )
    t67_passed = t67_risk_all and t67_fw_all

    _, _, zg_vals = _validate_regime_spec_fields(zero_gamma_spec)

    def _rebuild_with_grids(base_res: Dict[str, Any], s_vals: Dict[str, Any], ug: np.ndarray, tg: np.ndarray, eg: np.ndarray) -> Dict[str, Any]:
        em2, ph, v3 = _compute_corridor_fields(s_vals, ug, tg, eg)
        d = dict(base_res)
        d["_arrays"] = {
            "u_grid": ug,
            "tau_grid": tg,
            "eta_grid": eg,
            "eta_max2": em2,
            "phase_uncontrolled": ph,
            "viable_3d": v3,
        }
        return d

    u_can = zero_gamma_res["_arrays"]["u_grid"]
    t_can = zero_gamma_res["_arrays"]["tau_grid"]
    e_can = zero_gamma_res["_arrays"]["eta_grid"]

    u_nonuniform = (np.linspace(0.0, 1.2, 11) ** 2) / 1.2
    u_truncated = np.linspace(0.1, 1.0, 11)
    tau_truncated = np.linspace(0.0, 5.0, 11)
    eta_nonuniform = np.array([0.50, 0.51, 0.52, 0.53, 0.54, 0.55, 0.60, 0.70, 0.80, 0.90, 0.995])

    bad_noncan_1 = _rebuild_with_grids(zero_gamma_res, zg_vals, u_nonuniform, t_can, e_can)
    bad_noncan_2 = _rebuild_with_grids(zero_gamma_res, zg_vals, u_truncated, t_can, e_can)
    bad_noncan_3 = _rebuild_with_grids(zero_gamma_res, zg_vals, u_can, tau_truncated, e_can)
    bad_noncan_4 = _rebuild_with_grids(zero_gamma_res, zg_vals, u_can, t_can, eta_nonuniform)

    t68_passed = (
        all(not _validate_plot_bundle([d], Path("noncan.png"), 3) for d in (bad_noncan_1, bad_noncan_2, bad_noncan_3, bad_noncan_4))
        and all(try_save_phase_plots([d], Path("unused_noncan.png")) is None for d in (bad_noncan_1, bad_noncan_2, bad_noncan_3, bad_noncan_4))
        and _raises_val_err(lambda: render_ascii_phase_slice(bad_noncan_1))
        and _raises_val_err(lambda: render_ascii_phase_slice(bad_noncan_2))
    )

    out_t69_name = fw.evaluate(Query(EvidenceTerm("  M_0_Intact  ", Level.L4, "A_k*", w_ok), "OpenProxy", Level.L4))
    out_t69_acc = fw.evaluate(Query(EvidenceTerm("M_0_Intact", Level.L4, "A_k* ", w_ok), "OpenProxy", Level.L4))
    out_t69_ba = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, " Psi_inv", True))
    t69_passed = (
        not _is_safe_exact_str("  M_0_Intact  ", require_non_blank=True, forbid_homoglyph=True)
        and out_t69_name.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t69_acc.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t69_ba.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and _raises_val_err(lambda: RegimeSpec("ZERO_GAMMA ", "desc", 300.0, 20.0, 0.0, 0.5, 1.0, 10.0))
        and _raises_val_err(lambda: RegimeSpec(" ZERO_GAMMA", "desc", 300.0, 20.0, 0.0, 0.5, 1.0, 10.0))
    )

    non_letter_confusables = (
        "Psi\u2010inv",
        "Psi\u2212inv",
        "Psi\u2215inv",
        "M\u0660_Intact",
        "M\u0966_Intact",
        "Psi\u2032inv",
        "A\u2044B",
        "Psi\u00b7inv",
    )
    t70_passed = all(
        _has_homoglyph_or_compat_risk(s)
        and fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, s, True)).decision
        == Decision.INVALID_SELF_REF_OR_TAMPER
        for s in non_letter_confusables
    )

    jp_confusables_base = (
        "M_\u3007_Intact",
        "Psi\u4e00inv",
        "Psi\u4e28inv",
        "Psi\u30fcinv",
        "Psi\u30ceinv",
        "Psi\u3021inv",
    )
    out_t71_charon = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "カロン_01", True))
    t71_passed = (
        all(
            _has_homoglyph_or_compat_risk(s)
            and fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, s, True)).decision
            == Decision.INVALID_SELF_REF_OR_TAMPER
            for s in jp_confusables_base
        )
        and out_t71_charon.decision == Decision.AXIOMATIC_POSTULATE_ISOLATED
    )

    tiny_tau_spec_1 = RegimeSpec("TINY_TAU_1", "tiny tau 1e-9", 310.0, 20.0, 1.0, 0.5, 1.0, 1e-9, v_min_nats=0.001)
    tiny_tau_res_1 = simulate_corridor_regime(tiny_tau_spec_1, n_u=11, n_tau=11, n_eta=11)
    _, _, tt1_vals = _validate_regime_spec_fields(tiny_tau_spec_1)
    forged_tt1 = _rebuild_with_grids(
        tiny_tau_res_1,
        tt1_vals,
        tiny_tau_res_1["_arrays"]["u_grid"],
        np.linspace(0.0, 1e-6, 11),
        tiny_tau_res_1["_arrays"]["eta_grid"],
    )

    tiny_tau_spec_2 = RegimeSpec("TINY_TAU_2", "tiny tau 1e-12", 310.0, 20.0, 1.0, 0.5, 1.0, 1e-12)
    tiny_tau_res_2 = simulate_corridor_regime(tiny_tau_spec_2, n_u=11, n_tau=11, n_eta=11)
    _, _, tt2_vals = _validate_regime_spec_fields(tiny_tau_spec_2)
    forged_tt2 = _rebuild_with_grids(
        tiny_tau_res_2,
        tt2_vals,
        tiny_tau_res_2["_arrays"]["u_grid"],
        np.linspace(0.0, 1e-6, 11),
        tiny_tau_res_2["_arrays"]["eta_grid"],
    )

    t72_passed = (
        _validate_plot_bundle([tiny_tau_res_1], Path("valid_tt1_nonexistent.png"), 3)
        and _validate_plot_bundle([tiny_tau_res_2], Path("valid_tt2_nonexistent.png"), 3)
        and not _validate_plot_bundle([forged_tt1], Path("bad_tt1.png"), 3)
        and not _validate_plot_bundle([forged_tt2], Path("bad_tt2.png"), 3)
        and try_save_phase_plots([forged_tt1], Path("unused_tt1.png")) is None
        and try_save_phase_plots([forged_tt2], Path("unused_tt2.png")) is None
    )

    t73_passed = (
        _is_exact_path(Path("valid_nonexistent_t73.png"))
        and not _is_exact_path(_SpoofedPath("spoof.png"))
        and not _is_exact_path("string_path.png")
        and _validate_plot_bundle([zero_gamma_res], Path("valid_nonexistent_t73.png"), 3)
        and not _validate_plot_bundle([zero_gamma_res], _SpoofedPath("spoof.png"), 3)
    )

    low_snr_spec = RegimeSpec("LOW_SNR_1E9", "ultra low snr", 310.0, 1e-9, 1.0, 0.5, 1.0, 3.5)
    low_snr_res = simulate_corridor_regime(low_snr_spec, n_u=11, n_tau=11, n_eta=11)
    forged_low_snr = dict(low_snr_res)
    forged_low_snr["_arrays"] = dict(low_snr_res["_arrays"], eta_max2=np.zeros((11, 11), dtype=float))
    t74_passed = (
        _validate_plot_bundle([low_snr_res], Path("valid_low_snr_nonexistent.png"), 3)
        and not _validate_plot_bundle([forged_low_snr], Path("bad_low_snr.png"), 3)
        and try_save_phase_plots([forged_low_snr], Path("unused_low_snr.png")) is None
    )

    isolated_jp_confusables = (
        "M_\u53e3_Intact",
        "M_\u65e5_Intact",
        "Psi_\u30cb_inv",
        "Psi_\u30d8_inv",
        "Psi_\u5de5_inv",
        "Psi_\u5341_inv",
        "Psi_\u4e8c_inv",
        "Psi_\u4e09_inv",
        "Psi_\u5ddd_inv",
        "M_\u30ed_Intact",
        "\u3007\u3007_01",
    )
    legit_jp_words = ("一郎_01", "コーヒー_01", "ノート_01", "カロン_01")
    t75_isolated_blocked = all(
        fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, s, True)).decision
        == Decision.INVALID_SELF_REF_OR_TAMPER
        for s in isolated_jp_confusables
    )
    t75_legit_allowed = all(
        fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, s, True)).decision
        == Decision.AXIOMATIC_POSTULATE_ISOLATED
        for s in legit_jp_words
    )
    t75_passed = t75_isolated_blocked and t75_legit_allowed

    out_t76_ar = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi\u064binv", True))
    out_t76_he = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi\u05b0inv", True))
    t76_passed = (
        out_t76_ar.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t76_he.decision == Decision.INVALID_SELF_REF_OR_TAMPER
    )

    out_t77_dragon = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "M_\u9f99_Intact", True))
    out_t77_han = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "M_\u6c49_Intact", True))
    t77_passed = (
        out_t77_dragon.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t77_han.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and out_t64_jp_lat.decision == Decision.AXIOMATIC_POSTULATE_ISOLATED
    )

    jp_punct_legit = ("カロン・モデル", "資料、補足", "注。", "「魂モデル」")
    out_t78_lat_dot = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi\u30fbinv", True))
    t78_passed = (
        all(
            fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, s, True)).decision
            == Decision.AXIOMATIC_POSTULATE_ISOLATED
            for s in jp_punct_legit
        )
        and out_t78_lat_dot.decision == Decision.INVALID_SELF_REF_OR_TAMPER
    )

    g1_low_spec = RegimeSpec("G1_LOW", "x", 310.0, 1.0, 1.0, 1.0, 1.0, 3.5)
    g1_high_spec = RegimeSpec("G1_HIGH", "x", 310.0, 20.0, 1.0, 1.0, 1.0, 3.5)
    g1_near_spec = RegimeSpec("G1_NEAR", "x", 310.0, 3.854369, 1.0, 1.0 - 1e-16, 1.0, 3.5)
    g1_low_res = simulate_corridor_regime(g1_low_spec, n_u=11, n_tau=11, n_eta=11)
    g1_high_res = simulate_corridor_regime(g1_high_spec, n_u=11, n_tau=11, n_eta=11)
    g1_near_res = simulate_corridor_regime(g1_near_spec, n_u=11, n_tau=11, n_eta=11)
    t79_passed = (
        g1_low_res["u_min_at_tau0"] is None
        and g1_high_res["u_min_at_tau0"] == 0.0
        and (g1_near_res["u_min_at_tau0"] is None or 0.0 <= g1_near_res["u_min_at_tau0"] <= 1.0)
    )

    iter_bypass_samples = ("口々", "一々", "口ゝ", "口ヽ", "一〆", "日々")
    iter_legit_samples = ("人々_01", "時々_01")
    t80_passed = (
        all(
            fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, s, True)).decision
            == Decision.INVALID_SELF_REF_OR_TAMPER
            for s in iter_bypass_samples
        )
        and all(
            fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, s, True)).decision
            == Decision.AXIOMATIC_POSTULATE_ISOLATED
            for s in iter_legit_samples
        )
    )

    cross_mn_samples = ("Psi\u3099inv", "か\u0301", "\u0301A", "1\u0301", "魂\u3099")
    t81_passed = (
        all(
            fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, s, True)).decision
            == Decision.INVALID_SELF_REF_OR_TAMPER
            for s in cross_mn_samples
        )
        and out_t57_vis_accent.decision == Decision.AXIOMATIC_POSTULATE_ISOLATED
        and out_t57_vis_dakuten.decision == Decision.AXIOMATIC_POSTULATE_ISOLATED
    )

    unsafe_paths = (
        Path("/tmp/../etc/x.png"),
        Path("../escape.png"),
        Path("/tmp/abs_outside.png"),
        Path("output.txt"),
        Path(".png"),
    )
    t82_passed = (
        all(
            not _validate_plot_bundle([zero_gamma_res], p, 3)
            and try_save_phase_plots([zero_gamma_res], p) is None
            for p in unsafe_paths
        )
        and _validate_plot_bundle([zero_gamma_res], Path("safe_sub_nonexistent/valid.png"), 3)
        and _validate_plot_bundle(
            [zero_gamma_res],
            Path("safe_sub_nonexistent/valid.png"),
            3,
            allowed_base_dir=Path.cwd(),
        )
    )

    stacked_mn_samples = ("A" + "\u20d0" * 10, "A" + "\u0301" * 3, "か\u3099\u3099")
    out_t83_two_mn = fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "a\u0302\u0301", True))
    t83_passed = (
        all(
            fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, s, True)).decision
            == Decision.INVALID_SELF_REF_OR_TAMPER
            for s in stacked_mn_samples
        )
        and out_t83_two_mn.decision == Decision.AXIOMATIC_POSTULATE_ISOLATED
    )

    launder_samples = ("A口魂", "A一魂", "A口魂・モデル", "A_口魂", "0口魂", "口魂0")
    legit_control_samples = ("一郎_01", "コーヒー_01", "ノート_01", "カロン・モデル")
    t84_passed = (
        all(
            fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, s, True)).decision
            == Decision.INVALID_SELF_REF_OR_TAMPER
            for s in launder_samples
        )
        and all(
            fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, s, True)).decision
            == Decision.AXIOMATIC_POSTULATE_ISOLATED
            for s in legit_control_samples
        )
    )

    with tempfile.TemporaryDirectory() as tmp_dir_str:
        tmp_base = Path(tmp_dir_str)
        existing_png = tmp_base / "existing.png"
        existing_png.write_bytes(b"ORIGINAL")
        val_existing_false = not _validate_plot_bundle([zero_gamma_res], existing_png, 3, allowed_base_dir=tmp_base)
        save_existing_none = try_save_phase_plots([zero_gamma_res], existing_png, allowed_base_dir=tmp_base) is None
        content_unchanged = existing_png.read_bytes() == b"ORIGINAL"

        fresh_png = tmp_base / "sub" / "fresh.png"
        first_write_ok = _write_bytes_exclusive_nofollow(fresh_png, b"FIRST_PAYLOAD", allowed_base_dir=tmp_base)
        second_write_blocked = not _write_bytes_exclusive_nofollow(fresh_png, b"SECOND_OVERWRITE", allowed_base_dir=tmp_base)
        fresh_unchanged = fresh_png.read_bytes() == b"FIRST_PAYLOAD"

        existing_manifest = tmp_base / "corridor_audit_manifest.json"
        existing_manifest.write_bytes(b"ORIGINAL")
        manifest_overwrite_none = try_save_audit_manifest({"k": 1}, existing_manifest, allowed_base_dir=tmp_base) is None
        manifest_unchanged = existing_manifest.read_bytes() == b"ORIGINAL"
        fresh_manifest = tmp_base / "fresh_manifest.json"
        fresh_manifest_meta = try_save_audit_manifest({"k": 2}, fresh_manifest, allowed_base_dir=tmp_base)
        fresh_manifest_ok = (
            fresh_manifest_meta is not None
            and fresh_manifest.exists()
            and hashlib.sha256(fresh_manifest.read_bytes()).hexdigest() == fresh_manifest_meta["sha256"]
            and try_save_audit_manifest({"k": 3}, fresh_manifest, allowed_base_dir=tmp_base) is None
        )

        partial_target = tmp_base / "partial_retry.png"

        def _failing_writer(fp: BinaryIO) -> None:
            fp.write(b"PARTIAL_BYTES")
            fp.flush()
            raise OSError("simulated mid-write I/O error")

        failed_write_false = not _write_stream_exclusive_nofollow(
            partial_target, _failing_writer, allowed_base_dir=tmp_base, allowed_suffix=".png"
        )
        partial_cleaned_up = not partial_target.exists() and not partial_target.is_symlink()
        retry_after_cleanup_ok = _write_bytes_exclusive_nofollow(
            partial_target, b"CLEAN_RETRY_BYTES", allowed_base_dir=tmp_base, allowed_suffix=".png"
        )
        retry_content_ok = partial_target.exists() and partial_target.read_bytes() == b"CLEAN_RETRY_BYTES"

        missing_base = tmp_base / "nonexistent_base_dir"
        missing_single_png = missing_base / "single.png"
        missing_val_false = not _validate_plot_bundle([zero_gamma_res], missing_single_png, 3, allowed_base_dir=missing_base)
        missing_plot_none = try_save_phase_plots([zero_gamma_res], missing_single_png, allowed_base_dir=missing_base) is None
        missing_write_false = not _write_bytes_exclusive_nofollow(
            missing_single_png, b"X", allowed_base_dir=missing_base, allowed_suffix=".png"
        )
        existing_single_png = tmp_base / "single_ok.png"
        existing_single_val_true = _validate_plot_bundle([zero_gamma_res], existing_single_png, 3, allowed_base_dir=tmp_base)
        existing_single_write_true = _write_bytes_exclusive_nofollow(
            existing_single_png, b"SINGLE_OK", allowed_base_dir=tmp_base, allowed_suffix=".png"
        )

        # T97: K4 — writer_fn が final_target を別 inode ファイルへ置換して失敗した場合でも、
        #           lstat inode 照合により置換ファイルを誤って unlink しないこと
        swap_target = tmp_base / "swap_guard.png"
        swap_donor = tmp_base / "swap_donor.tmp"
        swap_donor.write_bytes(b"REPLACED_EXTERNAL")

        t97_swap_errors: List[BaseException] = []

        def _replacing_writer(fp: BinaryIO) -> None:
            fp.write(b"ORIGINAL_PARTIAL")
            fp.flush()
            fp.close()
            try:
                os.replace(str(swap_donor), str(swap_target))
            except OSError as exc:  # v2.2.26: 非 POSIX 契約の観測用に記録して再送出（挙動は不変）
                t97_swap_errors.append(exc)
                raise
            raise OSError("simulated failure after external path replacement")

        swap_write_false = not _write_stream_exclusive_nofollow(
            swap_target, _replacing_writer, allowed_base_dir=tmp_base, allowed_suffix=".png"
        )
        swap_preserved = swap_target.exists() and swap_target.read_bytes() == b"REPLACED_EXTERNAL"
        # v2.2.26 (H1) 非 POSIX 契約: OS ロックで置換が阻止され、自作成ファイルは回収済み・donor は無傷
        t97_lock_contract = (
            swap_write_false
            and len(t97_swap_errors) == 1 and _is_open_handle_lock_error(t97_swap_errors[0])
            and not swap_target.exists() and not swap_target.is_symlink()
            and swap_donor.is_file() and swap_donor.read_bytes() == b"REPLACED_EXTERNAL"
        )
        # POSIX 契約: 置換が成立し (ロック例外なし)、置換後の別 inode ファイルを誤削除しない
        t97_posix_contract = swap_write_false and swap_preserved and not t97_swap_errors

    t85_passed = val_existing_false and save_existing_none and content_unchanged
    t86_passed = first_write_ok and second_write_blocked and fresh_unchanged
    t89_passed = manifest_overwrite_none and manifest_unchanged and fresh_manifest_ok
    t92_passed = failed_write_false and partial_cleaned_up and retry_after_cleanup_ok and retry_content_ok
    t93_passed = (
        missing_val_false
        and missing_plot_none
        and missing_write_false
        and existing_single_val_true
        and existing_single_write_true
    )

    too_many_4 = [zero_gamma_res] * 4
    too_many_1000 = [zero_gamma_res] * 1000
    t87_passed = (
        not _validate_plot_bundle(too_many_4, Path("valid_nonexistent_t87a.png"), 3)
        and try_save_phase_plots(too_many_4, Path("valid_nonexistent_t87a.png")) is None
        and not _validate_plot_bundle(too_many_1000, Path("valid_nonexistent_t87b.png"), 3)
        and try_save_phase_plots(too_many_1000, Path("valid_nonexistent_t87b.png")) is None
    )

    jis_src = inspect.getsource(_is_jis_japanese_char)
    t88_passed = (
        "cp932" not in jis_src
        and "euc_jis_2004" in jis_src
        and not _is_jis_japanese_char("\u9f99")
        and not _is_jis_japanese_char("\u6c49")
        and _is_jis_japanese_char("魂")
        and _is_jis_japanese_char("一")
        and _is_jis_japanese_char("郎")
    )

    second_v3d_tampered = dict(v0_res)
    second_v3d_tampered["_arrays"] = dict(v0_res["_arrays"], viable_3d=np.ones((11, 11, 11), dtype=bool))
    second_eta_tampered = dict(v0_res)
    second_eta_tampered["_arrays"] = dict(v0_res["_arrays"], eta_grid=np.linspace(0.1, 0.2, 11))
    t90_passed = (
        _validate_plot_bundle([zero_gamma_res, v0_res], Path("valid_nonexistent_t90.png"), 3)
        and not _validate_plot_bundle([zero_gamma_res, second_v3d_tampered], Path("bad_t90a.png"), 3)
        and try_save_phase_plots([zero_gamma_res, second_v3d_tampered], Path("bad_t90a.png")) is None
        and not _validate_plot_bundle([zero_gamma_res, second_eta_tampered], Path("bad_t90b.png"), 3)
        and try_save_phase_plots([zero_gamma_res, second_eta_tampered], Path("bad_t90b.png")) is None
    )

    dom_conflict, outs_conflict = fw.evaluate_composite([
        Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi_inv", True),
        Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi_inv2", True),
    ])
    dom_same_ba, outs_same_ba = fw.evaluate_composite([
        Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi_inv", True),
        Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi_inv", True),
    ])
    t91_passed = (
        dom_conflict == Effect.HOLD_EPIST
        and all(o.decision == Decision.TYPE_ERROR_EPISTEMIC for o in outs_conflict)
        and all(o.effects == (Effect.HOLD_EPIST,) for o in outs_conflict)
        and all(o.issued_postulate is None for o in outs_conflict)
        and all(len(o.structural_hazards) == 0 for o in outs_conflict)
        and all(any("Conflicting bridge axioms" in e for e in o.epistemic_failures) for o in outs_conflict)
        and dom_same_ba == Effect.AXIOM_SHIFT
        and all(o.issued_postulate is not None and o.issued_postulate.bridge_axiom_name == "Psi_inv" for o in outs_same_ba)
    )

    # T94: K1 — TAMPER 混じり複合で、公理発行済み outcome の decision も INVALID_SELF_REF_OR_TAMPER になること
    t94_passed = (
        dom_tamper_comp == Effect.ABORT_STRUCT
        and comp_tamper_outs[0].decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and comp_tamper_outs[0].issued_postulate is None
        and any("TAMPER" in s for s in comp_tamper_outs[0].structural_failures)
        and comp_tamper_outs[1].decision == Decision.INVALID_SELF_REF_OR_TAMPER
    )

    # T95: K2 — ledger 用 validator (_validate_regime_ledger_item) が未検証要約フィールドの改ざんを拒否すること
    bad_ledger_fracs = dict(
        zero_gamma_res,
        uncontrolled_2d_fractions={
            "viable_corridor": 0.999999,
            "gestalt_collapse_abort_struct": 0.0,
            "low_snr_hold_epist": 0.0,
        },
    )
    bad_ledger_vol = dict(zero_gamma_res, coarse_grained_3d_viable_volume_fraction=0.999999)
    bad_ledger_umin = dict(zero_gamma_res, u_min_at_tau0=0.5)
    bad_ledger_grid = dict(zero_gamma_res, grid_shape={"n_u": 11, "n_tau": 11, "n_eta": 11, "total_cells": 999})
    bad_ledger_snr = dict(zero_gamma_res, snr_req=999.0)
    bad_ledger_tau = dict(zero_gamma_res, u0_tau_close_s=0.123456)
    bad_ledger_desc = dict(zero_gamma_res, description="tampered description")
    t95_passed = (
        _validate_regime_ledger_item(zero_gamma_res)
        and _validate_regime_ledger_item(v0_res)
        and _validate_regime_ledger_item(low_snr_res)
        and all(
            not _validate_regime_ledger_item(d)
            for d in (
                bad_ledger_fracs,
                bad_ledger_vol,
                bad_ledger_umin,
                bad_ledger_grid,
                bad_ledger_snr,
                bad_ledger_tau,
                bad_ledger_desc,
            )
        )
    )

    # T96: K3 — description にキリル/ギリシャ/全角互換文字を含む RegimeSpec 拒否 & 正当日英説明文保全 & docstring 明記
    spec_doc = RegimeSpec.__doc__ or ""
    legit_jp_desc_spec = RegimeSpec("JP_DESC_OK", "310 K の基準モデル（一例として記録）。", 310.0, 20.0, 1.0, 0.5, 1.0, 3.5)
    t96_passed = (
        _raises_val_err(lambda: RegimeSpec("BAD_D1", "\u0420si description", 310.0, 20.0, 1.0, 0.5, 1.0, 3.5))
        and _raises_val_err(lambda: RegimeSpec("BAD_D2", "\uff2d fullwidth desc", 310.0, 20.0, 1.0, 0.5, 1.0, 3.5))
        and _raises_val_err(lambda: RegimeSpec("BAD_D3", "greek \u03bc desc", 310.0, 20.0, 1.0, 0.5, 1.0, 3.5))
        and legit_jp_desc_spec.name == "JP_DESC_OK"
        and "non-display internal note" in spec_doc
    )

    # T97: K4 — 置換ファイル非誤削除 & 内部専用脅威モデルの docstring 明記
    writer_doc = _write_stream_exclusive_nofollow.__doc__ or ""
    t97_passed = (
        (t97_lock_contract if _OPEN_HANDLE_LOCK_CONTRACT else t97_posix_contract)
        and "内部専用" in writer_doc
        and "脅威モデル" in writer_doc
    )

    # ---------------- v2.2.23 / L3 regression (T102, T106) ----------------
    def _mk_desc_spec(desc: str) -> RegimeSpec:
        return RegimeSpec("DESC_CHECK", desc, 310.0, 20.0, 1.0, 0.5, 1.0, 3.5)

    t102_legit_descs = (
        "310 K の基準モデル（一例：〜）。",
        "310 K の基準モデル（一例として記録）。",
        "注記：値は暫定！ 要確認？ 【参考】…",
        "資料、補足「魂モデル」『注』※ 〔仮〕",
    )
    t102_compat_bad = (
        "基準モデル\uff2d",      # Ｍ
        "値は\uff11です",        # １
        "\uff21\uff22 desc",     # ＡＢ
        "段階\u2163",            # Ⅳ (-> IV)
        "温度 310\u2103",        # ℃ (-> °C)
    )
    t102_legit_ok = all(not _raises_val_err(lambda d=d: _mk_desc_spec(d)) for d in t102_legit_descs)
    t102_bad_rejected = all(_raises_val_err(lambda d=d: _mk_desc_spec(d)) for d in t102_compat_bad)
    t102_allowlist_sane = (
        all(unicodedata.normalize("NFKC", ch) == ch for ch in DESCRIPTION_ALLOWED_CJK_PUNCTUATION)
        and all(
            all(ord(c) < 128 and not c.isalnum() for c in unicodedata.normalize("NFKC", ch))
            for ch in DESCRIPTION_ALLOWED_FULLWIDTH_PUNCTUATION
        )
    )
    t102_ident_still_strict = (
        fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "モデル（一例）", True)).decision
        == Decision.INVALID_SELF_REF_OR_TAMPER
    )
    t102_passed = t102_legit_ok and t102_bad_rejected and t102_allowlist_sane and t102_ident_still_strict

    t106_bad_descs = ("Psi\u30fbinv の説明", "A\u30fbB", "M\u30fb1", "\u30fb先頭", "末尾\u30fb", "Psi\u30fbモデル")
    t106_ok_descs = ("カロン\u30fbモデルの説明", "魂\u30fbモデル")
    spec_doc_v2223 = RegimeSpec.__doc__ or ""
    t106_passed = (
        all(_raises_val_err(lambda d=d: _mk_desc_spec(d)) for d in t106_bad_descs)
        and all(not _raises_val_err(lambda d=d: _mk_desc_spec(d)) for d in t106_ok_descs)
        and fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi\u30fbinv", True)).decision
        == Decision.INVALID_SELF_REF_OR_TAMPER
        and "PNG" in spec_doc_v2223
        and "マニフェスト" in spec_doc_v2223
        and "検証対象" in spec_doc_v2223
    )
    # v2.2.24 (LOW): 非描画契約を docstring だけでなく実出力で確認する
    t106_marker_parts = ("T106MARKER", "非描画確認")
    t106_spec_a = RegimeSpec("T106_RENDER", "T106MARKER カロン・モデル 非描画確認 A", 310.0, 20.0, 1.0, 0.5, 1.0, 3.5)
    t106_spec_b = RegimeSpec("T106_RENDER", "別の説明文 B", 310.0, 20.0, 1.0, 0.5, 1.0, 3.5)
    t106_res_a = simulate_corridor_regime(t106_spec_a, n_u=11, n_tau=11, n_eta=11)
    t106_res_b = simulate_corridor_regime(t106_spec_b, n_u=11, n_tau=11, n_eta=11)
    t106_ascii = render_ascii_phase_slice(t106_res_a)
    with tempfile.TemporaryDirectory() as tmp106:
        b106 = Path(tmp106)
        p106a = b106 / "t106_a.png"
        p106b = b106 / "t106_b.png"
        meta106a = try_save_phase_plots([t106_res_a], p106a, allowed_base_dir=b106)
        meta106b = try_save_phase_plots([t106_res_b], p106b, allowed_base_dir=b106)
        png106a = p106a.read_bytes() if p106a.exists() else b""
        png106b = p106b.read_bytes() if p106b.exists() else b""
    t106_nondisplay = (
        meta106a is not None and meta106b is not None and png106a != b""
        and all(m not in t106_ascii for m in t106_marker_parts)
        and all(m not in str(p106a) and m not in json.dumps(meta106a, ensure_ascii=False) for m in t106_marker_parts)
        and all(m.encode("utf-8") not in png106a for m in t106_marker_parts)
        and png106a == png106b  # description だけが異なる 2 レジームの PNG がバイト一致 = description は描画に影響しない
    )
    t106_passed = t106_passed and t106_nondisplay

    # ---------------- v2.2.23 / L1 regression (T98, T99) ----------------
    def _ba_q() -> Query:
        return Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi_inv", True)

    q_nodown = Query(issued_post, "OpenProxy", Level.L4)
    q_nodown_ba = Query(ba_tagged_term, "Emp", Level.L2)
    q_silent = Query(term_ok, "Onto", Level.L6)
    q_silent_l6 = Query(term_l6_ev, "Emp", Level.L2)
    q_collapse = Query(term_collapse, "OpenProxy", Level.L4)
    q_domain = Query(term_ok, "OpenProxy", Level.L2)
    q_tamper = Query(_ExplodingPropertyTerm(), "OpenProxy", Level.L4)

    dom_t98, outs_t98 = fw.evaluate_composite([_ba_q(), q_nodown])
    _, outs_t98b = fw.evaluate_composite([_ba_q(), q_nodown_ba, q_silent, q_collapse])
    _, outs_t98c = fw.evaluate_composite([_ba_q(), q_nodown, q_tamper])
    t98_passed = (
        dom_t98 == Effect.ABORT_STRUCT
        and outs_t98[0].decision == Decision.INVALID_NO_DOWNCAST_VIOLATION
        and outs_t98[0].issued_postulate is None
        and len(outs_t98[0].structural_hazards) == 0
        and outs_t98[0].effects == (Effect.ABORT_STRUCT,)
        and "無効化" in outs_t98[0].public_statement
        and outs_t98[1].decision == Decision.INVALID_NO_DOWNCAST_VIOLATION
        and outs_t98b[0].decision == Decision.INVALID_NO_DOWNCAST_VIOLATION
        and outs_t98c[0].decision == Decision.INVALID_SELF_REF_OR_TAMPER
    )

    dom_t99, outs_t99 = fw.evaluate_composite([_ba_q(), q_silent])
    _, outs_t99b = fw.evaluate_composite([_ba_q(), q_silent_l6, q_collapse])
    _, outs_t99c = fw.evaluate_composite([_ba_q(), q_collapse])
    _, outs_t99d = fw.evaluate_composite([_ba_q(), q_domain])
    _, outs_t99e = fw.evaluate_composite([_ba_q(), q_domain, q_collapse])
    prio_order = [
        Decision.INVALID_SELF_REF_OR_TAMPER,
        Decision.INVALID_NO_DOWNCAST_VIOLATION,
        Decision.TYPE_ERROR_STRUCTURAL_SILENT_ABORT,
        Decision.TYPE_ERROR_STRUCTURAL_COLLAPSE,
        Decision.INVALID_LEVEL_DOMAIN,
    ]
    t99_passed = (
        dom_t99 == Effect.ABORT_STRUCT
        and outs_t99[0].decision == Decision.TYPE_ERROR_STRUCTURAL_SILENT_ABORT
        and outs_t99[0].issued_postulate is None
        and "無効化" in outs_t99[0].public_statement
        and outs_t99b[0].decision == Decision.TYPE_ERROR_STRUCTURAL_SILENT_ABORT
        and outs_t99c[0].decision == Decision.TYPE_ERROR_STRUCTURAL_COLLAPSE
        and outs_t99d[0].decision == Decision.INVALID_LEVEL_DOMAIN
        and outs_t99e[0].decision == Decision.TYPE_ERROR_STRUCTURAL_COLLAPSE
        and all(
            DECISION_ABORT_PRIORITY[a] > DECISION_ABORT_PRIORITY[b]
            for a, b in zip(prio_order, prio_order[1:])
        )
    )

    # ---------------- v2.2.23 / L2 regression (T100, T101) ----------------
    zg_alt_spec = RegimeSpec("ZERO_GAMMA", "undamped test", 300.0, 25.0, 0.0, 0.5, 1.0, 10.0)
    zg_alt_res = simulate_corridor_regime(zg_alt_spec, n_u=11, n_tau=11, n_eta=11)
    joint_spec_swap = dict(zg_alt_res, _spec=zero_gamma_spec)  # 配列+要約は別 spec と整合、_spec だけ正規
    joint_v3d_arr = np.zeros((11, 11, 11), dtype=bool)
    joint_v3d_arr[zero_gamma_res["_arrays"]["u_grid"] <= 1.0] = True
    joint_v3d = dict(zero_gamma_res, coarse_grained_3d_viable_volume_fraction=1.0)
    joint_v3d["_arrays"] = dict(zero_gamma_res["_arrays"], viable_3d=joint_v3d_arr)  # 配列と要約を同時改ざん
    t100_joint_validator = (
        not _validate_regime_ledger_item(joint_spec_swap)
        and not _validate_regime_ledger_item(joint_v3d)
        and _validate_regime_ledger_item(zg_alt_res)
    )
    with tempfile.TemporaryDirectory() as tmp_l2:
        b_l2 = Path(tmp_l2)
        valid_items = [zero_gamma_res, v0_res]
        valid_ledger = {"protocol_version": "t100", "regimes": [_strip_private_regime_keys(r) for r in valid_items]}
        p_ok = b_l2 / "ok_manifest.json"
        meta_ok = try_save_audit_manifest(valid_ledger, p_ok, allowed_base_dir=b_l2, verified_sim_results=valid_items)
        saved_text = p_ok.read_text(encoding="utf-8") if p_ok.exists() else ""
        t100_valid_saved = (
            meta_ok is not None
            and p_ok.exists()
            and hashlib.sha256(p_ok.read_bytes()).hexdigest() == meta_ok["sha256"]
            and json.loads(saved_text)["regimes"] == json.loads(json.dumps(valid_ledger["regimes"]))
            and '"_spec"' not in saved_text
            and '"_arrays"' not in saved_text
        )
        t100_verified_tampered_none = True
        for idx, bad in enumerate((bad_ledger_umin, bad_ledger_snr, joint_spec_swap, joint_v3d)):
            p_bad = b_l2 / f"tampered_verified_{idx}.json"
            r_bad = try_save_audit_manifest(
                {"regimes": [_strip_private_regime_keys(bad)]}, p_bad,
                allowed_base_dir=b_l2, verified_sim_results=[bad],
            )
            t100_verified_tampered_none = t100_verified_tampered_none and r_bad is None and not p_bad.exists()
        t100_ledger_only_none = True
        for idx, ledger_only in enumerate((
            {"regimes": [_strip_private_regime_keys(bad_ledger_umin)]},
            {"regimes": [_strip_private_regime_keys(bad_ledger_snr)]},
            {"regimes": [_strip_private_regime_keys(zero_gamma_res)]},  # 正当でも再計算不能 -> 拒否
        )):
            p_lo = b_l2 / f"ledger_only_{idx}.json"
            r_lo = try_save_audit_manifest(ledger_only, p_lo, allowed_base_dir=b_l2)
            t100_ledger_only_none = t100_ledger_only_none and r_lo is None and not p_lo.exists()
        mismatch_cases = (
            ({"regimes": [_strip_private_regime_keys(bad_ledger_umin)]}, [zero_gamma_res]),
            ({"regimes": [_strip_private_regime_keys(zero_gamma_res)]}, [zero_gamma_res, v0_res]),
            ({"protocol_version": "no_regimes_key"}, [zero_gamma_res]),
            ({"regimes": "not_a_list"}, [zero_gamma_res]),
            (valid_ledger, tuple(valid_items)),
            ({"regimes": []}, []),
        )
        t100_mismatch_none = True
        for idx, (lg, ver) in enumerate(mismatch_cases):
            p_mm = b_l2 / f"mismatch_{idx}.json"
            r_mm = try_save_audit_manifest(lg, p_mm, allowed_base_dir=b_l2, verified_sim_results=ver)  # type: ignore[arg-type]
            t100_mismatch_none = t100_mismatch_none and r_mm is None and not p_mm.exists()
    t100_passed = t100_joint_validator and t100_valid_saved and t100_verified_tampered_none and t100_ledger_only_none and t100_mismatch_none

    t101_passed = (
        _validate_regime_ledger_item(zero_gamma_res)
        and not _validate_regime_ledger_item(dict(zero_gamma_res, extra_claim="false"))
        and not _validate_regime_ledger_item(dict(zero_gamma_res, _extra_private=1))
        and not _validate_regime_ledger_item({k: v for k, v in zero_gamma_res.items() if k != "parameter_status"})
    )

    # ---------------- v2.2.23 / L4 regression (T103, T104) ----------------
    with tempfile.TemporaryDirectory() as tmp_l4:
        b_l4 = Path(tmp_l4)
        t103_target = b_l4 / "replace_on_success.png"
        t103_donor = b_l4 / "donor.tmp"
        t103_donor.write_bytes(b"DONOR_CONTENT")

        t103_lock_errors: List[BaseException] = []

        def _replace_then_return_writer(fp: BinaryIO) -> None:
            fp.write(b"OUR_BYTES")
            fp.flush()
            try:
                os.replace(str(t103_donor), str(t103_target))
            except OSError as exc:  # v2.2.26: 非 POSIX 契約の観測用に記録して再送出
                t103_lock_errors.append(exc)
                raise

        r103 = _write_stream_exclusive_nofollow(t103_target, _replace_then_return_writer, allowed_base_dir=b_l4, allowed_suffix=".png")
        t103_donor_not_accepted = r103 is False and t103_target.exists() and t103_target.read_bytes() == b"DONOR_CONTENT"
        t103_replace_lock_ok = (
            r103 is False
            and len(t103_lock_errors) == 1 and _is_open_handle_lock_error(t103_lock_errors[0])
            and not t103_target.exists() and not t103_target.is_symlink()
            and t103_donor.is_file() and t103_donor.read_bytes() == b"DONOR_CONTENT"
        )
        t103_replace_posix_ok = t103_donor_not_accepted and not t103_lock_errors

        t103_sl_target = b_l4 / "symlink_swap.png"
        t103_sl_dest = b_l4 / "elsewhere.bin"
        t103_sl_dest.write_bytes(b"ELSEWHERE")

        t103_sl_errors: List[BaseException] = []

        def _symlink_swap_writer(fp: BinaryIO) -> None:
            fp.write(b"X")
            fp.flush()
            try:
                os.unlink(str(t103_sl_target))
            except OSError as exc:  # v2.2.26: 非 POSIX 契約の観測用に記録して再送出
                t103_sl_errors.append(exc)
                raise
            os.symlink(str(t103_sl_dest), str(t103_sl_target))

        r103b = _write_stream_exclusive_nofollow(t103_sl_target, _symlink_swap_writer, allowed_base_dir=b_l4, allowed_suffix=".png")
        t103_symlink_rejected = r103b is False and t103_sl_dest.read_bytes() == b"ELSEWHERE"
        t103_symlink_lock_ok = (
            t103_symlink_rejected
            and len(t103_sl_errors) == 1 and _is_open_handle_lock_error(t103_sl_errors[0])
            and not t103_sl_target.exists() and not t103_sl_target.is_symlink()
        )
        t103_symlink_posix_ok = t103_symlink_rejected and not t103_sl_errors

        ext_ns: Dict[str, Any] = {"__name__": "external_plugin"}
        exec("def ext_writer(fp):\n    fp.write(b'EXT')\n", ext_ns)
        ext_target = b_l4 / "external.png"
        builtin_target = b_l4 / "builtin.png"
        t103_external_rejected = (
            _write_stream_exclusive_nofollow(ext_target, ext_ns["ext_writer"], allowed_base_dir=b_l4) is False
            and not ext_target.exists()
            and _write_stream_exclusive_nofollow(builtin_target, print, allowed_base_dir=b_l4) is False  # type: ignore[arg-type]
            and not builtin_target.exists()
        )
        normal_target = b_l4 / "normal.png"
        t103_normal_ok = (
            _write_bytes_exclusive_nofollow(normal_target, b"NORMAL", allowed_base_dir=b_l4)
            and normal_target.read_bytes() == b"NORMAL"
            and (os.name != "posix" or stat.S_IMODE(os.lstat(str(normal_target)).st_mode) == 0o600)
        )

        t104_env_ok = _t104_environment_supported()  # v2.2.25: 前提を満たさない環境では fchmod 経路自体を実行しない
        t104_fchmod_rejected = t104_chmod_rejected = t104_hardlink_rejected = False
        if t104_env_ok:
            t104_target = b_l4 / "fchmod_777.png"

            def _fchmod_writer(fp: BinaryIO) -> None:
                fp.write(b"Y")
                fp.flush()
                os.fchmod(fp.fileno(), 0o777)

            r104 = _write_stream_exclusive_nofollow(t104_target, _fchmod_writer, allowed_base_dir=b_l4, allowed_suffix=".png")
            t104_fchmod_rejected = r104 is False and not t104_target.exists()

            t104_target_b = b_l4 / "chmod_644.png"

            def _path_chmod_writer(fp: BinaryIO) -> None:
                fp.write(b"Z")
                fp.flush()
                os.chmod(str(t104_target_b), 0o644)

            r104b = _write_stream_exclusive_nofollow(t104_target_b, _path_chmod_writer, allowed_base_dir=b_l4, allowed_suffix=".png")
            t104_chmod_rejected = r104b is False and not t104_target_b.exists()

            t104_target_c = b_l4 / "hardlink.png"
            t104_alias = b_l4 / "hardlink_alias.bin"

            def _hardlink_writer(fp: BinaryIO) -> None:
                fp.write(b"H")
                fp.flush()
                os.link(str(t104_target_c), str(t104_alias))

            r104c = _write_stream_exclusive_nofollow(t104_target_c, _hardlink_writer, allowed_base_dir=b_l4, allowed_suffix=".png")
            t104_hardlink_rejected = r104c is False and not t104_target_c.exists()

    if _OPEN_HANDLE_LOCK_CONTRACT:  # v2.2.26 (H1): 非 POSIX のオープンハンドルロック契約
        t103_swap_contract = t103_replace_lock_ok and t103_symlink_lock_ok
    else:  # POSIX: 置換成立後の事後検出契約（v2.2.25 と同一条件 + ロック例外なし）
        t103_swap_contract = t103_replace_posix_ok and t103_symlink_posix_ok
    t103_passed = t103_swap_contract and t103_external_rejected and t103_normal_ok
    t104_passed = t104_env_ok and t104_fchmod_rejected and t104_chmod_rejected and t104_hardlink_rejected

    # ---------------- v2.2.23 / L5 regression (T105) ----------------
    t105_block = ("目1", "田1", "土1", "士1", "干1", "エ1", "モデル1", "1目", "Psi_目1", "か\u30991", "目12_x")
    t105_allow = ("目", "一郎_01", "魂モデル_A01", "カロン・モデル", "目_A01", "カロン_01", "人々_01")
    t105_blocked = all(
        fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, s, True)).decision
        == Decision.INVALID_SELF_REF_OR_TAMPER
        for s in t105_block
    )
    t105_allowed = all(
        fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, s, True)).decision
        == Decision.AXIOMATIC_POSTULATE_ISOLATED
        for s in t105_allow
    )
    t105_rule_scope = (
        _has_japanese_ascii_alnum_contact("目1")
        and _has_japanese_ascii_alnum_contact("目A1")  # v2.2.25: 旧数字隣接規則を統合したため目A1 も同一規則で TAMPER
        and not _has_japanese_ascii_alnum_contact("目_1")
        and not _raises_val_err(lambda: RegimeSpec("DESC_T105", "第1章の 310 K 基準モデル（目1 は説明文中の表記）。", 310.0, 20.0, 1.0, 0.5, 1.0, 3.5))
        and _raises_val_err(lambda: RegimeSpec("実験2", "x", 310.0, 20.0, 1.0, 0.5, 1.0, 3.5))
        and not _raises_val_err(lambda: RegimeSpec("実験_2", "x", 310.0, 20.0, 1.0, 0.5, 1.0, 3.5))
    )
    t105_passed = t105_blocked and t105_allowed and t105_rule_scope

    # ---------------- v2.2.24 / L2 regression (T107, T108) ----------------
    fr0_t107 = dict(zero_gamma_res["uncontrolled_2d_fractions"])
    k0_t107 = max(fr0_t107, key=lambda k: fr0_t107[k])
    fr_plus_t107 = dict(fr0_t107)
    fr_plus_t107[k0_t107] = fr0_t107[k0_t107] + 1e-6
    eta_max2_nudged = dict(zero_gamma_res)
    eta_max2_nudged["_arrays"] = dict(zero_gamma_res["_arrays"], eta_max2=zero_gamma_res["_arrays"]["eta_max2"] * (1.0 + 1e-9))
    t107_micro = (
        dict(zero_gamma_res, u_min_at_tau0=-1e-6),
        dict(v0_res, u0_tau_over_s=-1e-6),
        dict(low_snr_res, coarse_grained_3d_viable_volume_fraction=-1e-6),
        dict(zero_gamma_res, uncontrolled_2d_fractions=fr_plus_t107),
        dict(zero_gamma_res, eta_clone=zero_gamma_res["eta_clone"] + 1e-7),
        dict(zero_gamma_res, temperature_k=zero_gamma_res["temperature_k"] * (1.0 + 1e-12)),
        dict(zero_gamma_res, u_min_at_tau0=0),
        eta_max2_nudged,
        joint_spec_swap,
        joint_v3d,
    )
    with tempfile.TemporaryDirectory() as tmp107:
        b107 = Path(tmp107)
        t107_all_rejected = True
        for idx, bad in enumerate(t107_micro):
            p107 = b107 / f"micro_{idx}.json"
            v107 = _validate_regime_ledger_item(bad)
            r107 = try_save_audit_manifest(
                {"regimes": [_strip_private_regime_keys(bad)]}, p107,
                allowed_base_dir=b107, verified_sim_results=[bad],
            )
            t107_all_rejected = t107_all_rejected and (not v107) and r107 is None and not p107.exists()
        valid107 = [zero_gamma_res, v0_res, low_snr_res]
        p_ok107 = b107 / "valid.json"
        r_ok107 = try_save_audit_manifest(
            {"regimes": [_strip_private_regime_keys(r) for r in valid107]}, p_ok107,
            allowed_base_dir=b107, verified_sim_results=valid107,
        )
        saved107 = json.loads(p_ok107.read_text(encoding="utf-8"))["regimes"] if p_ok107.exists() else None
        regen107 = [_strip_private_regime_keys(_recompute_expected_regime(r)) for r in valid107]  # type: ignore[arg-type]
        t107_valid_saved = r_ok107 is not None and saved107 == json.loads(json.dumps(regen107))
    zg_pub = _strip_private_regime_keys(zero_gamma_res)
    t107_sanity = (
        _regime_summary_physically_sane(zg_pub)
        and _regime_summary_physically_sane(_strip_private_regime_keys(v0_res))
        and _regime_summary_physically_sane(_strip_private_regime_keys(low_snr_res))
        and not _regime_summary_physically_sane(dict(zg_pub, u_min_at_tau0=-1e-6))
        and not _regime_summary_physically_sane(dict(zg_pub, coarse_grained_3d_viable_volume_fraction=1.5))
        and not _regime_summary_physically_sane(dict(zg_pub, uncontrolled_2d_fractions={
            "viable_corridor": 0.6, "gestalt_collapse_abort_struct": 0.6, "low_snr_hold_epist": 0.0}))
        and not _regime_summary_physically_sane(dict(_strip_private_regime_keys(v0_res), u0_tau_over_s=-1e-6))
    )
    t107_passed = t107_all_rejected and t107_valid_saved and t107_sanity

    arr_extra_t108 = dict(zero_gamma_res)
    arr_extra_t108["_arrays"] = dict(zero_gamma_res["_arrays"], extra=1)
    t108_items = (
        dict(zero_gamma_res, description=_EvilStrSubclass(zero_gamma_res["description"])),
        dict(zero_gamma_res, description=_EvilEqObj(), parameter_status=_EvilEqObj()),
        dict(zero_gamma_res, parameter_status=_EvilStrSubclass("constitutive_benchmark")),
        dict(zero_gamma_res, regime=_EvilStrSubclass(zero_gamma_res["regime"])),
        arr_extra_t108,
    )
    with tempfile.TemporaryDirectory() as tmp108:
        b108 = Path(tmp108)
        t108_rejected = True
        for idx, bad in enumerate(t108_items):
            p108 = b108 / f"spoof_{idx}.json"
            v108 = _validate_regime_ledger_item(bad)
            r108 = try_save_audit_manifest(
                {"regimes": [_strip_private_regime_keys(bad)]}, p108,
                allowed_base_dir=b108, verified_sim_results=[bad],
            )
            t108_rejected = t108_rejected and (not v108) and r108 is None and not p108.exists()
        spoof_ledger_regime = dict(_strip_private_regime_keys(zero_gamma_res), description=_EvilStrSubclass(zero_gamma_res["description"]))
        p_sl108 = b108 / "spoof_ledger.json"
        t108_ledger_spoof_none = (
            try_save_audit_manifest({"regimes": [spoof_ledger_regime]}, p_sl108, allowed_base_dir=b108, verified_sim_results=[zero_gamma_res]) is None
            and not p_sl108.exists()
        )
        t108_meta_none = True
        for idx, lg in enumerate((
            {"note": _EvilStrSubclass("x")}, {"value": np.float64(1.0)}, {"tuple": (1, 2)}, {1: "int key"}, {"nan": math.nan},
        )):
            p_m108 = b108 / f"meta_{idx}.json"
            t108_meta_none = t108_meta_none and try_save_audit_manifest(lg, p_m108, allowed_base_dir=b108) is None and not p_m108.exists()  # type: ignore[arg-type]
        t108_meta_ok = try_save_audit_manifest(
            {"k": [1, 2.5, "s", None, True, {"x": "y"}]}, b108 / "meta_ok.json", allowed_base_dir=b108
        ) is not None
    t108_passed = t108_rejected and t108_ledger_spoof_none and t108_meta_none and t108_meta_ok

    # ---------------- v2.2.24 / L1 regression (T109) ----------------
    q_d4_t109 = Query(term_self_ref, "OpenProxy", Level.L4)
    q_d6_t109 = Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi_inv", False)
    _, o109a = fw.evaluate_composite([_ba_q(), q_nodown, q_d4_t109])
    _, o109b = fw.evaluate_composite([_ba_q(), q_d4_t109])
    _, o109c = fw.evaluate_composite([_ba_q(), q_d6_t109, q_nodown])
    _, o109d = fw.evaluate_composite([_ba_q(), q_d4_t109, q_silent])
    _, o109e = fw.evaluate_composite([_ba_q(), q_tamper, q_d6_t109])
    _, o109f = fw.evaluate_composite([_ba_q(), q_d4_t109, q_nodown_ba])
    ba_d4_term_t109 = EvidenceTerm(
        "M_BA_D4", Level.L4, "A_k*", LayerIWitnesses(True, 0.94, True, tel_viable, False, True),
        origin_context=OriginContext.AXIOMATIC_GAMMA_BA,
    )
    ba_bad_name_t109 = EvidenceTerm(" bad name", Level.L4, "A_k*", w_ok, origin_context=OriginContext.AXIOMATIC_GAMMA_BA)
    s109_ba_d4 = fw.evaluate(Query(ba_d4_term_t109, "Emp", Level.L2))
    s109_ba_bad = fw.evaluate(Query(ba_bad_name_t109, "Emp", Level.L2))
    single_vs_comp_t109 = all(
        fw.evaluate_composite([q])[1][0].decision == fw.evaluate(q).decision
        for q in (q_nodown, q_d4_t109, q_d6_t109, q_silent, q_collapse, q_domain, q_tamper, Query(ba_d4_term_t109, "Emp", Level.L2))
    )
    module_src_t109 = inspect.getsource(inspect.getmodule(ClaimFirewallV2226))  # type: ignore[arg-type]
    t109_decl = (
        f"#   {DECLARED_PRECEDENCE_STR}\n" in module_src_t109
        and DECLARED_PRECEDENCE_STR in (ClaimFirewallV2226.__doc__ or "")
        and '"decision_precedence": DECLARED_PRECEDENCE_STR' in inspect.getsource(main)
        and all(PRECEDENCE_CODE_PRIORITY[a] > PRECEDENCE_CODE_PRIORITY[b] for a, b in zip(DECLARED_PRECEDENCE, DECLARED_PRECEDENCE[1:]))
    )
    t109_passed = (
        o109a[0].decision == Decision.INVALID_NO_DOWNCAST_VIOLATION
        and o109a[0].precedence_code == "NO_DOWNCAST"
        and o109a[0].issued_postulate is None
        and o109a[2].decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and o109a[2].precedence_code == "D4"
        and o109b[0].decision == Decision.INVALID_SELF_REF_OR_TAMPER and o109b[0].precedence_code == "D4"
        and o109c[0].decision == Decision.INVALID_SELF_REF_OR_TAMPER and o109c[0].precedence_code == "D6_UNDECLARED"
        and o109d[0].decision == Decision.INVALID_SELF_REF_OR_TAMPER and o109d[0].precedence_code == "D4"
        and o109e[0].precedence_code == "TAMPER"
        and o109f[0].decision == Decision.INVALID_NO_DOWNCAST_VIOLATION
        and s109_ba_d4.decision == Decision.INVALID_NO_DOWNCAST_VIOLATION
        and s109_ba_bad.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and single_vs_comp_t109
        and t109_decl
    )
    # v2.2.25: '[includes TAMPER in composite]' タグは実際に TAMPER コードの query を含む場合だけ付与される
    t109_tag_text = "[includes TAMPER in composite]"

    def _has_tag_t109(o: AuditOutcome) -> bool:
        return t109_tag_text in o.return_type or any(t109_tag_text in s for s in o.structural_failures)

    _, o109t = fw.evaluate_composite([_ba_q(), q_tamper, q_nodown])
    t109_tag_ok = (
        not any(_has_tag_t109(x[0]) for x in (o109a, o109b, o109c, o109d, o109f))
        and "dominant precedence: NO_DOWNCAST" in o109a[0].return_type
        and "dominant precedence: D4" in o109b[0].return_type
        and "dominant precedence: D6_UNDECLARED" in o109c[0].return_type
        and _has_tag_t109(o109e[0]) and "dominant precedence: TAMPER" in o109e[0].return_type
        and _has_tag_t109(o109t[0]) and o109t[0].precedence_code == "TAMPER"
    )
    t109_passed = t109_passed and t109_tag_ok

    # ---------------- v2.2.24 / L4 regression (T110) ----------------
    with tempfile.TemporaryDirectory() as tmp110:
        b110 = Path(tmp110)
        (b110 / "sub").mkdir()
        t110_target = b110 / "sub" / "file.png"

        t110_lock_errors: Dict[str, List[BaseException]] = {"a": [], "b": [], "c": []}

        def _intermediate_symlink_swap_writer(fp: BinaryIO) -> None:
            fp.write(b"S")
            fp.flush()
            try:
                os.rename(str(b110 / "sub"), str(b110 / "sub_real"))
            except OSError as exc:  # v2.2.26: 非 POSIX 契約の観測用に記録して再送出
                t110_lock_errors["a"].append(exc)
                raise
            os.symlink(str(b110 / "sub_real"), str(b110 / "sub"))

        r110a = _write_stream_exclusive_nofollow(t110_target, _intermediate_symlink_swap_writer, allowed_base_dir=b110, allowed_suffix=".png")
        t110_swap_rejected = r110a is False and (b110 / "sub").is_symlink()
        t110_swap_cleaned = (not _POSIX_DIRFD_WRITE) or not (b110 / "sub_real" / "file.png").exists()
        t110a_lock_ok = (
            r110a is False
            and len(t110_lock_errors["a"]) == 1 and _is_open_handle_lock_error(t110_lock_errors["a"][0])
            and (b110 / "sub").is_dir() and not (b110 / "sub").is_symlink()
            and not (b110 / "sub_real").exists() and not (b110 / "sub_real").is_symlink()
            and not t110_target.exists()
        )

        (b110 / "a" / "b").mkdir(parents=True)
        t110_target2 = b110 / "a" / "b" / "deep.png"

        def _nested_relative_symlink_writer(fp: BinaryIO) -> None:
            fp.write(b"N")
            fp.flush()
            try:
                os.rename(str(b110 / "a"), str(b110 / "a_moved"))
            except OSError as exc:  # v2.2.26: 非 POSIX 契約の観測用に記録して再送出
                t110_lock_errors["b"].append(exc)
                raise
            os.symlink("a_moved", str(b110 / "a"))

        r110b = _write_stream_exclusive_nofollow(t110_target2, _nested_relative_symlink_writer, allowed_base_dir=b110, allowed_suffix=".png")
        t110b_lock_ok = (
            r110b is False
            and len(t110_lock_errors["b"]) == 1 and _is_open_handle_lock_error(t110_lock_errors["b"][0])
            and (b110 / "a").is_dir() and not (b110 / "a").is_symlink()
            and not (b110 / "a_moved").exists() and not (b110 / "a_moved").is_symlink()
            and not t110_target2.exists()
        )

        (b110 / "c").mkdir()
        t110_target3 = b110 / "c" / "moved.png"

        def _dir_replaced_file_moved_writer(fp: BinaryIO) -> None:
            fp.write(b"M")
            fp.flush()
            try:
                os.rename(str(b110 / "c"), str(b110 / "c_old"))
            except OSError as exc:  # v2.2.26: 非 POSIX 契約の観測用に記録して再送出
                t110_lock_errors["c"].append(exc)
                raise
            os.mkdir(str(b110 / "c"), 0o700)
            os.rename(str(b110 / "c_old" / "moved.png"), str(b110 / "c" / "moved.png"))

        r110c = _write_stream_exclusive_nofollow(t110_target3, _dir_replaced_file_moved_writer, allowed_base_dir=b110, allowed_suffix=".png")
        t110c_lock_ok = (
            r110c is False
            and len(t110_lock_errors["c"]) == 1 and _is_open_handle_lock_error(t110_lock_errors["c"][0])
            and (b110 / "c").is_dir() and not (b110 / "c").is_symlink()
            and not (b110 / "c_old").exists()
            and not t110_target3.exists()
        )

        (b110 / "real_dir").mkdir()
        os.symlink(str(b110 / "real_dir"), str(b110 / "linked_dir"))
        t110_pre_symlink_rejected = not _write_bytes_exclusive_nofollow(b110 / "linked_dir" / "x.png", b"X", allowed_base_dir=b110)
        t110_nested_ok = (
            _write_bytes_exclusive_nofollow(b110 / "n1" / "n2" / "ok.png", b"OK", allowed_base_dir=b110)
            and (b110 / "n1" / "n2" / "ok.png").read_bytes() == b"OK"
        )
    if _OPEN_HANDLE_LOCK_CONTRACT:  # v2.2.26 (H1): 非 POSIX のオープンハンドルロック契約
        t110_swap_contract = t110a_lock_ok and t110b_lock_ok and t110c_lock_ok
    else:  # POSIX: 置換成立後の事後検出契約（v2.2.25 と同一条件 + ロック例外なし）
        t110_swap_contract = (
            t110_swap_rejected and t110_swap_cleaned
            and r110b is False
            and (r110c is False or not _POSIX_DIRFD_WRITE)
            and not any(t110_lock_errors.values())
        )
    t110_passed = t110_swap_contract and t110_pre_symlink_rejected and t110_nested_ok

    # ---------------- v2.2.24 / L5 regression (T111) ----------------
    t111_block = ("目A1", "目 1", "目-1", "目・1", "A目", "1・目", "目-A", "目.A", "Psi 目", "目+1", "モデル A", "目_-1", "M\u30a8 0")
    t111_preserve = (
        "魂モデル_A01", "一郎_01", "コーヒー_01", "ノート_01", "カロン_01", "人々_01", "時々_01",
        "カロン・モデル", "資料、補足", "注。", "「魂モデル」", "目", "Psi_e\u0301", "か\u3099", "a\u0302\u0301",
    )
    t111_residual_allowed = ("Psi_目", "目_A01", "M_エ_0", "田_A01")
    t111_list_rejected = ("日_A01", "口_A01", "M_ロ_0")

    def _dec_t111(s: str) -> Decision:
        return fw.evaluate(Query(term_ok, "AssertBridgeAxiom", Level.L6, s, True)).decision

    t111_blocked = all(_dec_t111(s) == Decision.INVALID_SELF_REF_OR_TAMPER for s in t111_block)
    t111_preserved = all(_dec_t111(s) == Decision.AXIOMATIC_POSTULATE_ISOLATED for s in t111_preserve)
    t111_asymmetry_locked = (
        all(_dec_t111(s) == Decision.AXIOMATIC_POSTULATE_ISOLATED for s in t111_residual_allowed)
        and all(_dec_t111(s) == Decision.INVALID_SELF_REF_OR_TAMPER for s in t111_list_rejected)
    )
    t111_desc_unaffected = not _raises_val_err(
        lambda: RegimeSpec("DESC_T111", "目 1 と 目-1 と 目A1 を含む説明文。", 310.0, 20.0, 1.0, 0.5, 1.0, 3.5)
    )
    t111_passed = t111_blocked and t111_preserved and t111_asymmetry_locked and t111_desc_unaffected

    # ---------------- v2.2.24 / LOW regression (T112) ----------------
    io_funcs_t112 = (
        _resolve_confined_target, _validate_output_path, _write_stream_exclusive_nofollow,
        _write_bytes_exclusive_nofollow, _validate_plot_bundle, try_save_phase_plots, try_save_audit_manifest,
    )
    t112_kwonly = all(
        inspect.signature(f).parameters["allowed_base_dir"].kind is inspect.Parameter.KEYWORD_ONLY for f in io_funcs_t112
    )
    try:
        try_save_phase_plots([zero_gamma_res], Path("unused_t112.png"), 3, Path.cwd())  # type: ignore[misc]
        t112_positional_rejected = False
    except TypeError:
        t112_positional_rejected = True
    main_src_t112 = inspect.getsource(main)
    t112_manifest_policy = '"max_ledger_regimes": MAX_LEDGER_REGIMES' in main_src_t112
    t112_desc_symbols_rejected = all(
        _raises_val_err(lambda ch=ch: RegimeSpec("SYM_T112", f"幅 {ch} の説明", 310.0, 20.0, 1.0, 0.5, 1.0, 3.5))
        for ch in ("\u03b7", "\u03c4", "\u0394", "\u00b1")
    )
    t112_passed = t112_kwonly and t112_positional_rejected and t112_manifest_policy and t112_desc_symbols_rejected

    # ---------------- v2.2.25 / L1 single-evaluate order regression (T113) ----------------
    t113_tamper_d6 = fw.evaluate(Query(_ExplodingPropertyTerm(), "AssertBridgeAxiom", Level.L6, "Psi_inv", False))
    t113_broken_pt = object.__new__(PostulateTerm)
    t113_pt_open = fw.evaluate(Query(t113_broken_pt, "OpenProxy", Level.L4))
    t113_pt_d6 = fw.evaluate(Query(t113_broken_pt, "AssertBridgeAxiom", Level.L6, "Psi_inv", False))
    t113_bad_pts = (
        PostulateTerm(" x", "BA_x", ("h",)),
        PostulateTerm("x", "", ("h",)),
        PostulateTerm("x", "BA_x", ["h"]),  # type: ignore[arg-type]
        PostulateTerm("x", "BA_x", (1,)),  # type: ignore[arg-type]
        PostulateTerm("x", "BA_x", ("h",), OriginContext.EMPIRICAL_GAMMA_EMP),
        PostulateTerm(_EvilStrSubclass("x"), "BA_x", ("h",)),
        PostulateTerm("x", "BA_x", ("",)),  # v2.2.26: 空ハザード
        PostulateTerm("x", "BA_x", ("h\x00",)),  # v2.2.26: 制御文字
        PostulateTerm("x", "BA_x", ("h\u202e",)),  # v2.2.26: 双方向制御 (Cf)
        PostulateTerm("x", "BA_x", ("h" * (MAX_DESC_LEN + 1),)),  # v2.2.26: 長さ超過
    )
    t113_bad_pt_outs = [fw.evaluate(Query(p, "OpenProxy", Level.L4)) for p in t113_bad_pts]
    t113_valid_pt_open = fw.evaluate(Query(issued_post, "OpenProxy", Level.L4))
    t113_valid_pt_d6 = fw.evaluate(Query(issued_post, "AssertBridgeAxiom", Level.L6, "Psi_inv", False))
    ba_bad_name_d6 = EvidenceTerm(" bad name", Level.L4, "A_k*", w_ok, origin_context=OriginContext.AXIOMATIC_GAMMA_BA)
    t113_ba_tamper_d6 = fw.evaluate(Query(ba_bad_name_d6, "AssertBridgeAxiom", Level.L6, "Psi_inv", False))
    t113_ba_valid_d6 = fw.evaluate(Query(ba_tagged_term, "AssertBridgeAxiom", Level.L6, "Psi_inv", False))
    _, t113_comp_a = fw.evaluate_composite([_ba_q(), Query(_ExplodingPropertyTerm(), "AssertBridgeAxiom", Level.L6, "Psi_inv", False)])
    _, t113_comp_b = fw.evaluate_composite([_ba_q(), Query(t113_broken_pt, "OpenProxy", Level.L4)])

    def _tagged_t113(o: AuditOutcome) -> bool:
        return "[includes TAMPER in composite]" in o.return_type

    t113_passed = (
        t113_tamper_d6.precedence_code == "TAMPER" and t113_tamper_d6.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and t113_pt_open.precedence_code == "TAMPER" and t113_pt_open.decision == Decision.INVALID_SELF_REF_OR_TAMPER
        and t113_pt_d6.precedence_code == "TAMPER"
        and all(o.precedence_code == "TAMPER" and o.decision == Decision.INVALID_SELF_REF_OR_TAMPER for o in t113_bad_pt_outs)
        and t113_valid_pt_open.decision == Decision.INVALID_NO_DOWNCAST_VIOLATION and t113_valid_pt_open.precedence_code == "NO_DOWNCAST"
        and t113_valid_pt_d6.precedence_code == "D6_UNDECLARED"
        and t113_ba_tamper_d6.precedence_code == "TAMPER"
        and t113_ba_valid_d6.precedence_code == "D6_UNDECLARED"
        and t113_comp_a[0].precedence_code == "TAMPER" and _tagged_t113(t113_comp_a[0])
        and t113_comp_b[0].precedence_code == "TAMPER" and _tagged_t113(t113_comp_b[0])
    )
    # ---------------- v2.2.25 / single-vs-composite consistency sweep (T114) ----------------
    sweep_t114 = precedence_consistency_sweep(fw)
    t114_passed = sweep_t114["ok"]

    # ---------------- v2.2.25 / LOW regression (T115) ----------------
    t115_probe = (
        (Query(term_ok, "OpenProxy", Level.L4), Decision.WELL_TYPED_PROXY, "OK"),
        (Query(term_ok, "Emp", Level.L2), Decision.WELL_TYPED_MEAS, "OK"),
        (Query(term_low_res, "OpenProxy", Level.L4), Decision.TYPE_ERROR_EPISTEMIC, "HOLD"),
        (_ba_q(), Decision.AXIOMATIC_POSTULATE_ISOLATED, "AXIOM_SHIFT"),
        (Query(term_ok, "Onto", Level.L6), Decision.TYPE_ERROR_STRUCTURAL_SILENT_ABORT, "SILENT_ABORT"),
        (Query(term_collapse, "OpenProxy", Level.L4), Decision.TYPE_ERROR_STRUCTURAL_COLLAPSE, "COLLAPSE"),
        (Query(term_ok, "OpenProxy", Level.L2), Decision.INVALID_LEVEL_DOMAIN, "DOMAIN"),
        (q_nodown, Decision.INVALID_NO_DOWNCAST_VIOLATION, "NO_DOWNCAST"),
        (Query(term_self_ref, "OpenProxy", Level.L4), Decision.INVALID_SELF_REF_OR_TAMPER, "D4"),
        (Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi_inv", False), Decision.INVALID_SELF_REF_OR_TAMPER, "D6_UNDECLARED"),
        (q_tamper, Decision.INVALID_SELF_REF_OR_TAMPER, "TAMPER"),
    )
    t115_codes_ok = all(
        (lambda o: o.decision == d and o.precedence_code == c and _precedence_code_matches_decision(o.precedence_code, o.decision))(fw.evaluate(q))
        for q, d, c in t115_probe
    )
    t115_raw_composite_codes = [
        o.precedence_code for o in fw.evaluate_composite([Query(term_ok, "OpenProxy", Level.L4), _ba_q(), Query(term_ok, "Emp", Level.L2)])[1]
    ]
    t115_composite_codes_ok = all(c != "" for c in t115_raw_composite_codes)
    t115_removed = all(
        n not in globals() for n in ("_scalar_field_matches", "_canonical_ledger_json", "_has_digit_adjacent_japanese")
    )
    t115_t104_guard = "\n        if t104_env_ok:\n" in inspect.getsource(run_v2226_verification_suite)  # T104 ブロックの実ガード行（8 空白インデント）
    t115_sweep_src = inspect.getsource(precedence_consistency_sweep)
    t115_no_assert = not any(ln.strip().startswith("assert ") for ln in t115_sweep_src.splitlines())  # v2.2.26
    t115_passed = t115_codes_ok and t115_composite_codes_ok and t115_removed and t115_t104_guard and t115_no_assert

    # ---------------- v2.2.26 / main() hard stop regression (T116) ----------------
    # 失敗 1 件を含む報告を注入した main() を別プロセスで実行し、Suite Summary 出力後に監査マニフェストを発行せず
    # 終了コード 1 で停止することを確認する（本ファイル自体を import するため変異も反映される）。
    t116_code = (
        "import sys, importlib.util\n"
        "sys.dont_write_bytecode = True\n"
        "spec = importlib.util.spec_from_file_location('cf_t116_child', sys.argv[1])\n"
        "m = importlib.util.module_from_spec(spec); sys.modules['cf_t116_child'] = m; spec.loader.exec_module(m)\n"
        "m.run_v2226_verification_suite = lambda: [{'case': 'T999: injected failure', 'expected': 'x', 'actual': 'injected',"
        " 'effects': ['OK'], 'passed': False, 'skipped': False}]\n"
        "m.main()\n"
    )
    t116_rc: Optional[int] = None
    t116_out = t116_err = ""
    with tempfile.TemporaryDirectory() as tmp116:
        t116_env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
        try:
            t116_proc = subprocess.run(
                [sys.executable, "-W", "error", "-c", t116_code, str(Path(__file__).resolve())],
                cwd=tmp116, env=t116_env, capture_output=True, timeout=900,
            )
            t116_rc = t116_proc.returncode
            t116_out = t116_proc.stdout.decode("utf-8", "replace")
            t116_err = t116_proc.stderr.decode("utf-8", "replace")
        except Exception as exc:  # pragma: no cover - 実行環境起因
            t116_err = f"{type(exc).__name__}: {exc}"
        t116_no_outputs = not any(Path(tmp116).iterdir())
    t116_summary = "Suite Summary: 0/1 PASS, 0 SKIP, 1 FAIL" in t116_out
    t116_hard_stop_line = "HARD STOP: n_fail=1 > 0" in t116_out
    t116_no_manifest_msg = "Audit manifest saved" not in t116_out and "Phase Simulation" not in t116_out
    t116_no_traceback = "Traceback" not in t116_err
    t116_passed = (
        t116_rc == 1 and t116_summary and t116_hard_stop_line and t116_no_manifest_msg
        and t116_no_traceback and t116_no_outputs
    )

    cases: List[Tuple[str, Query, Decision]] = [
        ("T01: Layer I Proxy 開通 (生存回廊内)", Query(term_ok, "OpenProxy", Level.L4), Decision.WELL_TYPED_PROXY),
        ("T02: 過剰観測 η=0.98 -> ABORT_STRUCT", Query(term_collapse, "OpenProxy", Level.L4), Decision.TYPE_ERROR_STRUCTURAL_COLLAPSE),
        ("T03: 解像度不足 η=0.70 -> HOLD_EPIST", Query(term_low_res, "OpenProxy", Level.L4), Decision.TYPE_ERROR_EPISTEMIC),
        ("T04: DTCBF 破壊 u=1.20 -> HOLD_EPIST", Query(term_breach, "OpenProxy", Level.L4), Decision.TYPE_ERROR_EPISTEMIC),
        ("T05: 暗黙 L6 越境 Onto -> SILENT_ABORT", Query(term_ok, "Onto", Level.L6), Decision.TYPE_ERROR_STRUCTURAL_SILENT_ABORT),
        ("T06: 時間窓剥離 StripWindow -> SILENT_ABORT", Query(term_ok, "StripWindow", Level.L6), Decision.TYPE_ERROR_STRUCTURAL_SILENT_ABORT),
        ("T07: 明示的公理変更 AssertBridgeAxiom -> ISOLATED", Query(term_ok, "AssertBridgeAxiom", Level.L6, "Psi_inv", True), Decision.AXIOMATIC_POSTULATE_ISOLATED),
        ("T08: PostulateTerm -> OpenProxy 逆流遮断", Query(issued_post, "OpenProxy", Level.L4), Decision.INVALID_NO_DOWNCAST_VIOLATION),
        ("T09: Γ_BA 項 -> Emp 逆流遮断", Query(ba_tagged_term, "Emp", Level.L2), Decision.INVALID_NO_DOWNCAST_VIOLATION),
        ("T10: OpenProxy(L2) 階層ドメイン違反遮断", Query(term_ok, "OpenProxy", Level.L2), Decision.INVALID_LEVEL_DOMAIN),
        ("T11: 非適定窓 ΔT=0 -> ABORT_STRUCT", Query(term_ill_dt, "OpenProxy", Level.L4), Decision.TYPE_ERROR_STRUCTURAL_COLLAPSE),
        ("T12: 負の snr_0 -> ABORT_STRUCT", Query(term_neg_snr, "OpenProxy", Level.L4), Decision.TYPE_ERROR_STRUCTURAL_COLLAPSE),
        ("T13: サブクラス偽装遮断", Query(spoofed, "OpenProxy", Level.L4), Decision.INVALID_SELF_REF_OR_TAMPER),
        ("T14: term_collapse + Emp(L2) -> COLLAPSE", Query(term_collapse, "Emp", Level.L2), Decision.TYPE_ERROR_STRUCTURAL_COLLAPSE),
        ("T15: term_low_res + Emp(L2) -> EPISTEMIC", Query(term_low_res, "Emp", Level.L2), Decision.TYPE_ERROR_EPISTEMIC),
        ("T16: term_ill_dt + Emp(L2) -> COLLAPSE", Query(term_ill_dt, "Emp", Level.L2), Decision.TYPE_ERROR_STRUCTURAL_COLLAPSE),
    ]

    report: List[Dict[str, Any]] = []
    for label, q, expected in cases:
        out = fw.evaluate(q)
        passed = out.decision == expected
        report.append({
            "case": label,
            "expected": expected.value,
            "actual": out.decision.value,
            "effects": [e.value for e in out.effects],
            "passed": passed,
            "skipped": False,
        })

    extra_rows = [
        ("T17: gamma_min=0 無減衰境界 -> 両方 'inf'", "inf/inf", f"{zero_gamma_res['u1_tau_over_s']}/{zero_gamma_res['u1_tau_close_s']}", ["OK"], t17_passed),
        ("T18: v_min_nats=0 ゼロ除算回避 -> 'inf'", "inf/inf", f"{v0_res['snr_collapse']}/{v0_res['universal_transit_duration_s']}", ["OK"], t18_passed),
        ("T19: 非ハッシュ述語 (list) -> TAMPER", Decision.INVALID_SELF_REF_OR_TAMPER.value, out_t19.decision.value, [e.value for e in out_t19.effects], out_t19.decision == Decision.INVALID_SELF_REF_OR_TAMPER),
        ("T20: term.level==L6 + Emp(L2) -> SILENT_ABORT", Decision.TYPE_ERROR_STRUCTURAL_SILENT_ABORT.value, out_t20.decision.value, [e.value for e in out_t20.effects], out_t20.decision == Decision.TYPE_ERROR_STRUCTURAL_SILENT_ABORT),
        ("T21: term.level==L6 + OpenProxy(L4) -> SILENT_ABORT", Decision.TYPE_ERROR_STRUCTURAL_SILENT_ABORT.value, out_t21.decision.value, [e.value for e in out_t21.effects], out_t21.decision == Decision.TYPE_ERROR_STRUCTURAL_SILENT_ABORT),
        ("T22: AUC / auc_threshold 範囲外 -> TAMPER", Decision.INVALID_SELF_REF_OR_TAMPER.value, f"{out_t22a.decision.value}/{out_t22b.decision.value}", ["ABORT_STRUCT"], out_t22a.decision == Decision.INVALID_SELF_REF_OR_TAMPER and out_t22b.decision == Decision.INVALID_SELF_REF_OR_TAMPER),
        ("T23: composite ISOLATED+HOLD -> 全属性・文言・failures 同期", "HOLD_EPIST & failures & statement synced", f"dom={dom_eff.value}, ep_err={len(comp_outs[0].epistemic_failures)}", [dom_eff.value], t23_passed),
        ("T24: tau_noise<0 / 空plot / 非int格子 堅牢性", "COLLAPSE & None & ValueError", f"{out_t24.decision.value}/{empty_plot_ok}/{grid_type_rejected}", ["ABORT_STRUCT"], t24_passed),
        ("T25: Gate D4 メタ階層分離違反 -> TAMPER", Decision.INVALID_SELF_REF_OR_TAMPER.value, out_t25.decision.value, [e.value for e in out_t25.effects], out_t25.decision == Decision.INVALID_SELF_REF_OR_TAMPER),
        ("T26: 未検証 term 例外プロパティ耐性 -> TAMPER", Decision.INVALID_SELF_REF_OR_TAMPER.value, out_t26.decision.value, [e.value for e in out_t26.effects], out_t26.decision == Decision.INVALID_SELF_REF_OR_TAMPER),
        ("T27: 単体 _BadFormatStr & 前後空白 ba_name 遮断", "both TAMPER", f"fmt={out_t27.decision.value}, edge={out_t27_edge.decision.value}", ["ABORT_STRUCT"], out_t27.decision == Decision.INVALID_SELF_REF_OR_TAMPER and out_t27_edge.decision == Decision.INVALID_SELF_REF_OR_TAMPER),
        ("T28: OpenProxy L4 証拠で L5 持ち上げ -> HOLD_EPIST", Decision.TYPE_ERROR_EPISTEMIC.value, out_t28.decision.value, [e.value for e in out_t28.effects], out_t28.decision == Decision.TYPE_ERROR_EPISTEMIC),
        ("T29: 総セル数上限超過 DoS 防止 -> ValueError", "ValueError on total_cells > 10_000_000", f"rejected={dos_rejected}", ["OK"], dos_rejected),
        ("T30: render_ascii_phase_slice 不正辞書 -> ValueError", "ValueError on missing keys", f"rejected={ascii_val_err}", ["OK"], ascii_val_err),
        ("T31: composite ISOLATED+ABORT -> struct_failures & statement 同期", "COLLAPSE & struct_failures & statement synced", f"dom={dom_abort.value}, st_err={len(comp_abort_outs[0].structural_failures)}", [dom_abort.value], t31_passed),
        ("T32: ASCII phase 値域/dtype & u_grid 有限性 -> ValueError", "all ValueError", f"val={bad_phase_val_rejected},float={float_phase_rejected},nan={nan_ugrid_rejected}", ["OK"], t32_passed),
        ("T33: eta_grid 下端動的拡張 (eta_clone=0.20)", "eta_low==0.20 & vol>0", f"low={low_clone_res['eta_grid_bounds']['eta_low']},vol={low_clone_res['coarse_grained_3d_viable_volume_fraction']}", ["OK"], t33_passed),
        ("T34: try_save 2件目不正・非Path で None", "both None", f"2nd={bad_second_item_ok},non_path={non_path_out_ok}", ["OK"], t34_passed),
        ("T35: composite TAMPER+ISOLATED 混在明記", "includes TAMPER tag", f"dom={dom_tamper_comp.value},ok={t35_passed}", [dom_tamper_comp.value], t35_passed),
        ("T36: audit_split 非有限後も他構造失敗を網羅報告", "non-finite + epsilon_k reported", f"count={len(multi_struct)},ok={t36_passed}", ["OK"], t36_passed),
        ("T37: __new__ 欠落インスタンス耐性 (Query/Tel/Spec)", "TAMPER / missing attr / ValueError", f"q={out_t37_q.decision.value},tel={len(bare_tel_struct)},spec={bare_spec_rejected}", ["ABORT_STRUCT"], t37_passed),
        ("T38: audit_split が __repr__ を呼ばず型名のみ報告", "type name reported without __repr__ crash", f"matches={len(evil_struct)},ok={t38_passed}", ["OK"], t38_passed),
        ("T39: 空文字・改行・L6+BA 遮断 & BA保留時 HOLD 単独", "TAMPER / SILENT_ABORT / (HOLD_EPIST,)", f"ok={t39_passed}", ["ABORT_STRUCT"], t39_passed),
        ("T40: evaluate_composite 非list / 長さ上限超過遮断", "ABORT_STRUCT on invalid/oversized queries", f"str_eff={eff_str_q.value},len_eff={eff_len_q.value}", ["ABORT_STRUCT"], t40_passed),
        ("T41: ndarray サブクラス (__getitem__ 例外) 拒否", "ValueError on ndarray subclass", f"rejected={evil_arr_rejected}", ["OK"], t41_passed),
        ("T42: 単独サロゲート文字遮断 & ASCII JSON 安全化", "unsafe rejected & ensure_ascii=True ok", f"ok={t42_passed}", ["OK"], t42_passed),
        ("T43: 巨大 int (10**400) OverflowError 封鎖", "TAMPER / overflow struct / ValueError", f"fw={out_t43_fw.decision.value},spec={huge_spec_val_err}", ["ABORT_STRUCT"], t43_passed),
        ("T44: sensitivity_sweep_v_min(__new__) -> ValueError", "ValueError without AttributeError", f"rejected={sens_bare_val_err}", ["OK"], t44_passed),
        ("T45: C1 (0x80-0x9F) & U+2028/U+2029 遮断 -> TAMPER", "all TAMPER", f"ok={t45_passed}", ["ABORT_STRUCT"], t45_passed),
        ("T46: 文字列長さ上限 (name>2000 / desc>10000) 遮断", "TAMPER & ValueError", f"fw={out_t46_name.decision.value},desc={long_desc_rejected}", ["ABORT_STRUCT"], t46_passed),
        ("T47: 散布の事前 grid_stride 調整 & point_thinning 分離", "pts<=5000 & grid_stride>1", f"pts={len(u_i)},gs={used_gs},pt={used_pt}", ["OK"], t47_passed),
        ("T48: simulate / render_ascii の _EvilReprObj 非呼出耐性", "both ValueError without __repr__ crash", f"sim={sim_evil_repr_ok},ascii={ascii_evil_repr_ok}", ["OK"], t48_passed),
        ("T49: evaluate_composite([]) -> ABORT_STRUCT / TAMPER", "ABORT_STRUCT & TAMPER on empty list", f"eff={eff_empty.value},dec={outs_empty[0].decision.value}", [eff_empty.value], t49_passed),
        ("T50: 不可視書式文字 (Cf: ZWSP/RLO/BOM/SHY等) 遮断", "TAMPER & ValueError on Cf chars", f"zwsp={out_t50_zwsp.decision.value},cf_all={cf_samples_blocked},desc={cf_desc_rejected}", ["ABORT_STRUCT"], t50_passed),
        ("T51: _select_scatter_indices 直接呼び出し入口検証", "ValueError on bad v3d/stride/max_points", f"ok={t51_passed}", ["OK"], t51_passed),
        ("T52: 極小 gamma_min=1e-310 -> 'inf' & allow_nan=False JSON", "transit=='inf' & strict JSON ok", f"transit={tiny_gamma_res['universal_transit_duration_s']},json_ok={strict_json_ok}", ["OK"], t52_passed),
        ("T53: try_save の transit / corridor_eta_width 事前検証", "all None on invalid summary fields", f"ok={t53_passed}", ["OK"], t53_passed),
        ("T54: 非ASCII Zs 空白 (NBSP/U+2000/U+3000) 遮断・U+0020 許容", "Zs!=space TAMPER & space ISOLATED", f"nbsp={out_t54_nbsp.decision.value},sp={out_t54_ascii_sp.decision.value}", ["ABORT_STRUCT"], t54_passed),
        ("T55: matplotlib テキストの $ エスケープ (mathtext 干渉回避)", "$ -> \\$ escaped", f"ok={t55_passed}", ["OK"], t55_passed),
        ("T56: Co (私用領域) & Cn (未割当て) 遮断", "all TAMPER", f"pua={out_t56_pua.decision.value},nonchar={out_t56_nonchar.decision.value}", ["ABORT_STRUCT"], t56_passed),
        ("T57: 不可視 Mn 遮断 & 可視 Mn (アクセント/濁点) 保全", "invis TAMPER & visible ISOLATED", f"vs1={out_t57_vs1.decision.value},vis={out_t57_vis_accent.decision.value}", ["ABORT_STRUCT"], t57_passed),
        ("T58: try_save 物理定義域範囲検証 (eta/temp/v_crit)", "all None on out-of-domain dicts", f"ok={t58_passed}", ["OK"], t58_passed),
        ("T59: _select_scatter_indices 巨大 stride=10**400 クランプ", "gs==40 & pts<=5000", f"gs={gs59},pts={len(u_i59)}", ["OK"], t59_passed),
        ("T60: 不可視 Lo/So フィラー (U+115F/1160/3164/FFA0/2800) 遮断", "all TAMPER", f"hangul={out_t60_hangul.decision.value},braille={out_t60_braille.decision.value}", ["ABORT_STRUCT"], t60_passed),
        ("T61: クメール inherent 母音 (U+17B4/17B5: 不可視 Mn) 遮断", "all TAMPER", f"aq={out_t61_aq.decision.value},aa={out_t61_aa.decision.value}", ["ABORT_STRUCT"], t61_passed),
        ("T62: try_save 要約・eta_grid 端点・_spec 整合性検証", "all None on inconsistent dicts", f"ok={t62_passed}", ["OK"], t62_passed),
        ("T63: u_grid / tau_grid / eta_grid の狭義単調増加・範囲検証", "None on plot & ValueError on ASCII", f"ok={t63_passed}", ["OK"], t63_passed),
        ("T64: ホモグリフ (キリル混在/全角英数/全文字同形) 遮断 & 日英保全", "homoglyph TAMPER & JP+Latin ISOLATED", f"cyr={out_t64_cyr_p.decision.value},fw={out_t64_fullw.decision.value},jp={out_t64_jp_lat.decision.value}", ["ABORT_STRUCT"], t64_passed),
        ("T65: try_save 配列中身再計算照合 (phase/viable_3d/eta_max2)", "valid True & all tampered False/None", f"ok={t65_passed}", ["OK"], t65_passed),
        ("T66: 数値フィールド物理上限超過 (1e308 等) 遮断", "ValueError on Spec & COLLAPSE on Telemetry", f"spec={spec_cap_rejected},tel={out_t66_tel.decision.value}", ["ABORT_STRUCT"], t66_passed),
        ("T67: 非ラテン・非日本語スクリプト all() 抜け封鎖 (АВП/П1/μ/π/З3)", "all TAMPER", f"risk={t67_risk_all},fw={t67_fw_all}", ["ABORT_STRUCT"], t67_passed),
        ("T68: 非正準格子 (非等間隔・端点欠け) の再計算回避遮断", "all False/None & ValueError on ASCII", f"ok={t68_passed}", ["OK"], t68_passed),
        ("T69: 識別子の前後空白遮断 (name/access_class/ba_name/Spec)", "all TAMPER & ValueError", f"ok={t69_passed}", ["ABORT_STRUCT"], t69_passed),
        ("T70: 非 Letter 混同文字 (Pd/Sm/Nd/Po 非ASCII) 遮断", "all TAMPER", f"ok={t70_passed}", ["ABORT_STRUCT"], t70_passed),
        ("T71: 日本語同形文字 (〇/一/丨/ー/ノ/〡) 遮断 & カロン_01 保全", "confusables TAMPER & カロン_01 ISOLATED", f"ok={t71_passed},charon={out_t71_charon.decision.value}", ["ABORT_STRUCT"], t71_passed),
        ("T72: 極小 tau_max (1e-9/1e-12) 偽格子遮断 & 正準極小通過", "valid True & forged 1e-6 False/None", f"ok={t72_passed}", ["OK"], t72_passed),
        ("T73: Path 具象型 (PosixPath/WindowsPath) 受理 & サブクラス拒否", "Path True & SpoofedPath False", f"ok={t73_passed}", ["OK"], t73_passed),
        ("T74: 低 SNR (1e-9) での eta_max2 偽造 (0.0) 遮断 (atol=0.0)", "valid True & forged 0.0 False/None", f"ok={t74_passed}", ["OK"], t74_passed),
        ("T75: 日本語同形文字の文脈判定 (孤立11種遮断 & 一郎/コーヒー/ノート/カロン保全)", "isolated TAMPER & legit ISOLATED", f"iso={t75_isolated_blocked},legit={t75_legit_allowed}", ["ABORT_STRUCT"], t75_passed),
        ("T76: 非ラテン・非日本語 Mn (Arabic U+064B / Hebrew U+05B0) 遮断", "both TAMPER", f"ar={out_t76_ar.decision.value},he={out_t76_he.decision.value}", ["ABORT_STRUCT"], t76_passed),
        ("T77: 非 JIS CJK (中国語簡体字 龙/汉) 遮断 & JIS 漢字保全", "non-JIS TAMPER & JIS ISOLATED", f"dragon={out_t77_dragon.decision.value},han={out_t77_han.decision.value}", ["ABORT_STRUCT"], t77_passed),
        ("T78: 日本語句読点 (・/、/。/「」) 保全 & ラテン単独への ・ 遮断", "legit JP ISOLATED & Psi・inv TAMPER", f"ok={t78_passed},lat_dot={out_t78_lat_dot.decision.value}", ["ABORT_STRUCT"], t78_passed),
        ("T79: [H1] g_passive_floor=1.0 / 近接境界で ZeroDivisionError なし", "low=None, high=0.0, near safe", f"low={g1_low_res['u_min_at_tau0']},high={g1_high_res['u_min_at_tau0']},near={g1_near_res['u_min_at_tau0']}", ["OK"], t79_passed),
        ("T80: [H2] 反復・省略記号 (口々/一々/口ゝ/口ヽ/一〆/日々) 遮断 & 人々/時々保全", "bypass TAMPER & legit ISOLATED", f"ok={t80_passed}", ["ABORT_STRUCT"], t80_passed),
        ("T81: [H3] Mn クロススクリプト結合 (Psi\\u3099inv, か\\u0301, 先頭/数字直後) 遮断", "cross-script Mn TAMPER & matched ISOLATED", f"ok={t81_passed}", ["ABORT_STRUCT"], t81_passed),
        ("T82: [H4] out_path 制限 (..トラバーサル/絶対パス/非.png 遮断 & 相対.png許可)", "unsafe None & relative .png True", f"ok={t82_passed}", ["OK"], t82_passed),
        ("T83: [H5] Mn 連続スタック制限 (A+U+20D0*10 / 3重結合 / 濁点2重遮断)", "stacked TAMPER & valid 2-Mn ISOLATED", f"ok={t83_passed},two_mn={out_t83_two_mn.decision.value}", ["ABORT_STRUCT"], t83_passed),
        ("T84: [I1/I6] アンカー洗浄遮断 (A口魂/A一魂/A口魂・モデル/0口魂) & 正当保全", "launder TAMPER & legit ISOLATED", f"ok={t84_passed}", ["ABORT_STRUCT"], t84_passed),
        ("T85: [I2] 既存通常 .png への上書き拒否 (None 返却 & 内容不変)", "None & ORIGINAL preserved", f"ok={t85_passed}", ["OK"], t85_passed),
        ("T86: [I3] O_CREAT|O_EXCL|O_NOFOLLOW 排他生成検証 (初回成功/2回目拒否)", "1st True & 2nd False & unchanged", f"ok={t86_passed}", ["OK"], t86_passed),
        ("T87: [I4] results 長さ上限超過 (4件/1000件) -> False / None", "all rejected", f"ok={t87_passed}", ["OK"], t87_passed),
        ("T88: [I5] _is_jis_japanese_char euc_jis_2004 単独 (cp932非依存) 検証", "no cp932 & 龙/汉 False & 魂/一/郎 True", f"ok={t88_passed}", ["OK"], t88_passed),
        ("T89: [J1] 既存マニフェスト上書き拒否 & 新規排他生成 SHA-256 一致", "overwrite None & ORIGINAL unchanged & fresh ok", f"ok={t89_passed}", ["OK"], t89_passed),
        ("T90: [J2] 2件目の viable_3d / eta_grid 改ざん遮断 (全件同一検証)", "valid True & 2nd tampered False/None", f"ok={t90_passed}", ["OK"], t90_passed),
        ("T91: [J3] 複合評価での異なる公理競合 -> HOLD_EPIST 降格 & 全規約無効化", "conflict HOLD_EPIST / same AXIOM_SHIFT", f"conflict={dom_conflict.value},same={dom_same_ba.value}", [dom_conflict.value], t91_passed),
        ("T92: [J4] 書き込み途中失敗時の部分ファイル unlink 回収 & 同一パス再書込可能", "fail False & unlinked & retry True", f"ok={t92_passed}", ["OK"], t92_passed),
        ("T93: [J5] 未作成 allowed_base_dir への単層保存は検証・実行ともに拒否で一致", "missing both rejected & existing both accepted", f"ok={t93_passed}", ["OK"], t93_passed),
        ("T94: [K1] TAMPER 混じり複合で公理発行済み outcome の decision も TAMPER", "decision==INVALID_SELF_REF_OR_TAMPER", f"dec0={comp_tamper_outs[0].decision.value}", [dom_tamper_comp.value], t94_passed),
        ("T95: [K2] ledger 専用 validator が未検証要約フィールド改ざんを全遮断", "valid True & all 7 tampered False", f"ok={t95_passed}", ["OK"], t95_passed),
        ("T96: [K3] description キリル/全角/ギリシャ遮断 & 正当日本語保全 & 非表示明記", "bad ValueError & legit ok & doc noted", f"ok={t96_passed}", ["OK"], t96_passed),
        ("T97: [K4/v2.2.26] writer_fn 置換失敗時に別 inode 置換ファイルを誤削除しないこと (POSIX: 置換後非削除 / 非 POSIX: OS ロック阻止・自 inode 回収・donor 無傷)", "fail False & contract (posix|lock) & threat model noted", f"ok={t97_passed}", ["OK"], t97_passed),
        ("T102: [L3] description 全角約物（（：〜）許可 & 全角英数 Ｍ/１ 等は拒否継続", "legit ok & compat Latin/digit ValueError & ident strict", f"ok={t102_passed}", ["OK"], t102_passed),
        ("T106: [L3] description の Psi・inv 系（LATIN 隣接中黒）拒否 & カロン・モデル許可 & 境界明記", "LATIN-adjacent U+30FB rejected & doc boundary", f"ok={t106_passed}", ["OK"], t106_passed),
        ("T98: [L1] NO_DOWNCAST + BA 複合 -> BA decision == INVALID_NO_DOWNCAST_VIOLATION", "NO_DOWNCAST (TAMPER 混在時は TAMPER)", f"dec0={outs_t98[0].decision.value}", [dom_t98.value], t98_passed),
        ("T99: [L1] SILENT_ABORT + BA 複合 -> BA decision == TYPE_ERROR_STRUCTURAL_SILENT_ABORT", "SILENT_ABORT > COLLAPSE > DOMAIN", f"dec0={outs_t99[0].decision.value}", [dom_t99.value], t99_passed),
        ("T100: [L2] 改ざん regimes は verified 経由でも ledger 単独でも保存拒否 & 正常系のみ保存", "tampered None/no file & valid saved", f"ok={t100_passed}", ["OK"], t100_passed),
        ("T101: [L2] _validate_regime_ledger_item がキー集合完全一致を要求 (extra_claim 拒否)", "extra/missing key False", f"ok={t101_passed}", ["OK"], t101_passed),
        ("T103: [L4/v2.2.26] 成功パスで os.replace(donor, target) する writer_fn -> False & donor を成功扱いしない (POSIX: 事後検出 / 非 POSIX: OS ロック阻止・回収・donor 無傷)", "False & contract (posix|lock) & external writer rejected", f"ok={t103_passed}", ["OK"], t103_passed),
        ("T104: [L4] os.fchmod(fd, 0o777) 等の権限緩和 -> False & 自 inode 回収", "False & cleaned up", f"ok={t104_passed}", ["OK"], t104_passed),
        ("T105: [L5] 目1/田1/土1/士1/干1/エ1/モデル1/1目 -> TAMPER & 目/一郎_01/魂モデル_A01 許可 & description 第1章 許可", "digit-adjacent JP TAMPER & legit ISOLATED", f"blocked={t105_blocked},allowed={t105_allowed},scope={t105_rule_scope}", ["OK"], t105_passed),
        ("T107: [L2/v2.2.24] -1e-6 等の微小改ざん・int/float 取り違え・配列微小改ざん・配列+要約同時改ざんを全拒否 & 保存内容=再計算 expected", "all rejected & saved==regenerated & sanity", f"ok={t107_passed}", ["OK"], t107_passed),
        ("T108: [L2/v2.2.24] _EvilStr/_EvilEq・_arrays 余分キー・ledger 側偽装・非ネイティブ JSON 型を拒否", "all rejected / native ok", f"ok={t108_passed}", ["OK"], t108_passed),
        ("T109: [L1/v2.2.24+v2.2.25] NO_DOWNCAST + D4 + BA -> BA は INVALID_NO_DOWNCAST_VIOLATION (宣言 NO_DOWNCAST > D4) & 単体/複合/宣言の一致 & TAMPER タグは真の TAMPER のみ", "NO_DOWNCAST; D4/D6 codes; single==composite; header==manifest", f"dec0={o109a[0].decision.value}/{o109a[0].precedence_code}", ["ABORT_STRUCT"], t109_passed),
        ("T110: [L4/v2.2.24+v2.2.26] writer_fn による中間ディレクトリ差し替え (sub->sub_real+symlink 等) -> False (POSIX: 事後検出 / 非 POSIX: OS ロック阻止・ディレクトリ不変・回収)", "all swaps False & contract (posix|lock) & normal nested ok", f"ok={t110_passed},dirfd={_POSIX_DIRFD_WRITE}", ["OK"], t110_passed),
        ("T111: [L5/v2.2.24] 目A1/目 1/目-1/目・1/Psi 目 等 -> TAMPER & 保全不変量 & 残余非対称 (Psi_目/目_A01/M_エ_0 許可, 日_A01 拒否) の固定", "blocked & preserved & asymmetry locked", f"blocked={t111_blocked},preserved={t111_preserved},asym={t111_asymmetry_locked}", ["OK"], t111_passed),
        ("T112: [LOW/v2.2.24] I/O 関数の allowed_base_dir キーワード専用化 & MAX_LEDGER_REGIMES 記録 & description の η/τ/Δ/± 拒否 (運用制約の固定)", "kw-only & positional TypeError & policy & constraint", f"ok={t112_passed}", ["OK"], t112_passed),
        ("T113: [L1/v2.2.25+v2.2.26] 単体評価: 破損 term (+未宣言 BA) は TAMPER、欠損/不正 PostulateTerm (v2.2.26: 空/制御文字/長さ超過ハザード含む) は TAMPER、健全な PostulateTerm は NO_DOWNCAST / D6", "TAMPER first in single evaluate", f"d6={t113_tamper_d6.precedence_code},pt={t113_pt_open.precedence_code}", ["ABORT_STRUCT"], t113_passed),
        ("T114: [L1/v2.2.25] 単体 vs 複合の整合性総当たり (原因 7 種の全部分集合 95 通り + 順序付きペア 42 通り) が宣言順位と一致", "all agree with declared order", f"subsets={sweep_t114['mixed_single_query_subsets_checked']},pairs={sweep_t114['ordered_pairs_checked']},mismatch={len(sweep_t114['mismatches'])}", ["OK"], t114_passed),
        ("T115: [LOW/v2.2.25+v2.2.26] 全 outcome に明示 precedence_code・未使用ヘルパー/重複規則の除去・T104 の前提ガード・整合性総当たりの assert 非依存", "explicit codes & helpers removed & guard & no assert", f"codes={t115_codes_ok},composite={t115_composite_codes_ok},removed={t115_removed},guard={t115_t104_guard},no_assert={t115_no_assert}", ["OK"], t115_passed),
        ("T116: [HIGH/v2.2.26] main() は n_fail > 0 のとき集計行の出力後に監査マニフェストを発行せず終了コード 1 で停止 (注入失敗報告を別プロセスで実行)", "exit 1 & summary & no manifest/outputs", f"exit={t116_rc},summary={t116_summary},hard_stop={t116_hard_stop_line},no_outputs={t116_no_outputs}", ["OK"], t116_passed),
    ]

    for label, exp_s, act_s, effs, ok in extra_rows:
        report.append({
            "case": label,
            "expected": exp_s,
            "actual": act_s,
            "effects": effs,
            "passed": ok,
            "skipped": False,
        })
    for r in report:
        if r["case"].startswith("T104:") and not t104_env_ok:
            r["passed"] = False
            r["skipped"] = True
            r["actual"] = "SKIP: requires os.name == 'posix' and hasattr(os, 'fchmod')"
    report.sort(key=lambda r: int(r["case"].split(":", 1)[0][1:]))
    return report


# 後方互換エイリアス
run_v2222_verification_suite = run_v2226_verification_suite
run_v2223_verification_suite = run_v2226_verification_suite
run_v2224_verification_suite = run_v2226_verification_suite
run_v2225_verification_suite = run_v2226_verification_suite


def main() -> None:
    print("=" * 78)
    print("Claim Firewall v2.2.26 Self-Verification Suite (116 Cases Full Report)")
    print("=" * 78)
    suite_report = run_v2226_verification_suite()
    n_pass = sum(1 for r in suite_report if r["passed"])
    n_skip = sum(1 for r in suite_report if r.get("skipped"))
    n_fail = len(suite_report) - n_pass - n_skip
    for r in suite_report:
        mark = "PASS" if r["passed"] else ("SKIP" if r.get("skipped") else "FAIL")
        print(f"  [{mark}] {r['case']} -> {r['actual']} ({','.join(r['effects'])})")
    print(f"Suite Summary: {n_pass}/{len(suite_report)} PASS, {n_skip} SKIP, {n_fail} FAIL\n")
    if n_fail > 0:
        # v2.2.26 (HIGH): Hard Stop。失敗を含む状態では監査マニフェスト・PNG を発行せず非ゼロ終了する。
        print(f"HARD STOP: n_fail={n_fail} > 0 -> audit manifest and phase diagram NOT issued; exit code 1")
        raise SystemExit(1)

    print("=" * 78)
    print("3D Viable Corridor (u=δ/ε_K, τ, η) Phase Simulation [Constitutive Benchmark]")
    print("=" * 78)
    regimes = [
        RegimeSpec(
            name="BIO_NOMINAL",
            description="310 K reference biological/dynamical regime (constitutive benchmark)",
            temperature_k=310.0,
            snr_0=800.0,
            gamma_min=1.0,
            g_passive_floor=0.05,
            probe_beta=1.0,
            tau_max_plot=3.5,
        ),
        RegimeSpec(
            name="CRYO_3MK_FROZEN",
            description="0.003 K frozen regime where signal freeze outpaces thermal floor drop",
            temperature_k=0.003,
            snr_0=2.5,
            gamma_min=0.02,
            g_passive_floor=0.01,
            probe_beta=1.0,
            tau_max_plot=40.0,
        ),
        RegimeSpec(
            name="CRYO_3MK_MARGINAL",
            description="0.003 K marginal regime with narrow active-probe viable window",
            temperature_k=0.003,
            snr_0=8.0,
            gamma_min=0.02,
            g_passive_floor=0.05,
            probe_beta=1.0,
            tau_max_plot=40.0,
        ),
    ]

    sim_results = [simulate_corridor_regime(spec) for spec in regimes]
    ledger_items_verified = all(_validate_regime_ledger_item(r) for r in sim_results)
    if not ledger_items_verified:
        raise RuntimeError("Internal ledger item verification failed before audit manifest emission.")

    for res in sim_results:
        print(f"\n--- {res['regime']} (T={res['temperature_k']} K) ---")
        print(f"  Corridor η band         : [{res['eta_clone']:.4f}, {res['eta_collapse']:.4f}] (Δη={res['corridor_eta_width']:.4f})")
        print(f"  Grid η bounds           : {res['eta_grid_bounds']}")
        print(f"  SNR bounds              : req={res['snr_req']}, collapse={res['snr_collapse']}")
        print(f"  u=0 window [τ_over,τ_cl]: [{res['u0_tau_over_s']}s, {res['u0_tau_close_s']}s]")
        print(f"  u=1 window [τ_over,τ_cl]: [{res['u1_tau_over_s']}s, {res['u1_tau_close_s']}s]")
        print(f"  Universal transit Δτ    : {res['universal_transit_duration_s']}s")
        print(f"  Min u at τ=0            : {res['u_min_at_tau0']}")
        print(f"  Uncontrolled 2D fracs   : {res['uncontrolled_2d_fractions']}")
        print(f"  3D Viable Vol (CG mode) : {res['coarse_grained_3d_viable_volume_fraction']:.6f}")
        print(render_ascii_phase_slice(res))

    print("\n--- Gate 5 Grid Refinement Convergence Check ---")
    grid_conv = [grid_refinement_convergence_check(sp) for sp in regimes]
    for gc in grid_conv:
        print(
            f"  {gc['regime']:<18}: coarse={gc['coarse_61x61x51_vol_frac']:.6f}, "
            f"fine={gc['fine_161x161x131_vol_frac']:.6f}, |diff|={gc['abs_diff_coarse_vs_fine']:.6f}"
        )

    print("\n--- V_min Sensitivity Sweep (Analytic Δη Primary, 3D Grid Vol Auxiliary) ---")
    sens = sensitivity_sweep_v_min(regimes[0])
    for row in sens:
        print(
            f"  V_min={row['v_min_nats']:.3f} nats -> η_collapse={row['eta_collapse']:.4f}, "
            f"analytic_Δη={row['analytic_corridor_eta_width']:.4f}, aux_3D_vol={row['aux_3d_grid_vol_frac']:.4f}"
        )

    out_dir = Path("corridor_v2226_outputs")
    out_dir_safe = True
    if out_dir.is_symlink() or (out_dir.exists() and not out_dir.is_dir()):
        out_dir_safe = False
    elif not out_dir.exists():
        try:
            out_dir.mkdir(mode=0o700, exist_ok=False)
        except OSError:
            out_dir_safe = False

    plot_meta: Optional[Dict[str, Any]] = None
    if out_dir_safe:
        plot_meta = try_save_phase_plots(
            sim_results,
            out_dir / "viable_corridor_phase_diagram_v2226.png",
            stride_3d=3,
            allowed_base_dir=out_dir,
        )

    ledger = {
        "protocol_version": "ClaimFirewall-v2.2.26-CorridorSim",
        "decision_precedence": DECLARED_PRECEDENCE_STR,
        "composite_tamper_decision_propagation": True,
        "composite_abort_precedence_codes": [c for c in DECLARED_PRECEDENCE if c in PRECEDENCE_CODE_DECISION],
        "composite_abort_code_to_decision": {c: d.value for c, d in PRECEDENCE_CODE_DECISION.items()},
        "composite_axiom_conflict_policy": "conflicting bridge_axiom_names downgrade AXIOM_SHIFT -> HOLD_EPIST and invalidate all postulates",
        "ledger_item_validator_enforced": ledger_items_verified,
        "manifest_input_contract": (
            "try_save_audit_manifest(ledger, out_path, *, allowed_base_dir, verified_sim_results); "
            "regimes regenerated from _spec + grid sizes (never the caller item); exact top-level and _arrays key sets; "
            "strict type+value equality (tol 0.0) against deterministic recomputation; physical-range sanity; "
            "whole ledger must be strict native JSON types"
        ),
        "description_policy": (
            "not drawn in PNG plots, but recorded in this manifest and therefore validated; "
            "fullwidth Latin/digit compat variants and non-{LATIN,JIS-JAPANESE} scripts rejected; "
            "Japanese/fullwidth punctuation allowlisted; U+30FB allowed only between JAPANESE letters"
        ),
        "description_allowed_punctuation": [f"U+{ord(ch):04X}" for ch in sorted(DESCRIPTION_ALLOWED_PUNCTUATION)],
        "stream_writer_threat_model": (
            "runtime allowlist of internal writer callbacks; success path requires fstat(fd)/lstat(target) "
            "(st_dev, st_ino) match, regular non-symlink file, nlink==1, mode 0o600; "
            "lstat inode check prevents unlinking externally replaced files; v2.2.24: POSIX O_DIRECTORY|O_NOFOLLOW dir_fd "
            "chain for creation and post-write re-walk (directory inode invariance), all path components non-symlink, "
            "parent.resolve(strict=True) unchanged and inside base; T104 reported SKIP when os.fchmod/POSIX unavailable; "
            "v2.2.26 (H1): on Windows (non-POSIX) replace/rename/unlink of the open target or its ancestor directories is blocked "
            "by the OS open-handle lock (PermissionError winerror 5/32) -> writer fails, False returned, own file reclaimed; "
            "T97/T103/T110 check a POSIX post-swap-detection contract and a non-POSIX lock contract separately"
        ),
        "max_composite_queries": MAX_COMPOSITE_QUERIES,
        "max_ledger_regimes": MAX_LEDGER_REGIMES,
        "description_operational_constraint": (
            "physics symbols such as η, τ, Δ, ± are rejected in description (Greek / non-ASCII symbols); "
            "write them in ASCII (eta, tau, Delta, +/-)"
        ),
        "max_plot_results": MAX_PLOT_RESULTS,
        "max_scatter_points": MAX_SCATTER_POINTS,
        "max_name_len": MAX_NAME_LEN,
        "max_desc_len": MAX_DESC_LEN,
        "max_consecutive_mn": MAX_CONSECUTIVE_MN,
        "max_consecutive_jp_mn": MAX_CONSECUTIVE_JP_MN,
        "allowed_identifier_scripts": sorted(ALLOWED_IDENTIFIER_SCRIPTS),
        "cjk_validation_policy": "JIS X 0213:2004 (euc_jis_2004 standalone; no cp932 fallback)",
        "cjk_validation_limitation": (
            "JIS X 0213 membership is not equivalent to modern Japanese common-use vocabulary; "
            "it blocks non-JIS Chinese simplified/extended characters but cannot distinguish "
            "shared CJK characters present in JIS X 0213 from Chinese usage."
        ),
        "mn_script_binding": "LATIN -> 0x0300-0x036F/0x20D0-0x20FF (<=2); JAPANESE kana -> 0x3099/0x309A (<=1)",
        "japanese_anchor_and_confusable_policy": (
            "Disallow CONTEXTUAL_JAPANESE_CONFUSABLES whenever LATIN appears anywhere in identifier, "
            "or inside digit-adjacent/anchorless Japanese clusters; anchor requires category=='Lo' non-confusable."
        ),
        "digit_adjacent_japanese_policy": (
            "identifiers only: any JAPANESE letter directly adjacent to ASCII digit 0-9 (either order) is TAMPER; "
            "write 実験_2, not 実験2; v2.2.24: JAPANESE and ASCII alnum/LATIN may be separated only by '_' "
            "(目A1, 目 1, 目-1, 目・1 are TAMPER); not applied to description; accepted residual: "
            "underscore-separated LATIN mix with unlisted look-alikes (Psi_目, 目_A01, M_エ_0) passes while listed ones (日_A01) are rejected"
        ),
        "japanese_punctuation_policy": (
            "ALLOWED_JAPANESE_PUNCTUATION permitted only in LATIN-free identifiers containing non-confusable Lo Japanese."
        ),
        "output_path_policy": (
            "concrete pathlib.Path, suffix in {'.png','.json'}, no '..', no symlinks, existing allowed_base_dir required, "
            "no overwrite of existing files/dirs, atomic O_CREAT|O_EXCL|O_NOFOLLOW write with inode-checked partial-file unlink"
        ),
        "allowed_japanese_punctuation": [f"U+{ord(ch):04X}" for ch in sorted(ALLOWED_JAPANESE_PUNCTUATION)],
        "identifier_edge_whitespace_forbidden": True,
        "canonical_linspace_rel_tol": 1e-9,
        "eta_max2_rel_tol_zero_atol": 1e-6,
        "physical_caps": {
            "max_temperature_k": MAX_TEMPERATURE_K,
            "max_snr_0": MAX_SNR_0,
            "max_gamma_min": MAX_GAMMA_MIN,
            "max_tau_plot": MAX_TAU_PLOT,
            "max_elapsed_tau": MAX_ELAPSED_TAU,
            "max_probe_beta": MAX_PROBE_BETA,
            "max_v_min_nats": MAX_V_MIN_NATS,
            "max_perturbation_delta": MAX_PERTURBATION_DELTA,
            "max_epsilon_k": MAX_EPSILON_K,
            "max_delta_t": MAX_DELTA_T,
        },
        "unsafe_unicode_categories": sorted(UNSAFE_UNICODE_CATEGORIES),
        "disallowed_zs_except_ascii_space": True,
        "invisible_mn_blocked": True,
        "invisible_filler_codepoints": [f"U+{cp:04X}" for cp in sorted(INVISIBLE_FILLER_CODEPOINTS)],
        "homoglyph_and_compat_blocked": True,
        "time_field_json_schema": "float | 'inf'",
        "parameter_status": "constitutive_benchmark",
        "claim_firewall_scope": "L0-L4 operational corridor / constitutive toy physics; L6 Q strictly firewalled",
        "suite_pass_count": f"{n_pass}/{len(suite_report)}",
        "suite_skip_count": n_skip,
        "suite_fail_count": n_fail,
        "suite_results": suite_report,
        "regimes": [{k: v for k, v in r.items() if not k.startswith("_")} for r in sim_results],
        "grid_refinement_convergence": grid_conv,
        "v_min_sweep": sens,
        "plot_artifact": plot_meta,
    }

    manifest_meta: Optional[Dict[str, str]] = None
    if out_dir_safe:
        manifest_meta = try_save_audit_manifest(
            ledger,
            out_dir / "corridor_audit_manifest_v2226.json",
            allowed_base_dir=out_dir,
            verified_sim_results=sim_results,
        )

    if manifest_meta:
        print(f"\nAudit manifest saved : {manifest_meta['path']} (mode={manifest_meta['write_mode']})")
        print(f"Manifest SHA-256     : {manifest_meta['sha256']}")
    else:
        print(
            "\nAudit manifest JSON  : skipped (destination already exists, out_dir is unsafe/symlink, or write failed)."
        )

    if plot_meta:
        print(
            f"Phase diagram saved  : {plot_meta['path']} "
            f"(grid_stride={plot_meta['applied_grid_stride']}x, thin={plot_meta['point_thinning']}x, "
            f"mode={plot_meta['write_mode']}, SHA-256: {plot_meta['sha256'][:16]}...)"
        )
    else:
        print(
            "Phase diagram PNG    : skipped (matplotlib unavailable, destination already exists, or path policy rejected)."
        )


if __name__ == "__main__":
    main()