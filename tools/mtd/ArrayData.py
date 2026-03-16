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

import copy
from typing import overload, Literal

from typeguard import typechecked

from . import SheetData
from . import ValueData
from . import SelectData
from . import ObjectData
from . import XmlData
from .DataProtocols import DataProtocol, DataReference

from .JSONTypes import JSONType, JSONDict, JSONList, Jstr, castJstr, castJList, castJint
from . import SpecialTypes
from . import ErrorHandler
from . import ButtonAdd
from . import SchemaHelper
from . import LibreOfficeHelper

# {{{ ArrayData
class ArrayData(DataProtocol):
  # {{{ __init__
  @typechecked
  def __makeDefaultValue(self, items:JSONList|JSONDict) -> SelectData.SelectData|ValueData.ValueData|ArrayData|ObjectData.ObjectData|None:
    if isinstance(items, list):
      return SelectData.SelectData(None, True, items, SpecialTypes.ResponseData(valtype="UseDefault"))
    if SchemaHelper.get_type(items) in {'string', 'number', 'boolean', 'integer'}:
      return ValueData.ValueData(None, True, items, SpecialTypes.ResponseData(valtype="UseDefault"))
    if SchemaHelper.get_type(items) == 'array':
      return ArrayData(None, True, items, SpecialTypes.ResponseData(valtype="UseDefault"))
    if SchemaHelper.get_type(items) == 'object':
      return ObjectData.ObjectData(None, True, items, SpecialTypes.ResponseData(valtype="UseDefault"))
    ErrorHandler.fatal(f"Don't know how to handle {SchemaHelper.get_type(items)}", {})

  @typechecked
  def __init__(self, name:str|None, required:bool, schema_:JSONDict|None, response:SpecialTypes.ResponseData):
    if response.valtype in ("MissingData", "UseDefault") and schema_ is None:
      ErrorHandler.fatal("ArrayData needs response or schema", {})

    schema:JSONDict = schema_ if schema_ else {"items": {"type":"anything"}}

#    print(f"ArrayData name={name} required={required} response={response} schema={json.dumps(schema, indent=2)}")

    self.schema = schema
    self.name = name
    self.required = required
    self.items:list[SelectData.SelectData|ValueData.ValueData|ArrayData|ObjectData.ObjectData] = [] # This is the list of data
    self.description = SchemaHelper.desc(schema) if schema else "None"
    self.hidden = False
    self.isnullable = "nullable" in schema and schema["nullable"] == True
    self.isnull = False
    self.skip_recover = False

    if response.valtype == "MissingData":
      if self.required:
        raise SpecialTypes.SchemaValidationError(f"Missing ArrayData value '{self.name}' - need required value '{self.schema}'")
      self.hidden = True
      response = SpecialTypes.ResponseData(valtype="UseDefault")

    if "nullable" in schema and schema["nullable"] is True and response.valtype == "null":
      self.isnull = True
      response = SpecialTypes.ResponseData(valtype="UseDefault")

    items = schema['items']

    if response.valtype not in ("UseDefault", "array"):
      raise SpecialTypes.SchemaValidationError(f"Needed array but got {response.valtype}")

    lresponses = castJList(response.getlist()) if response.valtype != "UseDefault" else [SpecialTypes.UseDefault()]

    if items == SchemaHelper.anythingSelect:
      self.title = 'list/anything'
      if response.valtype == "UseDefault":
        return
    if items == {"type":"anything"}:
      items = copy.deepcopy(SchemaHelper.anythingSelect)
      self.schema['items'] = items
      self.title = 'list/anything'
      if response.valtype == "UseDefault":
        return

    for r in lresponses:
      if items is None:
        if isinstance(r, list):
          value:ArrayData|ObjectData.ObjectData|ValueData.ValueData|SelectData.SelectData = ArrayData(None, False, None, SpecialTypes.ResponseData(r))
          self.title = value.title
        elif isinstance(r, dict):
          value = ObjectData.ObjectData(None, False, None, SpecialTypes.ResponseData(r))
          self.title = value.title
        else:
          value = ValueData.ValueData(None, True, None, SpecialTypes.ResponseData(r))
          self.title = Jstr(schema, 'title') if 'title' in schema else 'NOTITLE'
      elif isinstance(items, list):
        value = SelectData.SelectData(None, True, items, SpecialTypes.ResponseData(r))
        self.title = value.title
      else:
        t = SchemaHelper.get_type(items)
        if t == "anything":
          if isinstance(r, list):
            t = "array"
          elif isinstance(r, dict):
            t = "object"
        if t == "anything":
          value = ValueData.ValueData(None, True, SchemaHelper.get_schema_for_value(r), SpecialTypes.ResponseData(r))
          self.title = Jstr(schema, 'title') if 'title' in schema else 'NOTITLE'
        elif t in {'string', 'number', 'boolean', 'integer'}:
          value = ValueData.ValueData(None, True, items, SpecialTypes.ResponseData(r))
          self.title = Jstr(schema, 'title') if 'title' in schema else 'NOTITLE'
        elif t == 'array':
          value = ArrayData(None, True, items, SpecialTypes.ResponseData(r))
          self.title = value.title
        elif t == 'object':
          value = ObjectData.ObjectData(None, True, items, SpecialTypes.ResponseData(r))
          self.title = value.title
        else:
          ErrorHandler.fatal(f"Don't know how to handle {t}", {})

      self.items.append(value)
  # }}} __init__

  # {{{ __repr__
  @typechecked
  def __repr__(self) -> str:
    r:str = f"ArrayData name='{self.name}' hidden={self.hidden}"
    for i,k in enumerate(self.items):
      r += f"\n {i} {k}"
    return r
  # }}} __repr__

  # {{{ render
  @typechecked
  def render(self, si:SheetData.SheetData, sheet:LibreOfficeHelper.LibreOfficeODSSheet, row:int, disableValidation:bool, prefix:str) -> int:
#    print(f"render ArrayData on row {row+1} name '{self.name}' prefix '{prefix}'")
    prefix = self.calcPrefix(prefix, self.name)
    LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.DESC_COL, row, LibreOfficeHelper.CellData(self.description))
    if self.hidden:
      si.button_controls.append(ButtonAdd.ButtonAdd(sheet, f"ADD:{prefix}", f"AADD {self.name}", LibreOfficeHelper.BUTTON1_COL, row))
      return row+1

    # First row is the entire array - we can delete the entire array if its not required or we can add an array item at the beginning
    LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.NAME_COL, row, LibreOfficeHelper.CellData(f"{self.name}:[" if self.name is not None else ":["))
    if not self.required:
      si.button_controls.append(ButtonAdd.ButtonAdd(sheet, f"DELETE:{prefix}", f"ADELETE {self.name}", LibreOfficeHelper.BUTTON1_COL, row))

    if self.isnull:
      LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.NULL_COL, row, LibreOfficeHelper.CellData("N"), True)
    else:
      LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.NULL_COL, row, LibreOfficeHelper.CellData(None), True)
      si.button_controls.append(ButtonAdd.ButtonAdd(sheet, f"ADD:{prefix}:0", f"AADD {self.name}:[0]", LibreOfficeHelper.BUTTON2_COL, row))

    row += 1

    if self.items is None or self.isnull:
      LibreOfficeHelper.dump_to_sheet_cell(sheet, 0, row, LibreOfficeHelper.CellData("]"))
      if self.isnullable:
        si.button_controls.append(ButtonAdd.ButtonAdd(sheet, f"NULL:{prefix}", f"ANULL {'clear' if self.isnull else 'set'}", LibreOfficeHelper.BUTTON1_COL, row))
      row += 1
      return row

    for idx,v in enumerate(self.items):
      LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.NAME_COL, row, LibreOfficeHelper.CellData(f"[{idx}]"))
      si.button_controls.append(ButtonAdd.ButtonAdd(sheet, f"ADD:{prefix}:{idx+1}", f"AADD {self.name}:[{idx+1}]", LibreOfficeHelper.BUTTON2_COL, row))
      si.button_controls.append(ButtonAdd.ButtonAdd(sheet, f"DELETE:{prefix}:{idx}", f"ADELETE {self.name}:[{idx}]", LibreOfficeHelper.BUTTON1_COL, row))
      # Render the array item on third row
      row = v.render(si, sheet, row+1, disableValidation, f"{prefix}:{idx}")
    # End the array
    LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.NAME_COL, row, LibreOfficeHelper.CellData("]"))
    if self.isnullable:
      si.button_controls.append(ButtonAdd.ButtonAdd(sheet, f"NULL:{prefix}", f"ANULL {'clear' if self.isnull else 'set'}", LibreOfficeHelper.BUTTON1_COL, row))
    row += 1
    return row
  # }}} render

  # {{{ get_row_range
  @staticmethod
  @typechecked
  def get_row_range(sheet:LibreOfficeHelper.LibreOfficeODSSheet, row:int) -> int:
    level = 0
    for r in range(row, row+2000):
      s = sheet.getCellByPosition(LibreOfficeHelper.NAME_COL, r).String
      if s.endswith(':['): # handle nested array
        level += 1
      if s == ']':
        level -= 1
        if not level:
          return r+1
    ErrorHandler.fatal(f"Didn't find end of array between {row+1} and {row+2001}", {})
  # }}} get_row_range

  # {{{ recover
  @typechecked
  def recover(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, row:int) -> int:
#    print(f"recover ArrayData name '{self.name}' from {row+1}")
    if self.skip_recover:
      self.skip_recover = False
      return self.get_row_range(sheet, row)
    cell = sheet.getCellByPosition(LibreOfficeHelper.NAME_COL, row)

    endrow = self.get_row_range(sheet, row)
    if cell.String == "":
      self.hidden = True
      return row+1
    if cell.String != (f"{self.name}:[" if self.name is not None else ":["):
      raise SpecialTypes.SchemaValidationError(f"Recovering {cell.String} but we are {self.name}:[")
#    print(f"recover ArrayData name '{self.name}' from row {row+1} to {endrow+1}")
    self.hidden = False

    if self.isnullable and LibreOfficeHelper.CellData.from_cell(sheet.getCellByPosition(LibreOfficeHelper.NULL_COL, row), "string") == LibreOfficeHelper.CellData("N"):
      self.isnull = True
      return endrow

    self.isnull = False
    row += 1  # Skip the array header

    idx = 0
    while row < endrow:
      s = sheet.getCellByPosition(LibreOfficeHelper.NAME_COL, row).String
      if s in (']', ''):
        row += 1
        continue
      if s != f"[{idx}]":
        ErrorHandler.fatal(f"Expected [{idx}] but got '{s}'", {})
      row += 1
      if idx >= len(self.items):
        items = copy.deepcopy(self.schema['items'])
        if items == SchemaHelper.anythingSelect:
          s = sheet.getCellByPosition(LibreOfficeHelper.NAME_COL, row).String
          if s.endswith(':<'):
            pass
          elif s.endswith(':{'):
            items = copy.deepcopy(SchemaHelper.anythingObject)
          elif s.endswith(':['):
            items = copy.deepcopy(SchemaHelper.anythingList)
          else:
            items = SchemaHelper.get_schema_for_value(sheet.getCellByPosition(LibreOfficeHelper.VAL_COL, row).String)
        nv = self.__makeDefaultValue(items)
        if nv is None:
          ErrorHandler.fatal(f"Can't add to array", {})
        self.items.append(nv)
      e = LibreOfficeHelper.get_row_range(sheet, row)
      row = self.items[idx].recover(sheet, row)
      assert row == e
      idx += 1

    if self.items is not None:
      self.items[:] = self.items[:idx]

    return row
  # }}} recover

  # {{{ to_json_impl
  @typechecked
  def to_json_impl(self) -> JSONList|None:
    if self.isnull:
      return None
    data:JSONList = []
    for v in self.items:
      j = v.to_json()
      if j[0]:
        data.append(j[1])
    return data
  # }}} to_json_impl

  # {{{ to_json
  @typechecked
  def to_json(self) -> tuple[bool,JSONDict|JSONList|None]:
    if self.hidden:
      return (False,None)
    data = self.to_json_impl()
    if self.name and self.name != "_value":
      return (True, { self.name: data })
    return (True, data)
  # }}} to_json

  # {{{ get_edit_keys
  @typechecked
  def get_edit_keys(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, row:int, target:int, prefix:str) -> tuple[int,list[str|list[str]],LibreOfficeHelper.CellData]:
#    print(f"get_edit_keys ArrayData on row {row+1} name '{self.name}' prefix '{prefix}'")
    prefix = self.calcPrefix(prefix, self.name)
    if self.hidden:
      return row+1, [], LibreOfficeHelper.CellData(None)

    row += 1
    for idx,v in enumerate(self.items):
      row,rval,cv = v.get_edit_keys(sheet, row+1, target, f"{prefix}:{idx}")
      if rval != []:
        return row,rval,cv
    row += 1
    return row,[],LibreOfficeHelper.CellData(None)
  # }}} get_edit_keys

  # {{{ _dispatch_s
  @overload
  def _dispatch_s(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, keys:list[str|int|bool|float], method: Literal["getData"]) -> ArrayData|ObjectData.ObjectData|SelectData.SelectData|ValueData.ValueData|XmlData.XmlData: ...
  @overload
  def _dispatch_s(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, keys:list[str|int|bool|float], method: Literal["get"]) -> str|int|float|bool: ...
  @overload
  def _dispatch_s(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, keys:list[str|int|bool|float], method: Literal["edit"]) -> None: ...
  @typechecked
  def _dispatch_s(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, keys:list[str|int|bool|float], method:str) -> str|int|float|bool|None|ArrayData|ObjectData.ObjectData|SelectData.SelectData|ValueData.ValueData|XmlData.XmlData|JSONType:
    print(f"ArrayData::_dispatch_s({method}) {keys} {self.name}")
    if self.name is None:
      keys = ["", *keys]
    if len(keys) < 1:
      ErrorHandler.fatal(f"Keys too short {keys}", {})
    if keys[0] != str(self.name if self.name is not None else ""):
      ErrorHandler.fatal(f"{keys[0]} != {self.name}", {})
    print(f"method={method} keys={keys}")
    if method == "getData":
      if len(keys) == 1:
        return self
      if len(keys) == 2:
        print("len2")
        try:
          print(f"keys[1]={keys[1]}")
          idx = int(keys[1])
          return self.items[int(keys[1])]
        except ValueError:
          pass
    if self.hidden:
      ErrorHandler.fatal("dispatch_s on hidden", {})
    if method == "get":
      if len(keys) == 1:
        return len(self.items)
#      if len(keys) == 2:
#        try:
#          return self.items[int(keys[1])].get(sheet, [])
#          int(keys[1])
#          return {castJstr(keys[1]): self.to_json_impl()}
#        except ValueError:
#          pass
    if len(keys) < 2:
      ErrorHandler.fatal(f"Keys too short {keys}", {})
#    if len(keys) == 2 and method == "edit":
#      self.items[int(keys[1])].edit(sheet, [])
#      x = ArrayData(self.name, self.required, self.schema, SpecialTypes.ResponseData(keys[1]))
#      self.items = x.items
#      self.skip_recover = True
#      return None
    print(keys)
    return getattr(self.items[int(keys[1])], method)(sheet, keys[2:]) # type: ignore[no-any-return]
  # }}} _dispatch_s

  # {{{ null
  @typechecked
  def null(self, k:int|str|None) -> None:
    if self.hidden:
      ErrorHandler.fatal("null on hidden", {})
    if k is not None:
      self.items[castJint(k)].null(None)
    else:
      self.isnull = not self.isnull
  # }}} null

  # {{{ delete
  @typechecked
  def delete(self, k:int|str|None) -> None:
    if k is not None:
      del self.items[castJint(k)]
    else:
      self.hidden = True
  # }}} delete

  # {{{ add
  @typechecked
  def add(self, k:int|str|None) -> None:
    if k is not None:
      v = self.__makeDefaultValue(self.schema['items'])
      if v is not None:
        self.items.insert(castJint(k), v)
    else:
      self.hidden = False
  # }}} add

  # {{{ copy
  @typechecked
  def copy(self, k:int|str|None, src:JSONType|None) -> None:
#    print(f"ArrayData::copy {src}")
    if k is not None:
      self.items[castJint(k)].copy(k, src)
      return
    if src is None:
      self.hidden = True
      return
    n = ArrayData(self.name, self.required, self.schema, SpecialTypes.ResponseData(src))
    self.items = n.items
    self.hidden = False
  # }}} copy

  # {{{ getData
  @typechecked
  def getData(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, keys:list[str|int|bool|float]) -> DataReference:
#    return DataReference(self._dispatch_s(sheet, keys, "getData"))
#    print(f"ArrayData::_dispatch_s({method}) {keys} {self.name}")
    if self.name is None:
      keys = ["", *keys]
    if len(keys) < 1:
      ErrorHandler.fatal(f"Keys too short {keys}", {})
    if keys[0] != str(self.name if self.name is not None else ""):
      ErrorHandler.fatal(f"{keys[0]} != {self.name}", {})
    if len(keys) == 1:
      return DataReference(self)
    if len(keys) == 2:
      return DataReference(self, int(keys[1]))
    if self.hidden:
      ErrorHandler.fatal("getData on hidden", {})
    return self.items[int(keys[1])].getData(sheet, keys[2:])
  # }}} getData

  # {{{ get
  @typechecked
  def get(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, keys:list[str|int|bool|float]) -> str|int|float|bool:
    return self._dispatch_s(sheet, keys, "get")
  # }}} get

  # {{{ edit
  @typechecked
  def edit(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, k:int|str|None, val:str|int|bool|float) -> None:
    print(f"ArrayData::edit {val} {self.name}")
    if self.hidden:
      ErrorHandler.fatal("dispatch_s on hidden", {})
    if k is not None:
      self.items[castJint(k)].edit(sheet, None, val)
    else:
      x = ArrayData(self.name, self.required, self.schema, SpecialTypes.ResponseData(val))
      self.items = x.items
      self.skip_recover = True
      return None
  # }}} edit

# }}} class ArrayData

# vim: set sw=2 sts=2 ts=2 expandtab:
