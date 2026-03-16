# Copyright (C) 2026 Tim Woodall
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

from __future__ import annotations

import re
from typing import Protocol
from collections.abc import Sequence

from typeguard import typechecked

from .JSONTypes import JSONType, JSONDict
from .ButtonAdd import ButtonControls
from . import SpecialTypes
from . import LibreOfficeHelper

# {{{
class DataReference:
  @typechecked
  def __init__(self, v: DataProtocol, k:int|str|None = None) -> None:
    self.item = v
    self.key = k
    # TODO - can we eliminate this?
    self.name = v.name

  @typechecked
  def __repr__(self) -> str:
    return f"item={self.item} key={self.key}"

  @typechecked
  def delete(self) -> None:
    self.item.delete(self.key)

  @typechecked
  def add(self) -> None:
    self.item.add(self.key)

  @typechecked
  def null(self) -> None:
    self.item.null(self.key)

  @typechecked
  def to_json(self) -> tuple[bool, JSONType]:
    return self.item.to_json(self.key)

  @typechecked
  def edit(self, val:str|int|bool|float|None) -> None:
    self.item.edit(self.key, val)

  @typechecked
  def get(self) -> str|int|float|bool|JSONDict|None:
    return self.item.get(self.key)

  @typechecked
  def copy(self, src:JSONType) -> None:
    self.item.copy(self.key, src)
# }}}

# {{{ DataProtocolBase
class DataProtocolBase(Protocol):
  @typechecked
  def __init__(self, schema:JSONDict, response:SpecialTypes.ResponseData, parameters:SpecialTypes.ResponseData) -> None: ...

  @typechecked
  def __repr__(self) -> str: ...

  @typechecked
  def delete(self, k:int|str|None) -> None: ...

  @typechecked
  def add(self, k:int|str|None) -> None: ...

  @typechecked
  def null(self, k:int|str|None) -> None: ...

  @typechecked
  def edit(self, k:int|str|None, val:str|int|bool|float|None) -> None: ...

  @typechecked
  def get(self, k:int|str|None) -> str|int|float|bool|JSONDict|None: ...

  @typechecked
  def getData(self, keys:Sequence[str|int|bool|float]) -> "DataReference": ...
# }}} class DataProtocolBase

# {{{ DataProtocol
class DataProtocol(DataProtocolBase, Protocol):
  name: str|None

  @typechecked
  def calcPrefix(self, prefix:str, name:str|None) -> str:
#    name=name.replace(':','\\:') if name is not None else ''
#    return f"{prefix}:{name}"
    name=(':' + name.replace(':','\\:')) if name is not None else ''
    return f"{prefix}{name}"

  @staticmethod
  @typechecked
  def splitPrefix(s:str) -> tuple[str,list[str],str]:
    parts:list[str] = re.split(r'(?<!\\):', s)
    parts = [p.replace(r'\:', ':') for p in parts]
    if parts[0] == "EDIT":
      return parts[0],parts[1:-1],parts[-1]
    return parts[0],parts[1:],""

  @typechecked
  def to_json(self, k:int|str|None) -> tuple[bool,JSONType]: ...

  @typechecked
  def copy(self, k:int|str|None, src:JSONType) -> None: ...

  @typechecked
  def render(self, button_controls:ButtonControls, sheet:LibreOfficeHelper.LibreOfficeODSSheet, row:int, disableValidation:bool, prefix:str) -> int: ...

  @typechecked
  def recover(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, row:int) -> int: ...

  @typechecked
  def get_edit_keys(self, target:int, prefix:str) -> tuple[int,list[str],LibreOfficeHelper.CellData]: ...
# }}} class DataProtocol

# {{{ SheetDataProtocol
class SheetDataProtocol(DataProtocolBase, Protocol):
  @typechecked
  def to_json(self) -> JSONType: ...

  @typechecked
  def render(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet) -> int: ...

  @typechecked
  def recover(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet) -> None: ...

  @typechecked
  def get_edit_keys(self, target:int) -> tuple[list[str],str|int|bool|float|None]: ...
# }}} class SheetDataProtocol

# vim: set sw=2 sts=2 ts=2 expandtab:
