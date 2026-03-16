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
from typing import Protocol, overload, Literal

from typeguard import typechecked

from .JSONTypes import JSONType, JSONDict
from . import SpecialTypes
from . import LibreOfficeHelper
from . import SheetData
from . import ArrayData
from . import ValueData
from . import SelectData
from . import ObjectData
from . import XmlData

# {{{
class DataReference:
  @typechecked
  def __init__(self, v: ArrayData.ArrayData|ObjectData.ObjectData|SelectData.SelectData|ValueData.ValueData|XmlData.XmlData, k:int|str|None = None) -> None:
    self.item = v
    self.key = k
    # TODO - can we eliminate this?
    self.name = v.name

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
  def edit(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, val:str|int|bool|float) -> None:
    self.item.edit(sheet, self.key, val)

  @typechecked
  def copy(self, src:JSONType|None) -> None:
    self.item.copy(self.key, src)

#  @typechecked
#  def get(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet) -> str|int|float|bool|None:
#    return self.item.get(sheet, [self.key])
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
  def get(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, keys:list[str|int|bool|float]) -> str|int|float|bool|None: ...

  @typechecked
  def getData(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, keys:list[str|int|bool|float]) -> DataReference: ...

  @typechecked
  def edit(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, k:int|str|None, val:str|int|bool|float) -> None: ...

  @overload
  def _dispatch_s(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, keys:list[str|int|bool|float], method: Literal["get"]) -> str|int|float|bool: ...
  @overload
  def _dispatch_s(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, keys:list[str|int|bool|float], method: Literal["edit"]) -> None: ...
  @typechecked
  def _dispatch_s(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, keys:list[str|int|bool|float], method:str) -> str|int|float|bool|None|ArrayData.ArrayData|ObjectData.ObjectData|SelectData.SelectData|ValueData.ValueData|XmlData.XmlData: ...


# }}} class DataProtocolBase

# {{{ DataProtocol
class DataProtocol(DataProtocolBase, Protocol):
  @typechecked
  def calcPrefix(self, prefix:str, name:str|None) -> str:
#    name=name.replace(':','\\:') if name is not None else ''
#    return f"{prefix}:{name}"
    name=(':' + name.replace(':','\\:')) if name is not None else ''
    return f"{prefix}{name}"

  @staticmethod
  @typechecked
  def splitPrefix(s:str) -> list[str|list[str]]:
    parts:list[str] = re.split(r'(?<!\\):', s)
    parts = [p.replace(r'\:', ':') for p in parts]
    if parts[0] == "EDIT":
      return [parts[0],parts[1:-1],parts[-1]]
    return [parts[0],parts[1:]]

  @typechecked
  def to_json(self) -> tuple[bool,JSONType]: ...

  @typechecked
  def copy(self, k:int|str|None, src:JSONType|None) -> None: ...

  @typechecked
  def render(self, si:SheetData.SheetData, sheet:LibreOfficeHelper.LibreOfficeODSSheet, row:int, disableValidation:bool, prefix:str) -> int: ...

  @typechecked
  def recover(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, row:int) -> int: ...

  @typechecked
  def get_edit_keys(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, row:int, target:int, prefix:str) -> tuple[int,list[str|list[str]],LibreOfficeHelper.CellData]: ...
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
  def get_edit_keys(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, target:int) -> list[str|int|float|bool|None|list[str]]: ...
# }}} class SheetDataProtocol

# vim: set sw=2 sts=2 ts=2 expandtab:
