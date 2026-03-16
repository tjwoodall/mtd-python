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

from typing import overload, Literal

import json

from typeguard import typechecked

from . import SheetData
from . import ArrayData
from . import SelectData
from . import ObjectData
from . import XmlData
from .DataProtocols import DataProtocol, DataReference

from .JSONTypes import JSONType, JSONDict, castJstr, castJint, castJfloat, castJbool
from . import SchemaHelper
from . import LibreOfficeHelper
from . import ButtonAdd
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
    self.isnullable = "nullable" in schema and schema["nullable"] == True
    self.isnull = False
    self.row = -1
    self.skip_recover = False

    if self.allowed_values is None and self.type == "boolean":
      self.allowed_values = [ True, False ]

    suffix = f"/{name}" if name is not None and name != '_value' else '/'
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
        print(f"{self.name} {self.value}")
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
  def render(self, si:SheetData.SheetData, sheet:LibreOfficeHelper.LibreOfficeODSSheet, row:int, disableValidation:bool, prefix:str) -> int:
#    print(f"render ValueData on row {row+1} name '{self.name}' prefix '{prefix}'")
    prefix = self.calcPrefix(prefix, self.name)
    self.row = row
    LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.DESC_COL, row, LibreOfficeHelper.CellData(self.description))
    if self.hidden:
      si.button_controls.append(ButtonAdd.ButtonAdd(sheet, f"ADD:{prefix}", f"VADD {self.name}", LibreOfficeHelper.BUTTON1_COL, row))
      return row+1

    if not self.required:
      si.button_controls.append(ButtonAdd.ButtonAdd(sheet, f"DELETE:{prefix}", f"VDELETE {self.name}", LibreOfficeHelper.BUTTON1_COL, row))

    if self.isnullable:
      si.button_controls.append(ButtonAdd.ButtonAdd(sheet, f"NULL:{prefix}", f"VNULL {'clear' if self.isnull else 'set'}", LibreOfficeHelper.BUTTON2_COL, row))

    LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.NAME_COL, row, LibreOfficeHelper.CellData(self.name))

    if self.isnull:
      LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.VAL_COL, row, LibreOfficeHelper.CellData(None), True)
      LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.NULL_COL, row, LibreOfficeHelper.CellData("N"), True)
      return row+1

    else:
      if self.allowed_values is not None and len(self.allowed_values) > 1:
        cell = sheet.getCellByPosition(LibreOfficeHelper.VAL_COL, row)
        LibreOfficeHelper.set_dropdown_from_list(cell, [str(x) for x in self.allowed_values])

      LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.VAL_COL, row, self.value, self.allowed_values is not None and len(self.allowed_values)==1)
      LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.NULL_COL, row, LibreOfficeHelper.CellData(None), True)

    if self.allowed_values is None:
      si.button_controls.append(ButtonAdd.ButtonAdd(sheet, f"EDIT:{prefix}:<{self.type}>", f"VEDIT {self.name}", LibreOfficeHelper.BUTTON2_COL, row))
#    elif len(self.allowed_values)>1:
    else:
      si.button_controls.append(ButtonAdd.ButtonAdd(sheet, f"EDIT:{prefix}:{self.allowed_values}", f"VEDIT {self.name}", LibreOfficeHelper.BUTTON2_COL, row))

    return row+1
  # }}} render

  # {{{ recover
  @typechecked
  def recover(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, row:int) -> int:
#    print(f"recover ValueData name '{self.name}' {self.type} from {row+1} to {row+2}")
    cell = sheet.getCellByPosition(LibreOfficeHelper.NAME_COL, row)
    self.row = row
    if self.skip_recover:
      self.skip_recover = False
      return row+1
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
  def to_json(self) -> tuple[bool,JSONDict|str|int|float|bool|None]:
    if self.hidden:
      return (False, None)
    if not self.isnull:
      value = self.value.to_value()
    else:
      value = None
    if self.name and self.name != "_value":
      return (True, { self.name: value })
    return (True, value)
  # }}} to_json

  # {{{ get_edit_keys
  @typechecked
  def get_edit_keys(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, row:int, target:int, prefix:str) -> tuple[int,list[str|list[str]],LibreOfficeHelper.CellData]:
#    print(f"get_edit_keys ValueData on row {row+1} name '{self.name}' prefix '{prefix}'")
    prefix = self.calcPrefix(prefix, self.name)
    if target != row or self.hidden:
      return row+1,[],LibreOfficeHelper.CellData(None)
    cell = sheet.getCellByPosition(LibreOfficeHelper.NAME_COL, row)
    if LibreOfficeHelper.CellData.from_cell(cell, "string") != LibreOfficeHelper.CellData(self.name):
      ErrorHandler.fatal(f"Recovering {LibreOfficeHelper.CellData.from_cell(cell, 'string')} but we are {LibreOfficeHelper.CellData(self.name)}", {})
    cell = sheet.getCellByPosition(LibreOfficeHelper.VAL_COL, row)
    value = LibreOfficeHelper.CellData.from_cell(cell, str(self.type))
    l = self.splitPrefix(prefix)
    return row+1,l,value
  # }}} get_edit_keys

  # {{{ null
  @typechecked
  def null(self, k:int|str|None) -> None:
    if self.hidden:
      ErrorHandler.fatal("null on hidden", {})
    self.isnull = not self.isnull
#    self.skip_recover = True
  # }}} null

  # {{{ delete
  @typechecked
  def delete(self, k:int|str|None) -> None:
    self.hidden = True
  # }}} delete

  # {{{ add
  @typechecked
  def add(self, k:int|str|None) -> None:
    self.hidden = False
  # }}} add

  # {{{ copy
  @typechecked
  def copy(self, k:int|str|None, src:JSONType|None) -> None:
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
  def getData(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, keys:list[str|int|bool|float]) -> DataReference:
#    print(f"ValueData::getData {keys} row={self.row}")
    if self.name is None:
      keys = ["", *keys]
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
  def get(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, keys:list[str|int|bool|float]) -> str|int|float|bool|None:
#    print(f"ValueData::get {keys} row={self.row}")
    if self.name is None:
      keys = ["", *keys]
    if len(keys) == 1:
      if keys[0] != str(self.name if self.name is not None else ""):
        ErrorHandler.fatal(f"{keys[0]} != {self.name}", {})
      if self.hidden:
        ErrorHandler.fatal("get on hidden", {})
      cell = sheet.getCellByPosition(LibreOfficeHelper.VAL_COL, self.row)
      return LibreOfficeHelper.CellData.from_cell(cell, str(self.type)).to_value()
    ErrorHandler.fatal(f"get called on ValueData with keys {keys}", {})
  # }}} get

  # {{{ edit
  @typechecked
  def edit(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, k:int|str|None, val:str|int|bool|float) -> None:
#    print(f"ValueData::edit {sheet.Name if sheet is not None else 'NONE'}{keys} row={self.row}")
    if self.hidden:
      ErrorHandler.fatal("edit on hidden", {})
    if self.type == "string":
      svalue:str|int|float|bool = castJstr(val)
    elif self.type == "integer":
      svalue = castJint(int(val))
    elif self.type == "number":
      svalue = castJfloat(float(val))
    elif self.type == "boolean":
      svalue = castJbool(bool(val))
    else:
      ErrorHandler.fatal(f"Unhandled type {self.type}", {})
    value = LibreOfficeHelper.CellData(svalue)
    if self.allowed_values and svalue not in self.allowed_values:
      GlobalVars.GlobalVars.warnings.append(f"ValueData: setting {svalue} but expected one from {self.allowed_values}")
    LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.VAL_COL, self.row, value, self.allowed_values is not None and len(self.allowed_values)==1)
  # }}} edit

# }}} class ValueData

# vim: set sw=2 sts=2 ts=2 expandtab:
