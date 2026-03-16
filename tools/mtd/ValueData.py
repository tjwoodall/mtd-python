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

import json
from collections.abc import Sequence
from typeguard import typechecked

from .DataProtocols import DataProtocol, DataReference

from .JSONTypes import JSONType, JSONDict, castJstr, castJint, castJfloat, castJbool
from . import SchemaHelper
from . import LibreOfficeHelper
from .ButtonAdd import ButtonControls
from . import ErrorHandler
from . import SpecialTypes
from . import GlobalVars

# {{{ ValueData
class ValueData(DataProtocol):
  # {{{ __init__
  @typechecked
  def __init__(self, name:str|None, required:bool, schema_:JSONDict|None, response:SpecialTypes.ResponseData):
#    print(f"ValueData name={name} required={required} response={response} schema={json.dumps(schema_)}")
    if schema_ is not None:
      schema:JSONDict = schema_
    else:
      schema = {"type":response.valtype}

    self.schema = schema
    self.name = name
    self.required = required
    self.allowed_values = schema['enum'] if 'enum' in schema else None
    self.description = SchemaHelper.desc(schema)
    t = SchemaHelper.get_type(schema)
    if t is None:
      ErrorHandler.fatal(f"Can't get type for ValueData", {})
    self.type = t
    self.hidden = False
    self.isnullable = "nullable" in schema and schema["nullable"] is True
    self.isnull = False
    self.row = -1

    if self.allowed_values is None and self.type == "boolean":
      self.allowed_values = [ True, False ]

    suffix = f"/{name}" if name is not None else '/'
    if self.type == "string":
      self.title = f"str{suffix}"
    elif self.type == "integer":
      self.title = f"int{suffix}"
    elif self.type == "number":
      self.title = f"float{suffix}"
    elif self.type == "boolean":
      self.title = f"bool{suffix}"
    elif self.type == "null":
      self.title = f"null{suffix}"
    else:
      ErrorHandler.fatal(f"Unhandled type {self.type}", {})

    self.set_default()

    if response.valtype not in {"MissingData", "UseDefault"}:
      if not response.compatibleType(self.type, self.isnullable):
        raise SpecialTypes.SchemaValidationError(f"type mismatch in ValueData: got {response} but need {self.schema}")

      if response.valtype == "null":
        self.isnull = True
        self.set_default()
        return

      if self.type == "string":
        self.value = LibreOfficeHelper.CellData(response.getstr())
      if self.type == "integer":
        self.value = LibreOfficeHelper.CellData(response.getint())
      if self.type == "number":
        self.value = LibreOfficeHelper.CellData(response.getfloat())
      if self.type == "boolean":
        self.value = LibreOfficeHelper.CellData(response.getbool())
      if self.type == "null":
        self.value = LibreOfficeHelper.CellData("WEIRD")
        self.isnull = True

      if self.isnullable and self.isnull:
        return

      if self.allowed_values is None or self.value.to_value() in self.allowed_values:
        return

      raise SpecialTypes.SchemaValidationError(f"Value mismatch: got {response} but need one from {self.allowed_values}")

    if response.valtype == "MissingData":
      if self.required:
        raise SpecialTypes.SchemaValidationError(f"Missing ValueData value '{self.name}' - need required value '{self.schema}'")
      self.hidden = True
  # }}} __init__

  # {{{ set_default
  @typechecked
  def set_default(self) -> None:
    if 'example' in self.schema:
      self.value = LibreOfficeHelper.CellData(self.schema['example'])
    elif self.allowed_values is not None:
      self.value = LibreOfficeHelper.CellData(self.allowed_values[0])
    elif self.type == "string":
      self.value = LibreOfficeHelper.CellData("string")
    elif self.type == "integer":
      self.value = LibreOfficeHelper.CellData(0)
    elif self.type == "number":
      self.value = LibreOfficeHelper.CellData(0.0)
    elif self.type == "boolean":
      self.value = LibreOfficeHelper.CellData(False)
    elif self.type == "null":
      self.value = LibreOfficeHelper.CellData(None)
      self.isnull = True
    else:
      ErrorHandler.fatal(f"Don't want {self.type}", {})
  # }}} set default

  # {{{ __repr__
  @typechecked
  def __repr__(self) -> str:
    return f"ValueData: name={self.name} value={self.value} type={self.type}"
  # }}} __repr__

  # {{{ render
  @typechecked
  def render(self, button_controls:ButtonControls, sheet:LibreOfficeHelper.LibreOfficeODSSheet, row:int, disableValidation:bool, prefix:str) -> int:
#    print(f"render ValueData on row {row+1} name '{self.name}' prefix '{prefix}'")
    prefix = self.calcPrefix(prefix, self.name)
    self.row = row
    LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.DESC_COL, row, LibreOfficeHelper.CellData(self.description))
    if self.hidden:
      button_controls.append(f"ADD:{prefix}", f"VADD {self.name}", LibreOfficeHelper.BUTTON1_COL, row)
      return row+1

    if not self.required:
      button_controls.append(f"DELETE:{prefix}", f"VDELETE {self.name}", LibreOfficeHelper.BUTTON1_COL, row)

    if self.isnullable:
      button_controls.append(f"NULL:{prefix}", f"VNULL {'clear' if self.isnull else 'set'}", LibreOfficeHelper.BUTTON2_COL, row)

    LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.NAME_COL, row, LibreOfficeHelper.CellData(self.name))

    if self.isnull:
      LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.VAL_COL, row, LibreOfficeHelper.CellData(None), True)
      LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.NULL_COL, row, LibreOfficeHelper.CellData("N"), True)
      return row+1

    if self.allowed_values is not None and len(self.allowed_values) > 1:
      cell = sheet.getCellByPosition(LibreOfficeHelper.VAL_COL, row)
      def selx(x:bool|str) -> str:
        if x is True:
          return "TRUE"
        if x is False:
          return "FALSE"
        return str(x)

      LibreOfficeHelper.set_dropdown_from_list(cell, [selx(x) for x in self.allowed_values])

    LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.VAL_COL, row, self.value, self.allowed_values is not None and len(self.allowed_values)==1)
    LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.NULL_COL, row, LibreOfficeHelper.CellData(None), True)

    if self.allowed_values is None:
      button_controls.append(f"EDIT:{prefix}:<{self.type}>", f"VEDIT {self.name}", LibreOfficeHelper.BUTTON2_COL, row)
#    elif len(self.allowed_values)>1:
    else:
      button_controls.append(f"EDIT:{prefix}:{self.allowed_values}", f"VEDIT {self.name}", LibreOfficeHelper.BUTTON2_COL, row)

    return row+1
  # }}} render

  # {{{ recover
  @typechecked
  def recover(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, row:int) -> int:
#    print(f"recover ValueData name '{self.name}' {self.type} from {row+1} to {row+2}")
    self.row = row
    cell = sheet.getCellByPosition(LibreOfficeHelper.NAME_COL, row)
    self.row = row
    if LibreOfficeHelper.CellData.from_cell(cell, "string") == LibreOfficeHelper.CellData(f""):
      self.hidden = True
      return row+1
    if LibreOfficeHelper.CellData.from_cell(cell, "string") != LibreOfficeHelper.CellData(self.name):
      raise SpecialTypes.SchemaValidationError(f"Recovering {LibreOfficeHelper.CellData.from_cell(cell, 'string')} but we are {LibreOfficeHelper.CellData(self.name)} on row{row+1}")

    self.hidden = False
    if self.isnullable and LibreOfficeHelper.CellData.from_cell(sheet.getCellByPosition(LibreOfficeHelper.NULL_COL, row), "string") == LibreOfficeHelper.CellData("N"):
      self.isnull = True
    else:
      cell = sheet.getCellByPosition(LibreOfficeHelper.VAL_COL, row)
      self.value = LibreOfficeHelper.CellData.from_cell(cell, str(self.type))

    return row + 1
  # }}} recover

  # {{{ to_json
  @typechecked
  def to_json(self, k:str|int|None) -> tuple[bool,JSONType]:
#    print(f"ValueData::to_json {k} {self.name}")
    if self.hidden:
      return (False, None)
    if not self.isnull:
      value = self.value.to_value()
    else:
      value = None
    if self.name:
      return (True, { self.name: value })
    return (True, value)
  # }}} to_json

  # {{{ get_edit_keys
  @typechecked
  def get_edit_keys(self, target:int, prefix:str) -> tuple[int,list[str],LibreOfficeHelper.CellData]:
#    print(f"get_edit_keys ValueData on row {row+1} name '{self.name}' prefix '{prefix}'")
    prefix = self.calcPrefix(prefix, self.name)
    row = self.row
    if target != row or self.hidden:
      return row+1,[],LibreOfficeHelper.CellData(None)
    l = self.splitPrefix(prefix)
    return row+1,l[1],self.value
  # }}} get_edit_keys

  # {{{ null
  @typechecked
  def null(self, k:int|str|None) -> None:
#    print(f"ValueData::null {k}")
    if self.hidden:
      ErrorHandler.fatal("null on hidden", {})
    self.isnull = not self.isnull
  # }}} null

  # {{{ delete
  @typechecked
  def delete(self, k:int|str|None) -> None:
#    print(f"ValueData::delete {k} {self.name}")
    self.hidden = True
  # }}} delete

  # {{{ add
  @typechecked
  def add(self, k:int|str|None) -> None:
#    print(f"ValueData::add {k}")
    self.hidden = False
  # }}} add

  # {{{ copy
  @typechecked
  def copy(self, k:int|str|None, src:JSONType) -> None:
#    print(f"ValueData::copy {src}")
    if src is None:
      self.hidden = True
      return
    n = ValueData(self.name, self.required, self.schema, SpecialTypes.ResponseData(src))
    self.value=n.value
    self.hidden = False
  # }}} copy

  # {{{ getData
  @typechecked
  def getData(self, keys:Sequence[str|int|bool|float]) -> DataReference:
    if self.name is None:
      keys = ["", *keys]
#    print(f"ValueData::getData {keys} {self.name}")
    if len(keys) == 1:
      if keys[0] != str(self.name if self.name is not None else ""):
        ErrorHandler.fatal(f"{keys[0]} != {self.name}", {})
#      if self.hidden:
#        ErrorHandler.fatal("getData on hidden", {})
      return DataReference(self)
    ErrorHandler.fatal(f"getData called on ValueData with keys {keys}", {})
  # }}} getData

  # {{{ get
  @typechecked
  def get(self, k:int|str|None) -> str|int|float|bool|None:
#    print(f"ValueData::get {k} {self.name}")
    if self.hidden:
      ErrorHandler.fatal("get on hidden", {})
    return self.value.to_value()
  # }}} get

  # {{{ edit
  @typechecked
  def edit(self, k:int|str|None, val:str|int|bool|float|None) -> None:
#    print(f"ValueData::edit {k} {val} {self.name}")
    if self.hidden:
      ErrorHandler.fatal("edit on hidden", {})

    if self.isnullable and val is None:
      svalue:str|int|float|bool|None = None
    elif self.type == "string":
      svalue = castJstr(val)
    elif self.type == "integer":
      svalue = castJint(int(str(val)))
    elif self.type == "number":
      svalue = castJfloat(float(str(val)))
    elif self.type == "boolean":
      svalue = castJbool(bool(val))
    else:
      ErrorHandler.fatal(f"Unhandled type {self.type}", {})
    value = LibreOfficeHelper.CellData(svalue)
    if self.allowed_values and svalue not in self.allowed_values:
      GlobalVars.GlobalVars.warnings.append(f"ValueData: setting {svalue} but expected one from {self.allowed_values}")
    self.value = value
  # }}} edit

# }}} class ValueData

# vim: set sw=2 sts=2 ts=2 expandtab:
