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
from . import ArrayData
from . import ValueData
from . import SelectData
from . import XmlData
from .DataProtocols import DataProtocol, DataReference

from .JSONTypes import JSONType, JSONDict, castJDict, castJstr
from . import SpecialTypes
from . import ErrorHandler
from . import GlobalVars
from . import ButtonAdd
from . import SchemaHelper
from . import LibreOfficeHelper

# {{{ ObjectData
class ObjectData(DataProtocol):
  # {{{ __init__
  @typechecked
  def __init__(self, name:str|None, required:bool, schema_:JSONDict|None, response:SpecialTypes.ResponseData):
    if response.valtype in ("MissingData", "UseDefault") and schema_ is None:
      ErrorHandler.fatal("ObjectData needs response or schema", {})

    schema:JSONDict = schema_ if schema_ else {}

#    print(f"ObjectData name={name} required={required} response={response} schema={json.dumps(schema, indent=2)}")

    self.schema = schema
    self.name = name
    self.required = required
    self.values:list[ArrayData.ArrayData|ObjectData|SelectData.SelectData|ValueData.ValueData] = []
    self.description = SchemaHelper.desc(schema)
    self.hidden = False
    self.isnullable = "nullable" in schema and schema["nullable"] == True
    self.isnull = False
    self.title:str = SchemaHelper.title(schema)
    self.additionalProperties = True
    self.skip_recover = False

    if response.valtype == "MissingData":
      if self.required:
        raise SpecialTypes.SchemaValidationError(f"Missing ObjectData value '{self.name}' - need required value '{self.schema}'")
      self.hidden = True
      response = SpecialTypes.ResponseData(valtype="UseDefault")

    if "nullable" in schema and schema["nullable"] is True and response.valtype == "null":
      self.isnull = True
      # We must populate values so that clearing the null does something sane
      response = SpecialTypes.ResponseData(valtype="UseDefault")

    r:set[str] = set(schema['required']) if 'required' in schema else set()

    @typechecked
    def getresp(key:str) -> SpecialTypes.ResponseData:
      if response.valtype in {"UseDefault", "MissingData"}:
        return response
      if response.valtype != "object":
        raise SpecialTypes.SchemaValidationError(f"Type mismatch, expected object but got {response}")
      if key not in castJDict(response.getdict()):
        return SpecialTypes.ResponseData()
      return SpecialTypes.ResponseData(castJDict(response.getdict())[key])

    properties:set[str] = set()
    if 'properties' in schema:
      for k,v in schema['properties'].items():
        properties.add(k)
        resp = getresp(k)
        if isinstance(v, list):
          self.values.append(SelectData.SelectData(k, k in r, v, resp))
        elif SchemaHelper.get_type(v) in {'string', 'number', 'boolean', 'integer'}:
          self.values.append(ValueData.ValueData(k, k in r, v, resp))
        elif SchemaHelper.get_type(v) == 'array':
          self.values.append(ArrayData.ArrayData(k, k in r, v, resp))
        elif SchemaHelper.get_type(v) == 'object':
          self.values.append(ObjectData(k, k in r, v, resp))
        else:
          ErrorHandler.fatal(f"Don't know how to handle {SchemaHelper.get_type(v)}", v)
        r.discard(k)

    if r:
      raise SpecialTypes.SchemaValidationError(f"Missing required property {r}")

    if 'additionalProperties' in schema and schema["additionalProperties"] is False:
      if response.valtype not in {"MissingData", "UseDefault"}:
        if not properties >= set(castJDict(response.getdict()).keys()):
          raise SpecialTypes.SchemaValidationError(f"Unexpected properties {set(castJDict(response.getdict()).keys())-properties}")
      self.additionalProperties = False
      return

    if response.valtype in {"MissingData", "UseDefault"}:
      return

    s = schema['additionalProperties'] if 'additionalProperties' in schema and schema['additionalProperties'] is not True else None

    if response.valtype != "object":
      raise SpecialTypes.SchemaValidationError(f"Expected object but got {response.valtype}")
    for k in castJDict(response.getdict()):
      if k not in properties:
        resp = getresp(k)
        GlobalVars.GlobalVars.warnings.append(f"WARNING - Unexpected additionalProperties key={k}, value={resp}")
        if resp.valtype == "array":
          self.values.append(ArrayData.ArrayData(k, False, s, resp))
        elif resp.valtype == "object":
          self.values.append(ObjectData(k, False, s, resp))
        else:
          self.values.append(ValueData.ValueData(k, False, s, resp))
    return
  # }}} __init__

  # {{{ __repr__
  @typechecked
  def __repr__(self) -> str:
    r:str = f"ObjectData: name='{self.name}' hidden={self.hidden}"
    for k in self.values:
      r += "\n" + "\n".join("o " + line for line in f"{k}".splitlines())
    return r
  # }}} __repr__

  # {{{ render
  @typechecked
  def render(self, si:SheetData.SheetData, sheet:LibreOfficeHelper.LibreOfficeODSSheet, row:int, disableValidation:bool, prefix:str) -> int:
#    print(f"render ObjectData on row {row+1} name '{self.name}' prefix '{prefix}'")
    prefix = self.calcPrefix(prefix, self.name)
    LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.DESC_COL, row, LibreOfficeHelper.CellData(self.description))
    if self.hidden:
      si.button_controls.append(ButtonAdd.ButtonAdd(sheet, f"ADD:{prefix}", f"OADD {self.name}", LibreOfficeHelper.BUTTON1_COL, row))
      return row+1

    LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.NAME_COL, row, LibreOfficeHelper.CellData(f"{self.name}:{{" if self.name is not None else ":{"))
    if not self.required:
      si.button_controls.append(ButtonAdd.ButtonAdd(sheet, f"DELETE:{prefix}", f"ODELETE {self.name}", LibreOfficeHelper.BUTTON1_COL, row))

    if self.isnullable:
      si.button_controls.append(ButtonAdd.ButtonAdd(sheet, f"NULL:{prefix}", f"ONULL {'clear' if self.isnull else 'set'}", LibreOfficeHelper.BUTTON2_COL, row))

    if self.isnull:
      LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.NULL_COL, row, LibreOfficeHelper.CellData("N"), True)
      row += 1
      LibreOfficeHelper.dump_to_sheet_cell(sheet, 0, row, LibreOfficeHelper.CellData("}"))
      row += 1
      return row

    LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.NULL_COL, row, LibreOfficeHelper.CellData(None), True)

    row += 1

    names=set()
    for d in self.values:
      names.add(d.name)
      row = d.render(si, sheet, row, disableValidation, f"{prefix}")

    if self.additionalProperties:
      idx = 0
      while f"additional-{idx}" in names:
        idx += 1
      si.button_controls.append(ButtonAdd.ButtonAdd(sheet, f"ADD:{prefix}:additional-{idx}", f"Add optional property", LibreOfficeHelper.BUTTON1_COL, row))
      row += 1

    LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.NAME_COL, row, LibreOfficeHelper.CellData("}"))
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
      if s.endswith(':{'): # nested object
        level += 1
      if s == '}':
        level -= 1
        if not level:
          return r+1
    ErrorHandler.fatal(f"Didn't find end of object between {row+1} and {row+2001}", {})
  # }}} get_row_range

  # {{{ recover
  @typechecked
  def recover(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, row:int) -> int:
#    print(f"recover ObjectData name '{self.name}' from row {row+1} values are {[d.name for d in self.values]}")
    if self.skip_recover:
      self.skip_recover = False
      return self.get_row_range(sheet, row)
    cell = sheet.getCellByPosition(LibreOfficeHelper.NAME_COL, row)

    endrow = self.get_row_range(sheet, row)
    if cell.String == "":
      self.hidden = True
      return row
    if cell.String != (f"{self.name}:{{" if self.name is not None else ":{"):
      raise SpecialTypes.SchemaValidationError(f"Recovering {cell.String} but we are {self.name}:{{")
#    print(f"recover ObjectData name '{self.name}' from row {row+1} to {endrow+1}")
    self.hidden = False

    if self.isnullable and LibreOfficeHelper.CellData.from_cell(sheet.getCellByPosition(LibreOfficeHelper.NULL_COL, row), "string") == LibreOfficeHelper.CellData("N"):
      self.isnull = True
      return endrow

    self.isnull = False
    row += 1

    if self.values is None:
      return row

    names = {d.name for d in self.values}
    while row < endrow:
      s = sheet.getCellByPosition(LibreOfficeHelper.NAME_COL, row).String
      if s in ('}', ''):
        row += 1
        continue
      found = False
      for d in self.values:
        if d.name is None:
          ErrorHandler.fatal(f'object key is None {d}', {})
        if s == d.name or s[:-1] == d.name + ':':
          row = d.recover(sheet, row)
          found = True
          names.remove(d.name)  # discard doesn't require the value to exist
          break
      if not found:
        e = LibreOfficeHelper.get_row_range(sheet, row)
        if s.endswith(':<'):
          self.values.append(SelectData.SelectData(s.removesuffix(':<'), False, copy.deepcopy(SchemaHelper.anythingSelect), SpecialTypes.ResponseData(valtype="UseDefault")))
        elif s.endswith(':{'):
          self.values.append(ObjectData(s.removesuffix(':{'), False, copy.deepcopy(SchemaHelper.anythingObject), SpecialTypes.ResponseData(valtype="UseDefault")))
        elif s.endswith(':['):
          self.values.append(ArrayData.ArrayData(s.removesuffix(':['), False, copy.deepcopy(SchemaHelper.anythingList), SpecialTypes.ResponseData(valtype="UseDefault")))
        else:
          c = sheet.getCellByPosition(LibreOfficeHelper.VAL_COL, row).String
          self.values.append(ValueData.ValueData(s, False, SchemaHelper.get_schema_for_value(c), SpecialTypes.ResponseData(valtype="UseDefault")))
        row = self.values[-1].recover(sheet, row)
        assert e == row

    if names:
      for d in self.values:
        if d.name in names:
          d.hidden = True

    return row
  # }}} recover

  # {{{ to_json_impl
  @typechecked
  def to_json_impl(self) -> JSONDict|None:
    if self.isnull:
      return None
    data:JSONDict = {}
    for d in self.values:
      j = d.to_json()
      if j[0]:
        data.update(castJDict(j[1]))
    return data
  # }}} to_json_impl

  # {{{ to_json
  @typechecked
  def to_json(self) -> tuple[bool,JSONDict|None]:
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
#    print(f"get_edit_keys ObjectData on row {row+1} name '{self.name}' prefix '{prefix}'")
    prefix = self.calcPrefix(prefix, self.name)
    endrow = self.get_row_range(sheet, row)
    if endrow <= target:
      return endrow, [], LibreOfficeHelper.CellData(None)

    row += 1 # :{

    while row < endrow:
      s = sheet.getCellByPosition(LibreOfficeHelper.NAME_COL, row).String
      if s in ('}', ''):
        row += 1
        continue
      for d in self.values:
        if d.name is None:
          ErrorHandler.fatal(f'object key is None {d}', {})
        if s == d.name or s.startswith(d.name + ":"):
          row,rval,cv = d.get_edit_keys(sheet, row, target, prefix)
          if rval != []:
            return row,rval,cv
          break
    ErrorHandler.fatal(f"Failed to find {target} in get_edit_keys", {})
  # }}} get_edit_keys

  # {{{ _dispatch_s
  @overload
  def _dispatch_s(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, keys:list[str|int|bool|float], method: Literal["getData"]) -> ArrayData.ArrayData|ObjectData|SelectData.SelectData|ValueData.ValueData|XmlData.XmlData: ...
  @overload
  def _dispatch_s(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, keys:list[str|int|bool|float], method: Literal["get"]) -> str|int|float|bool: ...
  @overload
  def _dispatch_s(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, keys:list[str|int|bool|float], method: Literal["edit"]) -> None: ...
  @typechecked
  def _dispatch_s(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, keys:list[str|int|bool|float], method:str) -> str|int|float|bool|None|ArrayData.ArrayData|ObjectData|SelectData.SelectData|ValueData.ValueData|XmlData.XmlData|JSONType:
#    print(f"ObjectData::_dispatch_s({method}) {keys} {self.name}")
    if self.name is None:
      keys = ["", *keys]
    if len(keys) < 1:
      ErrorHandler.fatal(f"Keys too short {keys}", {})
    if keys[0] != str(self.name if self.name is not None else ""):
      ErrorHandler.fatal(f"{keys[0]} != {self.name}", {})
    if len(keys) == 1 and method == "getData":
      return self
    if self.hidden:
      ErrorHandler.fatal("dispatch_s on hidden", {})
    if len(keys) == 1:
      if method == "get":
        return self.to_json_impl()
      ErrorHandler.fatal(f"ObjectData: {method} on {keys}", {})
    for d in self.values:
      if d.name == keys[1]:
        return getattr(d, method)(sheet, keys[1:]) # type: ignore[no-any-return]
    if len(keys) == 2 and method == "edit":
      x = ObjectData(self.name, self.required, self.schema, SpecialTypes.ResponseData(keys[1]))
      self.values = x.values
      self.skip_recover = True
      return None
    raise RuntimeError(f"Invalid _dispatch_s({method}) action {keys} need {[x.name for x in self.values]}")
  # }}} _dispatch_s

  # {{{ null
  @typechecked
  def null(self, k:int|str|None) -> None:
    if self.hidden:
      ErrorHandler.fatal("null on hidden", {})
    if k is not None:
      ErrorHandler.fatal(f"null on unknown {k}", {})
    self.isnull = not self.isnull
  # }}} null

  # {{{ delete
  @typechecked
  def delete(self, k:int|str|None) -> None:
    if k is not None:
      ErrorHandler.fatal(f"delete on unknown {k}", {})
    self.hidden = True
  # }}} delete

  # {{{ add
  @typechecked
  def add(self, k:int|str|None) -> None:
    if k is not None:
      # This is add optionalParameter:
      self.values.append(SelectData.SelectData(castJstr(k), False, copy.deepcopy(SchemaHelper.anythingSelect), SpecialTypes.ResponseData(valtype="UseDefault")))
    else:
      self.hidden = False
  # }}} add

  # {{{ copy
  @typechecked
  def copy(self, k:int|str|None, src:JSONType|None) -> None:
#    print(f"ObjectData::copy {src}")
    if src is None:
      self.hidden = True
      return
    if k is not None:
      ErrorHandler.fatal(f"copy on unknown {k}", {})
    n = ObjectData(self.name, self.required, self.schema, SpecialTypes.ResponseData(src))
    self.values = n.values
    self.hidden = False
  # }}} copy

  # {{{ getData
  @typechecked
  def getData(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, keys:list[str|int|bool|float]) -> DataReference:
#    return DataReference(self._dispatch_s(sheet, keys, "getData"))
#    print(f"ObjectData::_dispatch_s({method}) {keys} {self.name}")
    if self.name is None:
      keys = ["", *keys]
    if len(keys) < 1:
      ErrorHandler.fatal(f"Keys too short {keys}", {})
    if keys[0] != str(self.name if self.name is not None else ""):
      ErrorHandler.fatal(f"{keys[0]} != {self.name}", {})
    if len(keys) == 1:
      return DataReference(self)
    if self.hidden:
      ErrorHandler.fatal("dispatch_s on hidden", {})
    for d in self.values:
      if d.name == keys[1]:
        return d.getData(sheet, keys[1:])
    if len(keys)==2:
      return DataReference(self, castJstr(keys[1]))
    raise RuntimeError(f"Invalid ObjectData.getData action {keys} need {[x.name for x in self.values]}")
  # }}} getData

  # {{{ get
  @typechecked
  def get(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, keys:list[str|int|bool|float]) -> str|int|float|bool:
    return self._dispatch_s(sheet, keys, "get")
  # }}} get

  # {{{ edit
  @typechecked
  def edit(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, k:int|str|None, val:str|int|bool|float) -> None:
#    print(f"ObjectData::_dispatch_s({method}) {keys} {self.name}")
    if self.hidden:
      ErrorHandler.fatal("dispatch_s on hidden", {})
    if k is not None:
      ErrorHandler.fatal(f"edit on unknown {k}", {})
    x = ObjectData(self.name, self.required, self.schema, SpecialTypes.ResponseData(val))
    self.values = x.values
    self.skip_recover = True
  # }}} edit

# }}} class ObjectData

# vim: set sw=2 sts=2 ts=2 expandtab:
