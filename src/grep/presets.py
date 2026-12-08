import json
import os
from typing import List, Optional, Tuple


class SearchPresets:
    """
    外部ファイル (presets.json) から検索パターン（スニペット）を読み込んで管理するクラス。
    """

    _presets: Optional[List[Tuple[str, str, bool]]] = None
    # 実行場所に関わらず config/presets.json を見つけられるように絶対パスを構築
    _BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    PRESETS_FILE = os.path.join(_BASE_DIR, "config", "presets.json")

    @classmethod
    def _load_presets_if_needed(cls) -> None:
        """presets.json からデータを読み込み、_presets キャッシュを構築します。

        全件の読み込みに成功した場合だけキャッシュを確定します。
        途中で不正な要素に当たった場合は、部分的な結果を残さず空リストにします。
        """
        if cls._presets is not None:
            return

        cls._presets = []
        if not os.path.exists(cls.PRESETS_FILE):
            return

        try:
            with open(cls.PRESETS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

            if not isinstance(data, list):
                raise TypeError("presets.json のトップレベルは list である必要があります")

            loaded: List[Tuple[str, str, bool]] = []
            for cat_info in data:
                if not isinstance(cat_info, dict):
                    raise TypeError("カテゴリ要素は dict である必要があります")
                items = cat_info.get("items", [])
                if not isinstance(items, list):
                    raise TypeError("items は list である必要があります")
                for item in items:
                    if not isinstance(item, list) or len(item) != 3:
                        raise ValueError("プリセット要素は 3 要素の list である必要があります")
                    label, pattern, is_regex = item
                    loaded.append((label, pattern, is_regex))

            cls._presets = loaded
        except (json.JSONDecodeError, ValueError, TypeError, OSError):
            # 読み込み失敗時は部分結果を残さず空のまま
            cls._presets = []

    @classmethod
    def get_all(cls) -> List[Tuple[str, str, bool]]:
        """すべてのプリセットのコピーを返します。

        呼び出し側が戻り値を変更しても、内部キャッシュには影響しません。
        """
        cls._load_presets_if_needed()
        return list(cls._presets or [])

    @classmethod
    def get_by_label(cls, label: str) -> Tuple[str, bool]:
        """ラベル名から検索パターンを取得します。"""
        cls._load_presets_if_needed()
        for preset_label, pattern, is_regex in cls._presets or []:
            if preset_label == label:
                return pattern, is_regex
        return "", False
