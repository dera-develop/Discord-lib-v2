from __future__ import annotations
from typing import Any, TypeVar

from discord_lib2.objects.types import *

T = TypeVar("T", bound="DataCacheBase")

class Missing:
  pass

MISSING = Missing()

class CacheError(Exception):
  def __init__(self, *args: object) -> None:
     super().__init__(*args)

class CacheUpdatePreProcessingError(CacheError):
  def __init__(self, error: str) -> None:
    super().__init__(f"cache update pre-processing error || {error}")

class CacheUpdateProcessingError(CacheError):
  def __init__(self, error: str) -> None:
    super().__init__(f"cache update processing error || {error}")

class UnloadedFieldError(CacheError):
   def __init__(self, parent_key: str, key: str) -> None:
      super().__init__(f"cache unloaded error || {f"{parent_key}.{key}"!r} is not loaded")

class NormalizedRule:
  def __init__(self, key: str, path: str, from_list: bool=False, to_dict: bool=False) -> None:
    """
    ### replaceルール定義
    キャッシュ更新処理事前処理の置き換え処理ルール定義
    各オブジェクトの_REPLACE_MAPPINGに定義
    #### 引数
    - key: 置き換え対象のキー
    - path: 新しいデータにする値のあるキー（子オブジェクトのキー以降）
      "search.path"のように，"."でオブジェクトを跨ぐ
    - from_list: 置き換え前のデータがリストの場合True
    - to_dict: 置き換え前のリストを辞書にする場合True
    """
    self.key = key                # 対象キー  
    self.paths = path.split(".")  # キー捜索捜索パス（子オブジェクト以降）
    self.is_list = from_list      # ソースがリストかのフラグ
    self.to_dict = to_dict        # 辞書化フラグ

def get_path_data(data: dict[str, Any], keys: list[str]) -> snowflake|int|str:
  """ 指定パスの値を返す """
  current = data
  log_path: str = ""
  for key in keys:
    if not isinstance(current, dict):
      raise CacheUpdatePreProcessingError(f"invalid key, path: {log_path[:-1]}")
    current = current.get(key)
    log_path += f"{key!r}."
    if current is None:
      raise CacheUpdatePreProcessingError(f"data is None or invalid path, path: {log_path[:-1]}")
  if type(current) not in (snowflake, int, str):
    raise CacheUpdatePreProcessingError(f"invalid value type, path: {log_path[:-1]}, type: {str(type(current))}")
  return current  #type: ignore

def __data_replace(data: dict[str, Any], replace_data: NormalizedRule) -> list|dict|str|int|None:
  raw_data: dict[str, Any]|list[dict[str, Any]]|None = data.get(replace_data.key)
  if raw_data is None: return
  if isinstance(raw_data, list):
    if replace_data.to_dict:
      results: dict[snowflake|str|int, Any] = {}
      for d in raw_data:
        if not isinstance(d, dict): raise CacheUpdatePreProcessingError(f"invalid received value type | key: {replace_data.key!r}, required: dict, now: {str(type(d))!r}")
        new_key = get_path_data(d, replace_data.paths)
        if new_key in results:
          if d == results[new_key]: continue
          elif len(results[new_key]) > len(d): continue
          else: results[new_key] = d
        else:
          results[new_key] = d
      return results
    if replace_data.is_list:
      return [get_path_data(d, replace_data.paths) for d in raw_data]
  if replace_data.to_dict or replace_data.is_list: raise CacheUpdatePreProcessingError(f"invalid received value type | key: {replace_data.key!r}, required: list, now: {str(type(raw_data))!r}")
  if isinstance(raw_data, dict):
    return get_path_data(raw_data, replace_data.paths)
  else:
    raise CacheUpdatePreProcessingError(f"invalid received value type | key: {replace_data.key!r}, required: dict, now: {str(type(raw_data))!r}")

def replace(data: dict[str, Any], mapping: list[NormalizedRule]):
  new_data = data.copy()
  for replace_data in mapping:
    if replace_data.key not in new_data: continue
    v = __data_replace(new_data, replace_data)
    if v is None: continue
    new_data[replace_data.key] = v
  return new_data

class DataUpdator:
  def __init__(self, data: dict[str, Any], obj: object) -> None:
    self.data = data
    self.obj = obj

  def set_raw(self, key: str):
    value = self.data.get(key, MISSING)
    if value is not MISSING:
      setattr(self.obj, key, value)

  def set_class(self, key: str, create_class: type[T]):
    value = self.data.get(key, MISSING)
    if value is not MISSING:
      if value is None:
        self.set_raw(key)
      else:
        if not isinstance(value, dict):
          raise CacheUpdateProcessingError(f"invalid value type | key: {key!r}, need: dict, now: {str(type(value))!r}")
        try:
          now: DataCacheBase|Missing|None = getattr(self.obj, key)
        except UnloadedFieldError:
          new_class = create_class()
          new_class._update(value)
          setattr(self.obj, key, new_class)
          return
        if isinstance(now, Missing) or now is None:
          new_class = create_class()
          new_class._update(value)
          setattr(self.obj, key, new_class)
          return
        else:
          now._update(value)  #type: ignore

  def set_list(self, key: str, create_class: type[T]|None=None):
    value = self.data.get(key, MISSING)
    if value is not MISSING:
      if value is None or create_class is None:
        self.set_raw(key)
      else:
        datas = []
        if not isinstance(value, list):
          raise CacheUpdateProcessingError(f"invalid value type | key: {key!r}, need: list, now: {str(type(value))!r}")
        for v in value:
          new_class = create_class()
          new_class._update(v)
          datas.append(new_class)
        setattr(self.obj, key, datas)

  def set_dict_object(self, key: str, create_class: type[T]):
    values: dict[snowflake|str|int, dict[str, Any]] = self.data.get(key, MISSING)
    if values is MISSING: return
    if values is None:
      self.set_raw(key)
      return
    if not isinstance(values, dict): raise CacheUpdateProcessingError(f"invalid value type | key: {key!r}, need: dict, now: {str(type(values))!r}")
    try:
      results: dict[snowflake|str|int, T]|Missing|None = getattr(self.obj, key)
    except UnloadedFieldError:
      results = {}
    if isinstance(results, Missing) or results is None:
      results = {}
    for k, v in values.items():
      if not isinstance(v, dict): raise CacheUpdateProcessingError(f"invalid value type (in dict) | key: {key!r}, d_key: {k!r}, need: dict, now: {str(type(values))!r}")
      if k not in results:
        new_class = create_class()
        new_class._update(v)
        results[k] = new_class
      else:
        results[k]._update(v)
    setattr(self.obj, key, results)

class DataCacheBase:
  _REPLACE_MAPPING: list[NormalizedRule] = []

  def __init__(self) -> None:
    pass

  def __getattr__(self, name):
    annotations = getattr(type(self), "__annotations__", {})
    if name in annotations:
      raise UnloadedFieldError(type(self).__name__, name)

  def _update(self, data: dict[str, Any]):
    new_data = replace(data, self._REPLACE_MAPPING)
    updator = DataUpdator(new_data, self)
    self._regist_data(updator)

  def _regist_data(self, updator: DataUpdator):
    """ キャッシュ登録関数（オーバーライド定義依存） """
    pass
