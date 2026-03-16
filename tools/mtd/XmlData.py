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

from collections.abc import Sequence

import xmltodict
from typeguard import typechecked

from . import ArrayData # pylint: disable=cyclic-import
from . import SelectData # pylint: disable=cyclic-import
from . import ObjectData # pylint: disable=cyclic-import
from . import ValueData
from .DataProtocols import DataProtocol, DataReference

from .JSONTypes import JSONType, JSONList, JSONDict, castJint, castJstr
from . import SpecialTypes
from . import ErrorHandler
from . import GlobalVars
from .ButtonAdd import ButtonControls
from . import SchemaHelper
from . import LibreOfficeHelper

# {{{ XmlData
class XmlData(DataProtocol):
  # {{{ __init__
  @typechecked
  def __init__(self, name:str|None, required:bool, schema:JSONList, response:SpecialTypes.ResponseData):
    #print(f"XmlData {name} {required} {json.dumps(schema)} {response}")
    self.schema = schema
    self.name = name
    self.required = required
    self.values:list[ArrayData.ArrayData|ObjectData.ObjectData|SelectData.SelectData|ValueData.ValueData] = []
    self.description = "SELECT"
    self.value:str|None = None
    self.hidden = False
    self.row = -1

    if response.valtype == "MissingData":
      if self.required:
        raise SpecialTypes.SchemaValidationError(f"Missing XmlData value '{self.name}' - need required value '{self.schema}'")
      self.hidden = True
      response = SpecialTypes.ResponseData(valtype="UseDefault")

    for idx,v in enumerate(schema):
      saved_warnings = GlobalVars.GlobalVars.warnings
      GlobalVars.GlobalVars.warnings = []
      if isinstance(v, list):
        value:ArrayData.ArrayData|ObjectData.ObjectData|SelectData.SelectData|ValueData.ValueData = SelectData.SelectData(self.name, True, v, response)
      else:
        try:
          if 'properties' in v or ( 'type' in v and v['type'] == "object"):
            value = ObjectData.ObjectData(None, True, v, response)
          elif 'items' in v or ( 'type' in v and v['type'] == "array" ):
            value = ArrayData.ArrayData(None, True, v, response)
          else:
            value = ValueData.ValueData(None, True, v, response)
        except SpecialTypes.SchemaValidationError as e:
          GlobalVars.GlobalVars.warnings = saved_warnings
          GlobalVars.GlobalVars.warnings.append(f"WARNING dropped invalid schema '{SchemaHelper.title(v)}' for {e}")
          continue

      if value.title == '':
        value.title = f"{idx}"
      else:
        value.title = f"{value.title}-{idx}"

      self.values.append(value)
      GlobalVars.GlobalVars.warnings = saved_warnings + GlobalVars.GlobalVars.warnings

    if not self.values:
      if GlobalVars.GlobalVars.warnings:
        ErrorHandler.jd({"warnings":GlobalVars.GlobalVars.warnings})
      ErrorHandler.fatal("No alternatives validate", {})

    self.value = self.values[0].title
    self.title:str = f"select 1 of {len(self.values)}"
  # }}} __init__

  # {{{ __repr__
  @typechecked
  def __repr__(self) -> str:
    r:str = f"XmlData name={self.name} value={self.value}:"
    for k in self.values:
      joinstr = "*" if k.title == self.value else " "
      r += f"\n{joinstr}XmlData {k.title}\n"
      r += "\n".join(joinstr + " " + line for line in f"{k}".splitlines())
    return r
  # }}} __repr__

  # {{{ render
  @typechecked
  def render(self, button_controls:ButtonControls, sheet:LibreOfficeHelper.LibreOfficeODSSheet, row:int, disableValidation:bool, prefix:str) -> int:
#    print(f"render XmlData on row {row+1} name '{self.name}' prefix '{prefix}'")
    prefix = self.calcPrefix(prefix, self.name)
    self.row = row
    LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.DESC_COL, row, LibreOfficeHelper.CellData(self.description))
    if self.hidden:
      button_controls.append(f"ADD:{prefix}", f"SADD {self.name}", LibreOfficeHelper.BUTTON1_COL, row)
      return row+1

    LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.NAME_COL, row, LibreOfficeHelper.CellData(f"{self.name}:<" if self.name is not None else ":<"))
    if not self.required:
      button_controls.append(f"DELETE:{prefix}", f"SDELETE {self.name}", LibreOfficeHelper.BUTTON1_COL, row)
    row += 1

    cell = sheet.getCellByPosition(LibreOfficeHelper.VAL_COL, row)
    LibreOfficeHelper.set_cell_protection(cell, False)
    LibreOfficeHelper.set_dropdown_from_list(cell, [str(x.title) for x in self.values])
    if self.value not in {x.title for x in self.values}:
      self.value = self.values[0].title
    cell.String = self.value
    # We must save the value of the current sheet data for recover

    LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.NAME_COL, row, LibreOfficeHelper.CellData(f"{self.value}"))

    button_controls.append(f"EDIT:{prefix}:{[x.title for x in self.values]}", f"SEDIT {self.name}", LibreOfficeHelper.BUTTON2_COL, row)
    for idx,val in enumerate(self.values):
      if val.title == self.value:
        if idx > 0:
          button_controls.append(f"SELECT:{prefix}:_type:{self.values[idx-1].title}", f"SELECT {self.values[idx-1].title}", LibreOfficeHelper.BUTTON1_COL, row)
        elif idx+1 < len(self.values):
          button_controls.append(f"SELECT:{prefix}:_type:{self.values[idx+1].title}", f"SELECT {self.values[idx+1].title}", LibreOfficeHelper.BUTTON1_COL, row)
        break

    row += 1
    v = [x for x in self.values if x.title == self.value]
    row = v[0].render(button_controls, sheet, row, disableValidation, f"{prefix}")
    LibreOfficeHelper.dump_to_sheet_cell(sheet, LibreOfficeHelper.NAME_COL, row, LibreOfficeHelper.CellData(">"))
    row += 1
    return row

  @staticmethod
  @typechecked
  def get_row_range(sheet:LibreOfficeHelper.LibreOfficeODSSheet, row:int) -> int:
    level = 0
    for r in range(row, row+2000):
      s = sheet.getCellByPosition(LibreOfficeHelper.NAME_COL, r).String
      if s.endswith(':<'): # nested select
        level += 1
      if s == '>':
        level -= 1
        if not level:
          return r+1
    ErrorHandler.fatal(f"Didn't find end of select between {row+1} and {row+2001}", {})
  # }}} render

  # {{{ recover
  @typechecked
  def recover(self, sheet:LibreOfficeHelper.LibreOfficeODSSheet, row:int) -> int:
#    print(f"recover XmlData name '{self.name}' from row {row+1}")
    self.row = row
    cell = sheet.getCellByPosition(LibreOfficeHelper.NAME_COL, row)
    if cell.String == "":
      self.hidden = True
      return row+1
    if cell.String != (f"{self.name}:<" if self.name is not None else ":<"):
      ErrorHandler.fatal(f"Recovering {cell.String} but we are {self.name}:<", {})
    endrow = self.get_row_range(sheet, row)
#    print(f"recover XmlData name '{self.name}' from row {row+1} to {endrow+1}")
    row += 1
    cell0 = sheet.getCellByPosition(LibreOfficeHelper.NAME_COL, row)
    cell1 = sheet.getCellByPosition(LibreOfficeHelper.VAL_COL, row)
    row += 1

    # if we were changed via the spreadsheet we must abort processing
    if cell1.String != cell0.String:
      self.value = cell1.String
      cell0.String = cell1.String
      return endrow

#    print(f"Looking for {cell0.String} in {[x.title for x in self.values]}")
    vl = [x for x in self.values if x.title == cell0.String] + self.values

    # This is one of the most frustrating bits about the HMRC api other than
    # all the bugs. They've overloaded the messages, often on taxYear, but not
    # bothered to add a discriminator. That makes state management far more
    # difficult than it should be and, for example, requires request parsing
    # to remember what tax year the request was made for.
    first_response = None
    for v in vl:
      try:
        lastrow = v.recover(sheet, row)
        if lastrow+1 == endrow and first_response is None:
          first_response = v
      except SpecialTypes.SchemaValidationError:
        pass

      if first_response is not None:
        self.value = first_response.title
        cell0.String = f"{self.value}"
        return endrow

    raise SpecialTypes.SchemaValidationError("Cannot recover on select")
  # }}} recover

  # {{{ to_json
  @typechecked
  def to_json(self, k:str|int|None) -> tuple[bool,JSONType]:
#    print(f"XmlData::to_json {k} {self.name}")
    if self.hidden:
      return (False, None)
#    print(f"Looking for {self.value} in {[x.title for x in self.values]}")
    v = [x for x in self.values if x.title == self.value]
    jsn = v[0].to_json(None)
    if not jsn[0]:
      return (False, None)
    if isinstance(jsn[1], dict):
      if len(jsn[1].keys()) == 1:
        jsn = (True, xmltodict.unparse(jsn[1]))
    if self.name:
      return (True, { self.name: jsn[1] })
    return (True, jsn[1])
  # }}} to_json

  # {{{ get_edit_keys
  @typechecked
  def get_edit_keys(self, target:int, prefix:str) -> tuple[int,list[str],LibreOfficeHelper.CellData]:
#    print(f"get_edit_keys XmlData on row {row+1} name '{self.name}' prefix '{prefix}'")
    prefix = self.calcPrefix(prefix, self.name)
    row = self.row+1
    if self.hidden:
      return row,[],LibreOfficeHelper.CellData(None)

    if target == row:
      l = self.splitPrefix(prefix)
      return row+1,l[1],LibreOfficeHelper.CellData(self.value)

    v = [x for x in self.values if x.title == self.value]
    return v[0].get_edit_keys(target, f"{prefix}")
  # }}} get_edit_keys

  # {{{ null
  @typechecked
  def null(self, k:int|str|None) -> None:
#    print(f"XmlData::null {k}")
    self.values[castJint(k)].null(None)
#    ErrorHandler.fatal("null on XmlData", {})
  # }}} null

  # {{{ delete
  @typechecked
  def delete(self, k:int|str|None) -> None:
#    print(f"XmlData::delete {k} {self.name}")
    self.hidden = True
  # }}} delete

  # {{{ add
  @typechecked
  def add(self, k:int|str|None) -> None:
#    print(f"XmlData::add {k}")
    self.hidden = False
  # }}} add

  # {{{ copy
  @typechecked
  def copy(self, k:int|str|None, src:JSONType) -> None:
#    print(f"XmlData::copy {src}")
    if src is None:
      self.values[castJint(k)].delete(None)
#      self.hidden = True
      return
    n = XmlData(self.name, self.required, self.schema, SpecialTypes.ResponseData(src))
    self.values=n.values
    self.value=n.value
    self.hidden = False
  # }}} copy

  # {{{ getData
  @typechecked
  def getData(self, keys:Sequence[str|int|bool|float]) -> DataReference:
    if self.name is None:
      keys = ["", *keys]
#    print(f"XmlData::getData {keys} {self.name}")
    if len(keys) < 1:
      ErrorHandler.fatal(f"Keys too short {keys}", {})
    if keys[0] != str(self.name if self.name is not None else ""):
      ErrorHandler.fatal(f"{keys[0]} != {self.name}", {})
    v = [itm for itm,x in enumerate(self.values) if x.title == self.value]
    if len(keys) == 1:
      return DataReference(self, v[0])
    if self.hidden:
      ErrorHandler.fatal("XmlData::getData on hidden", {})
    if len(keys) == 2 and keys[1] == "_type":
      return DataReference(self, "_type")
#    print(f"Looking for {self.value} in {[x.title for x in self.values]}")
    return self.values[v[0]].getData(keys[1:])
  # }}} getData

  # {{{ get
  @typechecked
  def get(self, k:int|str|None) -> str|int|float|bool|JSONDict|None:
#    print(f"XmlData::get {k} {self.name}")
    if k is not None:
      if k == "_type":
        return self.value
      return self.values[castJint(k)].get(None)
    ErrorHandler.fatal(f"Can't handle {k} on SelectData", {})
  # }}} get

  # {{{ edit
  @typechecked
  def edit(self, k:int|str|None, val:str|int|bool|float|None) -> None:
#    print(f"XmlData::edit {k} {val} {self.name}")
    if self.hidden:
      ErrorHandler.fatal("XmlData::edit on hidden", {})
    if isinstance(val, str):
      v = [itm for itm,x in enumerate(self.values) if x.title == val]
      if v:
        self.value = val
        return
      GlobalVars.GlobalVars.warnings.append(f"WARNING failed to match '{val}' to any of {[x.title for x in self.values]} assuming this is value for select data")
    xdata = xmltodict.parse(castJstr(val))
    x = XmlData(self.name, self.required, self.schema, SpecialTypes.ResponseData(xdata))
    self.values = x.values
    self.value = x.value
  # }}} edit

# }}} class XmlData

# vim: set sw=2 sts=2 ts=2 expandtab:
