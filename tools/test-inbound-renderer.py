#!/usr/bin/env -S python3 -O

# typechecked is painfully slow! Remove -O to enable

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
import hashlib # pylint: disable=unused-import
import json
import datetime
import argparse
from typing import Any, cast
import xmltodict

from typeguard import typechecked

# MTD imports
from mtd.Endpoint import Endpoint
from mtd.Config import Config
from mtd.AccessHelper import AccessHelper
from mtd.SheetData import SheetData
from mtd.ArrayData import ArrayData
from mtd.DataProtocols import DataProtocol, DataReference
from mtd.SpecialTypes import ResponseData, MissingData, UseDefault
from mtd.GlobalVars import GlobalVars
from mtd.ErrorHandler import jd, fatal
from mtd import SchemaHelper
from mtd import LibreOfficeHelper
from mtd.JSONTypes import JSONType, JSONDict, JSONList, castJDict, castJstr

from mtd.LibreOfficeHelper import MockXScriptContext
XSCRIPTCONTEXT = MockXScriptContext()

GlobalVars.selectButtons = True
GlobalVars.editButtons = False

# The name of the sheet everything else is driven from.
# This must have an on-sheet-changed event manually added in
# Sheet | Sheet-Events | Content changed
#   libreoffice|sheet-changed.py$on_sheet_change
# Everything else should "just work" from that point
MAINSheet = "MAIN"

# Contains the list of NINOS that we support
NINOSheet = "NINOS"

# {{{ GetAPI
class GetAPI:
  API: JSONDict
  @typechecked
  def __call__(self, filename:str="") -> JSONDict:
    if not hasattr(GetAPI, "API"):
      with open(filename, "r", encoding="utf-8") as f:
        GetAPI.API = castJDict(json.load(f))
    return GetAPI.API
# }}} GetAPI

SchemaHelper.getAPI = GetAPI()

# {{{ GetConfig
class GetConfig:
  _config: Config
  @typechecked
  def __call__(self, filename:str="") -> Config:
    if not hasattr(GetConfig, "_config"):
      GetConfig._config = Config(filename)
    return GetConfig._config
# }}} GetConfig

getConfig = GetConfig()

# row is the row that has the api on it.
# {{{ getAPIKeys
@typechecked
def getAPIKeys(sheet:LibreOfficeHelper.LibreOfficeODSSheet) -> JSONDict:
  api = SchemaHelper.getAPI()

  row = 0
  while row < 10:
    cell = sheet.getCellByPosition(LibreOfficeHelper.NAME_COL, row)
    if cell.String == '_api':
      break
    row += 1

  cell = sheet.getCellByPosition(LibreOfficeHelper.NAME_COL, row)
  if cell.String != '_api':
    fatal(f"Didn't find _api on {sheet.Name}", {})

  # _api
  cell = sheet.getCellByPosition(LibreOfficeHelper.VAL_COL, row)
  if cell.String not in api:
    raise RuntimeError(f"Invalid api {cell.String}")
  api_key = cell.String
  api = api[api_key]
  row += 1

  # _major
  cell = sheet.getCellByPosition(LibreOfficeHelper.VAL_COL, row)
  if cell.String not in api:
    raise RuntimeError(f"Invalid major {cell.String}")
  major_key = cell.String
  api = api[major_key]
  row += 1

  # _minor
  cell = sheet.getCellByPosition(LibreOfficeHelper.VAL_COL, row)
  if cell.String not in api:
    raise RuntimeError(f"Invalid minor {cell.String}")
  minor_key = cell.String
  api = api[minor_key]
  row += 1

  servers = []
  for s in api["servers"]:
    if 'description' in s:
      servers.append(s['description'])
    else:
      servers.append("Sandbox" if "test-api" in s['url'] else "Production")

  api = api["paths"]

  # _path
  cell = sheet.getCellByPosition(LibreOfficeHelper.VAL_COL, row)
  if cell.String not in api:
    raise RuntimeError(f"Invalid endpoint {cell.String}")
  ep_key = cell.String
  api = api[ep_key]
  row += 1

  # _action
  cell = sheet.getCellByPosition(LibreOfficeHelper.VAL_COL, row)
  if cell.String not in api:
    raise RuntimeError(f"Invalid action {cell.String}")
  action_key = cell.String
  api = api[action_key]
  row += 1

  data:JSONDict = {
    "_control": {
      "_api": api_key,
      "_major": major_key,
      "_minor": minor_key,
      "_path": ep_key,
      "_action": action_key,
      "_parameters": [],
    }
  }

  cell = sheet.getCellByPosition(LibreOfficeHelper.NAME_COL, row)
  if cell.String == "_response":
    # _response
    api = api['responses']
    cell = sheet.getCellByPosition(LibreOfficeHelper.VAL_COL, row)
    if cell.String not in api:
      raise RuntimeError(f"Invalid response {cell.String}")
    data['_control']['_response'] = cell.String
    row += 1

    cell = sheet.getCellByPosition(LibreOfficeHelper.VAL_COL, row)
    data['_control']['_output'] = cell.String
    row += 1
  else:
    # _server
    cell = sheet.getCellByPosition(LibreOfficeHelper.VAL_COL, row)
    if cell.String not in servers:
      raise RuntimeError(f"Invalid server {cell.String}")
    data['_control']['_server'] = cell.String
    row += 1

#    # _arn_default!?
#    cell = sheet.getCellByPosition(LibreOfficeHelper.VAL_COL, row)
#    arn_default = ""
#    if cell.String != "":
#      arn_default = cell.String
#    data['_control']['_arn_default'] = arn_default
#    row += 1

  return data
# }}} getAPIKeys

# {{{ add_control_to_sheet
@typechecked
def add_control_to_sheet(sheet:LibreOfficeHelper.LibreOfficeODSSheet, name:str, label:str, col:int, row:int) -> None:
  sheet.buttons.append((name, label, col, row))
# }}} add_control_to_sheet

LibreOfficeHelper.add_control_to_sheet = add_control_to_sheet

# This is the outbound sheet callback.
# {{{ sheet_changed_callback
@typechecked
def sheet_changed_callback(event:Any) -> None:
#  print(f"Column is {event.CellAddress.Column}")
#  print(f"Row is {event.CellAddress.Row}")

  doc = XSCRIPTCONTEXT.getDocument()
  sheet = doc.CurrentController.ActiveSheet

  if sheet.Name not in GlobalVars.sheet_info:
    data = getAPIKeys(sheet)
    if '_response' in data['_control']:
      si = SchemaHelper.getInboundSchemas(data, ResponseData(valtype="UseDefault"), ResponseData(valtype="UseDefault"))
    else:
      si = SchemaHelper.getOutboundSchemas(data, ResponseData(valtype="UseDefault"), ResponseData(valtype="UseDefault"))
    GlobalVars.sheet_info[sheet.Name] = si
    si.recover(sheet)
  else:
    si = GlobalVars.sheet_info[sheet.Name]

  @typechecked
  def swap_quotes(s:str) -> str:
    return s.replace("'", "__SINGLE__").replace('"', "'").replace("__SINGLE__", '"')

  if not isinstance(event, EventDuck):
    cell = sheet.getCellByPosition(event.CellAddress.Column, event.CellAddress.Row)
    doc.CurrentController.ActiveSheet = sheet
    doc.CurrentController.select(cell)
    editkeys = si.get_edit_keys(event.CellAddress.Row)
    btn = ["EDIT", [sheet.Name] + editkeys[0], editkeys[1]]
    if not GlobalVars.SILENT:
      print(f'Sheet "{sheet.Name}": Press ' + swap_quotes(f'{btn}'))
    dst = si.getData(editkeys[0])
    dst.edit(editkeys[1])

  sheet.buttons = []
  si.render(sheet)
# }}} sheet_changed_callback

# {{{ class EventDuck
class EventDuck:
  @typechecked
  def __init__(self) -> None:
    self._store:dict[str,Any] = {}

  @typechecked
  def __getattr__(self, name:str) -> Any:
    if name in self._store:
      return self._store[name]
    value = EventDuck()
    self._store[name] = value
    return value

  @typechecked
  def __setattr__(self, name:str, value:Any) -> None:
    if name == "_store":
      super().__setattr__(name, value)
    else:
      self._store[name] = value

  @typechecked
  def __repr__(self) -> str:
    return f"Duck({self._store})"
# }}} class EventDuck

# {{{ rcmp - helper to find differences in two json objects
def rcmp(v1:JSONType, v2:JSONType, path:str="") -> bool:
  if v1 == v2:
    return True
  if isinstance(v1,dict) and isinstance(v2, dict):
    if sorted(list(v1.keys())) != sorted(list(v2.keys())):
      print(f"Different keys on {path}")
      jd(v1)
      jd(v2)
      return False
    for k in v1:
      if not rcmp(v1[k], v2[k], f"{path}:{k}"):
        return False
    fatal("Expected to find a mismatch", {})
  print(f"Different values on {path}")
  jd(v1)
  jd(v2)
  return False
# }}} rcmp

# Process one response
# {{{ process_one_response
@typechecked
def process_one_response(evt:JSONDict) -> None:
  @typechecked
  def assert_and_dump_(sheet:LibreOfficeHelper.MockODSSheet, v1:JSONType, v2:JSONType|MissingData|UseDefault, fail:bool = True) -> None:
    if isinstance(v2, (MissingData, UseDefault)):
      return
    compare:bool = v1 == v2
    if compare != fail:
      sheet.dumpAsText()
      print(f"Should compare equal: want {fail} but got {compare}")
      jd(v1)
      jd(v2)
      rcmp(v1, v2)
      raise RuntimeError("Stopping")

  @typechecked
  def assert_and_dump(sheet:LibreOfficeHelper.MockODSSheet, v1:JSONType, si:SheetData, fail:bool = True) -> None:
    assert_and_dump_(sheet, v1, si.to_json(), fail)

  if '_data' in evt:
    if evt['_data'] is None:
      response = ResponseData()
    else:
      response = ResponseData(evt['_data'])
  else:
    response = ResponseData(valtype="UseDefault")

  if '_header' in evt:
    if evt['_header'] is None:
      header = ResponseData()
    else:
      header = ResponseData(evt['_header'])
  else:
    header = ResponseData(valtype="UseDefault")

  # Reset
  doc = XSCRIPTCONTEXT.getDocument()
  doc.Sheets = LibreOfficeHelper.MockSheets()
  sheets = doc.Sheets

  evt.pop('_data', None)
  evt.pop('_header', None)
  jd(evt)
  GlobalVars.warnings = []

  si = SchemaHelper.getInboundSchemas(evt, response, header)
  if GlobalVars.warnings:
    print("Warnings while importing:")
    jd({"warnings":GlobalVars.warnings})
  GlobalVars.warnings = []

  GlobalVars.sheet_info["TEST"] = si
  sheets.insertNewByName("TEST", len(sheets))
  sheet = sheets.getByName("TEST")
  doc.CurrentController.ActiveSheet = sheet
  sheet.buttons = []
  si.render(sheet)
  print("Initial Sheet:")
  sheet.dumpAsText()

  jbefore = si.to_json()
  if response.valtype != "UseDefault":
    b4 = jbefore['_data']
    if b4 is not None:
      if set(b4.keys()) == {"json"}:
        b4 = b4['json']
      elif set(b4.keys()) == {"ndjson"}:
        b4 = b4['ndjson']
      elif set(b4.keys()) == {"xml"}:
        b4 = xmltodict.parse(b4['xml'])
      else:
        raise RuntimeError("Unknown output type")

    assert_and_dump_(sheet, b4, response.get())

  @typechecked
  def check_render_and_restore(si:SheetData) -> None:
    # confirm that render does not change anything
    jbefore = si.to_json()
    sheet = LibreOfficeHelper.MockODSSheet("")
    sheet.buttons = []
    si.render(sheet)
    assert_and_dump(sheet, jbefore, si)

    # confirm that recover gets the same value
    si.recover(sheet)
    if GlobalVars.warnings:
      jd({"warnings":GlobalVars.warnings})
    GlobalVars.warnings = []
    assert_and_dump(sheet, jbefore, si)

    # Confirm recover onto a default initialised SheetData gets the same structure
    sx = SchemaHelper.getInboundSchemas(evt, ResponseData(valtype="UseDefault"), ResponseData(valtype="UseDefault"))
    sx.recover(sheet)
    if GlobalVars.warnings:
      jd({"warnings":GlobalVars.warnings})
    GlobalVars.warnings = []
    assert_and_dump(sheet, jbefore, sx)

  def compatible_sheet_and_data(si:SheetData, sheet:LibreOfficeHelper.MockODSSheet) -> None:
    sx = SchemaHelper.getInboundSchemas(evt, ResponseData(valtype="UseDefault"), ResponseData(valtype="UseDefault"))
    sx.recover(sheet)
    if GlobalVars.warnings:
      jd({"warnings":GlobalVars.warnings})
    GlobalVars.warnings = []
    jbefore = si.to_json()
    assert_and_dump(sheet, jbefore, sx)

  check_render_and_restore(si)
  compatible_sheet_and_data(GlobalVars.sheet_info["TEST"], sheets.getByName("TEST"))

  button_count = len(sheet.buttons)
  allbuttons = sheet.buttons[:]
  for button in allbuttons:
    btn_action = DataProtocol.splitPrefix(button[0])
    if btn_action[0] in {"SUBMIT",}:
      continue
    if btn_action[0] == "DELETE":
      try:
        int(btn_action[1][-1])
        # It's not possible to revert a delete of an array item, we test this via a revert of an add of an array item
        continue
      except ValueError:
        pass
    print(f"Press {[btn_action[0], btn_action[1]] + ([] if btn_action[2] == '' else [btn_action[2]])}")
    if btn_action[0] == "SELECT":
      # Save the value previous value
      si2 = GlobalVars.sheet_info[castJstr(btn_action[1][0])]
      data = si2.getData(btn_action[1][1:-1])
      src = castJstr(data.get())

      btn_action = ("EDIT", btn_action[1][:-1], btn_action[1][-1])
      revert_action = ("EDIT", btn_action[1][:-1], src)
    else:
      invert = {
                "ADD":    "DELETE",
                "DELETE": "ADD",
                "NULL":   "NULL",
                }
      revert_action = (invert[btn_action[0]], btn_action[1], btn_action[2])

    si = GlobalVars.sheet_info["TEST"]
    doc.CurrentController.ActiveSheet = sheets.getByName("TEST")
    event = EventDuck()
    nx = ""
    for y in btn_action:
      if y == "":
        continue
      if isinstance(y, list):
        nx= f"{nx}:{':'.join([str(x).replace(':','\\:') for x in y])}"
      else:
        nx = f"{nx}:{str(y).replace(':','\\:')}"
    event.Source.Model.Name = nx[1:] #':'.join([str(x).replace(':','\\:') for x in btn_action])
    event.CellAddress.Column = 1
    event.CellAddress.Row = -1
    cmd_test_click(event)
    check_render_and_restore(si)
    compatible_sheet_and_data(GlobalVars.sheet_info["TEST"], sheets.getByName("TEST"))

    # this only guarantees to hold for add/delete, select can change the sheet without changing the output
    if btn_action[0] in {"ADD", "DELETE", "NULL", }:
      assert_and_dump(sheet, jbefore, si, False)

    print(f"Press {[revert_action[0], revert_action[1]] + ([] if revert_action[2] == '' else [revert_action[2]])} REVERT")
    event = EventDuck()
    nx = ""
    for y in revert_action:
      if y == "":
        continue
      if isinstance(y, list):
        nx= f"{nx}:{':'.join([str(x).replace(':','\\:') for x in y])}"
      else:
        nx = f"{nx}:{str(y).replace(':','\\:')}"
    event.Source.Model.Name = nx[1:] #':'.join([str(x).replace(':','\\:') for x in revert_action])
    event.CellAddress.Column = 1
    event.CellAddress.Row = -1
    cmd_test_click(event)
    check_render_and_restore(si)
    compatible_sheet_and_data(GlobalVars.sheet_info["TEST"], sheets.getByName("TEST"))

    # this only guarantees to hold for add/delete, select can change the sheet without changing the output
    if btn_action[0] in {"ADD", "DELETE", "NULL", }:
      assert_and_dump(sheet, jbefore, si, True)

  print(f"There were {button_count} buttons")
  print()
# }}} process_one_response

# Iterate through the responses on the action
# {{{ process_responses
@typechecked
def process_responses(responses:JSONDict, evt:JSONDict) -> None:
  count = 0
  for response_key in responses:
    if True:  # pylint: disable=using-constant-test
      evt["_control"].update({'_response': response_key})
      data = responses[response_key]
      if 'content' not in data:
        continue
      body = data['content']
      if body == {}:
        continue
      if 'application/json' in body:
        evt['_control']['_output'] = "json"
        data = body['application/json']
        schema = data['schema']
      elif 'application/xml' in body:
        evt['_control']['_output'] = "xml"
        data = body['application/xml']
        schema = { "anyOf": copy.deepcopy(SchemaHelper.anythingSelect) } # Not actually used
      elif 'application/x-ndjson' in body:
        evt['_control']['_output'] = "ndjson"
        data = body['application/x-ndjson']
        schema = data['schema']
      else:
        fatal(f"Unhandled {body.keys()}", {})

      done_one = False
      if 'examples' in schema:
        fatal("Found examples in schema", {})

      def updateEvtExample(evt:JSONDict, example:JSONType) -> None:
        if evt['_control']['_output'] == "xml":
          evt.update({'_data': xmltodict.parse(castJstr(example))})
        else:
          evt.update({'_data': example})

      if 'example' in schema:
        updateEvtExample(evt, schema['example'])
        if GlobalVars.in_partition(count):
          process_one_response(dict(evt))
        count += 1
        done_one = True

      if 'example' in data:
        updateEvtExample(evt, data['example'])
        if GlobalVars.in_partition(count):
          process_one_response(dict(evt))
        count += 1
        done_one = True

      if 'examples' in data:
        for v in data['examples'].values():
          updateEvtExample(evt, v['value'])
          if GlobalVars.in_partition(count):
            process_one_response(dict(evt))
          count += 1
          done_one = True

      if not done_one:
        evt.pop('_data', None)
        if GlobalVars.in_partition(count):
          process_one_response(dict(evt))
        count += 1

# }}} process_responses

# Iterate through every action on the endpoint
# {{{ process_action
@typechecked
def process_action(action:JSONDict, evt:JSONDict) -> None:
  for action_key in action:
    if "responses" in action[action_key]:
      evt["_control"].update({'_action': action_key})
      process_responses(action[action_key]["responses"], dict(evt))
# }}} process_action

# Iterate through every endpoint
# {{{ process_endpoints
@typechecked
def process_endpoints(endpoints:JSONDict, evt:JSONDict) -> None:
  for ep_key in endpoints:
    evt["_control"].update({'_path': ep_key})
    process_action(endpoints[ep_key], dict(evt))
# }}} process_endpoints

# Get the endpoints for every minor version
# {{{ process_minor
@typechecked
def process_minor(minor:JSONDict, evt:JSONDict) -> None:
  for minor_key in minor:
    if "paths" in minor[minor_key]:
      evt["_control"].update({'_minor': minor_key})
      process_endpoints(minor[minor_key]["paths"], dict(evt))
# }}} process_minor

# Iterate through every major version in the API
# {{{ process_major
@typechecked
def process_major(major:JSONDict, evt:JSONDict) -> None:
  for major_key in major:
    evt["_control"].update({'_major': major_key})
    process_minor(major[major_key], dict(evt))
# }}} process_major

# Iterate through every API
# {{{ process
@typechecked
def process(obj:JSONDict) -> None:
  evt:JSONDict = { "_control": {} }
  for api_key in obj:
    evt["_control"].update({'_api': api_key})
    process_major(obj[api_key], dict(evt))
# }}} process

# {{{ cmd_test_click
@typechecked
def cmd_test_click(event:Any) -> None:
  cmd_test_click_impl(event, None)
# }}} cmd_test_click

# {{{ cmd_test_click_impl
@typechecked
def cmd_test_click_impl(event:Any, keys_:JSONList|None) -> bool:
  if keys_ is not None:
    keys = keys_
  else:
    keys = list(DataProtocol.splitPrefix(event.Source.Model.Name))

  doc = XSCRIPTCONTEXT.getDocument()
  sheet = doc.CurrentController.ActiveSheet

  @typechecked
  def swap_quotes(s:str) -> str:
    return s.replace("'", "__SINGLE__").replace('"', "'").replace("__SINGLE__", '"')

  if not isinstance(event, EventDuck):
    print(f'Sheet "{sheet.Name}": Press ' + swap_quotes(f'{keys}'))

  if sheet.Name not in GlobalVars.sheet_info:
    # This happens if libreoffice is restarted and someone clicks on a button on an existing saved sheet.
    if sheet.Name == MAINSheet:
      recover_main_sheet()
    else:
      data = getAPIKeys(sheet)
      if '_response' in data['_control']:
        si = SchemaHelper.getInboundSchemas(data, ResponseData(valtype="UseDefault"), ResponseData(valtype="UseDefault"))
      else:
        si = SchemaHelper.getOutboundSchemas(data, ResponseData(valtype="UseDefault"), ResponseData(valtype="UseDefault"))
      GlobalVars.sheet_info[sheet.Name] = si
      si.recover(sheet)

  si = GlobalVars.sheet_info[sheet.Name]

  if keys[0] in ("EDIT", "DELETE", "ADD", "COPY", "NULL", ):
    if len(keys) < 2:
      fatal("Bad {keys} need at least 2 items", {})

    if keys[0] == "COPY":
      if len(keys) < 3:
        fatal(f"Bad {keys} need at least 3 items", {})
      if not isinstance(keys[1], list) or not isinstance(keys[2], list):
        fatal(f"Bad {keys} need list", {})
      si2 = GlobalVars.sheet_info[castJstr(keys[2][0])]
      src = si2.getData(keys[2][1:])
      dst = si.getData(keys[1][1:])
      src_jsont = src.to_json()
      if src.name is not None and src_jsont[0]:
        src_json = castJDict(src_jsont[1])[src.name]
      else:
        # TODO - don't correctly handle null here.
        src_json = src_jsont[1]

      if len(keys) == 4:
        safe_globals:dict[str,Any] = {}
        safe_locals:dict[str,Any] = {"value": src_json, "now": lambda secs=0: datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=secs), }
        try:
          src_json = eval(castJstr(keys[3]), safe_globals, safe_locals)
        except:
          print(f"eval {keys[3]} on")
          jd(src_json)
          raise

      dst.copy(src_json)
    elif keys[0] == "DELETE":
      dst = si.getData(keys[1][1:])
      dst.delete()
    elif keys[0] == "ADD":
      dst = si.getData(keys[1][1:])
      dst.add()
    elif keys[0] == "NULL":
      dst = si.getData(keys[1][1:])
      dst.null()
    else: # EDIT
      dst = si.getData(keys[1][1:])
      dst.edit(keys[2])

    if not isinstance(event, EventDuck):
      event = EventDuck()
    if sheet.Name == MAINSheet:
      on_sheet_change(event)
    else:
      sheet_changed_callback(event)
    return True
  if keys[0] in ("GOTO",):
    if len(keys) == 2:
      return True
    fatal(f"keys invalid for GOTO {keys}", {})

  if keys[0] in ("VALIDATE", "IF",):
    if len(keys) < 3:
      fatal(f"keys too short {keys}", {})

    tkeys = keys if keys[0] == "VALIDATE" else [keys[0]] + keys[2:]

    if len(keys) < 3:
      fatal(f"keys too short {keys}", {})

    if isinstance(tkeys[2], list):
      data_data = si.getData(tkeys[1][1:])
      data_json = data_data.to_json()[1]
      expected_sheet = doc.Sheets.getByName(castJstr(tkeys[2][0]))
      expected_info = GlobalVars.sheet_info[castJstr(tkeys[2][0])]
      expected_data = expected_info.getData(tkeys[2][1:])
      expected_json = expected_data.to_json()[1]
    else:
      data_data = si.getData(tkeys[1][1:])
      if isinstance(data_data, ArrayData):
        if isinstance(tkeys[2], int):
          data_json = data_data.get()
        else:
          data_json = data_data.get()
      else:
        data_json = data_data.get()

      expected_data = data_data
      expected_json = tkeys[2]
      expected_sheet = None

    if len(tkeys) == 4:
      safe_globals = {}
      safe_locals = {"value": data_json, "expected": expected_json, "now": lambda secs=0: datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=secs), }
      try:
        data_json = eval(castJstr(tkeys[3]), safe_globals, safe_locals)
      except:
        print(f"eval {tkeys[3]} on")
        jd(data_json)
        print("expected")
        jd(expected_json)
        raise

    if expected_json != data_json:
      if tkeys[0] == "IF":
        return False
      sheet.dumpAsText()
      if expected_sheet is not None:
        expected_sheet.dumpAsText()

      rcmp(data_json, expected_json)
      fatal(f"Got \n'json={data_json} {type(data_json)}'\n'(object={data_data})  but need \n'json={expected_json} {type(expected_json)}'\n(object={expected_data})", {})
    return True
  if keys[0] == "SUBMIT":
    sheets = doc.Sheets
    endpoint = Endpoint(getConfig())
    result = endpoint.make_get_request(SchemaHelper.getAPI(), AccessHelper(si.to_json()), None, [])
    if result['_control']['_output'] == "xml":
      if result['_data'] is not None:
        response = ResponseData(result['_data'])
      elif result['_text'] != "":
        response = ResponseData(result['_text'])
      else:
        response = ResponseData()
    elif result['_control']['_output'] == "json":
      if result['_data'] is not None:
        response = ResponseData(result['_data'])
      else:
        response = ResponseData()
    elif result['_control']['_output'] == "None":
      response = ResponseData()
    else:
      fatal(f"Don't know how to handle {result}",{})
    headers = ResponseData(result['_parameters'])
    si = SchemaHelper.getInboundSchemas(result, response, headers)
    if len(keys[1]) == 2:
      pfix = castJstr(keys[1][1]).replace("[test only]", "")
      if sheets.hasByName(pfix):
        sheets.removeByName(pfix)
      GlobalVars.sheet_info.pop(pfix, None)
    else:
      pfix = "response" # FIXME better name please!
    idx = 0
    name = pfix
    while sheets.hasByName(name):
      idx += 1
      name = f"{pfix}-{idx}"
    GlobalVars.sheet_info[name] = si
    sheets.insertNewByName(name, len(sheets))
    sheet = sheets.getByName(name)
    attach_on_sheet_changed_event(sheet)
  elif keys[0] == "GENSHEET":
    # openoffice doesn't (trivially) allow square brackets in the name.
    name = castJstr(keys[1][0]).replace("[test only]", "")
    sheets = doc.Sheets
    # TJW FIXME remove
    if sheets.hasByName(name):
      sheets.removeByName(name)
    GlobalVars.sheet_info.pop(name, None)
    # TJW end
    # Insert the sheet, generating a unique name
    sheet = sheets.getByName(MAINSheet)
    data = getAPIKeys(sheet)
    si = SchemaHelper.getOutboundSchemas(data, ResponseData(valtype="UseDefault"), ResponseData(valtype="UseDefault"))
    if GlobalVars.warnings:
      jd({"warnings":GlobalVars.warnings})
      GlobalVars.warnings = []
    idx = 0
    # Insert the sheet, generating a unique name
    while sheets.hasByName(name):
      idx += 1
      name = f"{castJstr(keys[1]).replace('[test only]', '')}-{idx}"
    GlobalVars.sheet_info[name] = si
    sheets.insertNewByName(name, len(sheets))
    sheet = sheets.getByName(name)
    attach_on_sheet_changed_event(sheet)
  else:
    raise RuntimeError(f"Unhandled {keys}")
  sheet.buttons = []
  si.render(sheet)
  if GlobalVars.warnings and not GlobalVars.SILENT:
    print("Warnings while importing:")
    jd({"warnings":GlobalVars.warnings})
  return True
# }}} cmd_test_click_impl

# This ensures that the main sheet exists in GlobalInfo
# {{{ ensure_main_sheet()
@typechecked
def ensure_main_sheet(si:SheetData|None) -> None:

  mainschema:JSONDict = {
    "type": "object",
    "properties": {
      "_api": { "type": "string", "example": "MISSING" },
      "_major": { "type": "string", "example": "MISSING" },
      "_minor": { "type": "string", "example": "MISSING" },
      "_path": { "type": "string", "example": "MISSING" },
      "_action": { "type": "string", "example": "MISSING" },
      "_server": { "type": "string", "example": "MISSING" },
      "_id": {
        "oneOf": [
         {
            "type": "object",
            "title": "arn",
            "properties": {
              "_arn": { "type": "string" }
            },
            "required": [ "_arn" ],
            "additionalProperties": False
          },
          {
            "type": "object",
            "title": "nino",
            "properties": {
              "_nino": { "type": "string" }
            },
            "required": [ "_nino" ],
            "additionalProperties": False
          },
          {
            "type": "object",
            "title": "vrn",
            "properties": {
              "_vrn": { "type": "string" }
            },
            "required": [ "_vrn" ],
            "additionalProperties": False
          }
        ]
      }
    },
    "required": [ "_api", "_major", "_minor", "_path", "_action", "_server", "_id" ],
    "additionalProperties": False
  }
  apischema:JSONDict = {
    "_control": {
      "_output": "json",
      "_api": "MISSING",
      "_major": "MISSING",
      "_minor": "MISSING",
      "_path": "MISSING",
      "_action": "MISSING",
      "_server": "MISSING",
      "_arn_default": "MISSING",
    },
    "_schema": None,
    "_mainsheet": True,
  }

  aschema = copy.deepcopy(apischema)
  mschema = copy.deepcopy(mainschema)
  aschema['_schema'] = SchemaHelper.process_schema(mschema, ["MAIN"])

  if si is None:
    si = SheetData(aschema, ResponseData(valtype="UseDefault"), ResponseData())

  control = aschema["_control"]

  def setkey(data:DataReference, key:str, keys:list[str], val:str) -> None:
    mschema["properties"][key]["enum"] = keys
    mschema["properties"][key]["example"] = val
    control[key] = val

  api = SchemaHelper.getAPI()

  data = si.getData(["json", "_api"])
  api_key = castJstr(data.get())
  if api_key not in api:
    api_key = next(iter(api))
    major_key = "MISSING"
  keys = sorted([ castJstr(x) for x in api if any('servers' in api[x][major][minor] for major in api[x] for minor in api[x][major]) ])
  setkey(data, "_api", keys, api_key)
  api = api[api_key]

  data = si.getData(["json", "_major"])
  major_key = castJstr(data.get())
  if major_key not in api:
    major_key = next(iter(api))
    minor_key = "MISSING"
  keys = sorted([ castJstr(x) for x in api if any('servers' in api[x][minor] for minor in api[x]) ])
  setkey(data, "_major", keys, major_key)
  api = api[major_key]

  data = si.getData(["json", "_minor"])
  minor_key = castJstr(data.get())
  if minor_key not in api:
    minor_key = next(iter(api))
    server_key = "MISSING"
  keys = sorted([ castJstr(x) for x in api if 'servers' in api[x] ])
  setkey(data, "_minor", keys, minor_key)
  api = api[minor_key]

  servers = []
  for s in api["servers"]:
    servers.append("Sandbox" if "test-api" in s['url'] else "Production")

  data = si.getData(["json", "_server"])
  server_key = castJstr(data.get())
  if server_key not in servers:
    server_key = next(iter(servers))
    ep_key = "MISSING"
  keys =  sorted(servers)
  setkey(data, "_server", keys, server_key)

  api = api["paths"]

  data = si.getData(["json", "_path"])
  ep_key = castJstr(data.get())
  if ep_key not in api:
    ep_key = next(iter(api))
    action_key = "MISSING"
  keys =  sorted(api.keys())
  setkey(data, "_path", keys, ep_key)
  api = api[ep_key]

  data = si.getData(["json", "_action"])
  action_key = castJstr(data.get())
  if action_key not in api:
    action_key = next(iter(api))
  keys =  sorted(api.keys())
  setkey(data, "_action", keys, action_key)
  api = api[action_key]

  aschema['_schema'] = SchemaHelper.process_schema(mschema, ["MAIN"])

  # This is a valid schema
  si = SheetData(aschema, ResponseData(valtype="UseDefault"), ResponseData())
  GlobalVars.sheet_info[MAINSheet] = si
# }}} ensure_main_sheet

# This ensures that the main sheet exists
# {{{ recover_main_sheet()
@typechecked
def recover_main_sheet() -> None:
  doc = XSCRIPTCONTEXT.getDocument()
  sheets = doc.Sheets

  if MAINSheet not in GlobalVars.sheet_info:
    ensure_main_sheet(None)
    if sheets.hasByName(MAINSheet):
      sheet = sheets.getByName(MAINSheet)
      GlobalVars.sheet_info[MAINSheet].recover(sheet)

  if not sheets.hasByName(MAINSheet):
    sheets.insertNewByName(MAINSheet, 0)
    sheet = sheets.getByName(MAINSheet)
    cast(LibreOfficeHelper.MockODSSheet,GlobalVars.sheet_info[MAINSheet]).buttons = []
    GlobalVars.sheet_info[MAINSheet].render(sheet)

  # Make sure that the NINO sheet exists.
  if not sheets.hasByName(NINOSheet):
    sheets.insertNewByName(NINOSheet, 1)

  # This sheet is not protected so we overwrite every time
  sheet = sheets.getByName(NINOSheet)
  LibreOfficeHelper.dump_to_sheet_cell(sheet, 0, 0, LibreOfficeHelper.CellData("ID"))
  LibreOfficeHelper.dump_to_sheet_cell(sheet, 1, 0, LibreOfficeHelper.CellData("Type"))
  LibreOfficeHelper.dump_to_sheet_cell(sheet, 2, 0, LibreOfficeHelper.CellData("Known Fact"))
  LibreOfficeHelper.dump_to_sheet_cell(sheet, 3, 0, LibreOfficeHelper.CellData("Description"))
  LibreOfficeHelper.dump_to_sheet_cell(sheet, 4, 0, LibreOfficeHelper.CellData("UserID"))   # These two are only relevant for testing with automateBrowser
  LibreOfficeHelper.dump_to_sheet_cell(sheet, 5, 0, LibreOfficeHelper.CellData("Password"))
# }}} recover_main_sheet

# This is the MAINSheet changed callback.
# {{{ on_sheet_change
@typechecked
def on_sheet_change(event:Any) -> None:
#  print(dir(event))
#  print(f"Column is {event.CellAddress.Column}")
#  print(f"Row is {event.CellAddress.Row}")

  recover_main_sheet()

  doc = XSCRIPTCONTEXT.getDocument()
  sheets = doc.Sheets
  sheet = sheets.getByName(MAINSheet)
  si = GlobalVars.sheet_info[MAINSheet]

  @typechecked
  def swap_quotes(s:str) -> str:
    return s.replace("'", "__SINGLE__").replace('"', "'").replace("__SINGLE__", '"')

  if not isinstance(event, EventDuck):
    cell = sheet.getCellByPosition(event.CellAddress.Column, event.CellAddress.Row)
    doc.CurrentController.ActiveSheet = sheet
    doc.CurrentController.select(cell)
    editkeys = si.get_edit_keys(event.CellAddress.Row)
    btn = ["EDIT", [sheet.Name] + editkeys[0], editkeys[1]]
    print(f'Sheet "{sheet.Name}": Press ' + swap_quotes(f'{btn}'))
    dst = si.getData(editkeys[0])
    dst.edit(editkeys[1])

  ensure_main_sheet(si)
  si = GlobalVars.sheet_info[MAINSheet]

  # Clear entire sheet
  cells = sheet.getCellRangeByPosition(0, 10, 1, sheet.Rows.Count-1)
  cells.clearContents(1023)

  draw_page = sheet.DrawPage
  cc = draw_page.Count

  for i in range(cc-1, -1, -1):
    ctrl = draw_page.getByIndex(i)
    draw_page.remove(ctrl)

  sheet.buttons = []
  si.render(sheet)

  sheet.protect("") # No password

#  print("MAIN Sheet after on_sheet_change:")
#  sheet.dumpAsText()
#  sheet.protect("") # No password
# }}} on_sheet_change

# {{{ attach_on_sheet_changed_event
@typechecked
def attach_on_sheet_changed_event(sheet:LibreOfficeHelper.LibreOfficeODSSheet) -> None:
  pass
# }}} attach_on_sheet_changed_event

if __name__ == "__main__":

  def parse_partition(value: str) -> tuple[int, int]:
    try:
      part_str, total_str = value.split("/", 1)
      part = int(part_str)
      total = int(total_str)
    except ValueError as exc:
      raise argparse.ArgumentTypeError(
        "partition must be of the form N/M"
      ) from exc

    if total <= 0:
      raise argparse.ArgumentTypeError("M must be > 0")

    if not 0 <= part < total:
      raise argparse.ArgumentTypeError(
        "N must satisfy 0 <= N < M"
      )

    return part, total


  parser = argparse.ArgumentParser()
  parser.add_argument("api")
  parser.add_argument(
    "--partition",
    type=parse_partition,
    metavar="N/M",
    default=(0, 1),
    help="Run only partition N of M",
  )

  args = parser.parse_args()

  GlobalVars.partition, GlobalVars.partitions = args.partition

  process(SchemaHelper.getAPI(args.api))

# vim: set sw=2 sts=2 ts=2 expandtab:
