{
  "include": ["tests/include/create-mtdvat-user.py"],

  "press": [
    ["CALL", "Get test mtdvat user", "mtdvat-user-0"],

    ["CALL", "run", "mtdvat-user-0"],
    ["GOTO", "END"]
  ],

  "run": {
    # $1 user details sheet

    "setup": { "include": "tests/example/vat-api.1.0._organisations_vat_{vrn}_obligations-get.example.py", },
    "press": [
      ["CALL", "setup"],
      ["GENSHEET", "sheet._$0_"],
      ["COPY", ["sheet._$0_", "_control", "_username"], ["_$1_", "json", "userId"]],
      ["ADD", ["sheet._$0_", "_control", "_userId"]],
      ["COPY", ["sheet._$0_", "_control", "_userId"], ["_$1_", "json", "userId"]],
      ["ADD", ["sheet._$0_", "_control", "_password"]],
      ["COPY", ["sheet._$0_", "_control", "_password"], ["_$1_", "json", "password"]],

      ["COPY", ["sheet._$0_", "_parameters", "vrn"], ["_$1_", "json", "vrn"]],

      # Fetch everything (any arbitrary dates do, ignored in the sandbox)
      ["EDIT", ["sheet._$0_", "_parameters", "from"], "2018-01-01"],
      ["EDIT", ["sheet._$0_", "_parameters", "to"], "2019-01-01"],
      ["DELETE", ["sheet._$0_", "_parameters", "status"]],

# Get the default canned responses
      ["CALL", "CannedResponse", "sheet._$0_"],

# Check the various Got-Test-Scenario
      ["ADD", ["sheet._$0_", "_parameters", "Gov-Test-Scenario"]],

#      ["CALL", "CannedResponseScenario", "sheet._$0_", "QUARTERLY_NONE_MET"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "QUARTERLY_ONE_MET"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "QUARTERLY_TWO_MET"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "QUARTERLY_THREE_MET"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "QUARTERLY_FOUR_MET"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "MONTHLY_NONE_MET"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "MONTHLY_ONE_MET"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "MONTHLY_TWO_MET"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "MONTHLY_THREE_MET"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "MONTHLY_OBS_01_OPEN"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "MONTHLY_OBS_02_OPEN"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "MONTHLY_OBS_03_OPEN"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "MONTHLY_OBS_04_OPEN"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "MONTHLY_OBS_05_OPEN"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "MONTHLY_OBS_06_OPEN"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "MONTHLY_OBS_07_OPEN"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "MONTHLY_OBS_08_OPEN"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "MONTHLY_OBS_09_OPEN"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "MONTHLY_OBS_10_OPEN"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "MONTHLY_OBS_11_OPEN"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "MONTHLY_OBS_12_OPEN"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "MONTHLY_OBS_12_FULFILLED"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "QUARTERLY_OBS_01_OPEN"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "QUARTERLY_OBS_02_OPEN"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "QUARTERLY_OBS_03_OPEN"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "QUARTERLY_OBS_04_OPEN"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "QUARTERLY_OBS_04_FULFILLED"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "MULTIPLE_OPEN_MONTHLY"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "MULTIPLE_OPEN_QUARTERLY"],
#      ["CALL", "CannedResponseScenario", "sheet._$0_", "OBS_SPANS_MULTIPLE_YEARS"],
#
      ["CALL", "ErrorChecker", "sheet._$0_", "INSOLVENT_TRADER", 403, "RULE_INSOLVENT_TRADER", "The remote endpoint has indicated that the Trader is insolvent"],
      ["CALL", "ErrorChecker", "sheet._$0_", "NOT_FOUND", 404, "NOT_FOUND", "The remote endpoint has indicated that no data can be found"],

      ["DELETE", ["sheet._$0_", "_parameters", "Gov-Test-Scenario"]],

      ["EDIT", ["sheet._$0_", "_parameters", "from"], "20181-01-01"],
      ["EDIT", ["sheet._$0_", "_parameters", "to"], "2019-01-01"],
      ["CALL", "ErrorCheckerStatusCode", "sheet._$0_", "DUMMY", 400, 400, "INVALID_DATE_FROM"],

      ["EDIT", ["sheet._$0_", "_parameters", "from"], "2018-01-01"],
      ["EDIT", ["sheet._$0_", "_parameters", "to"], "20191-01-01"],
      ["CALL", "ErrorCheckerStatusCode", "sheet._$0_", "DUMMY", 400, 400, "INVALID_DATE_TO"],

      ["EDIT", ["sheet._$0_", "_parameters", "from"], "2018-01-01"],
      ["EDIT", ["sheet._$0_", "_parameters", "to"], "2020-01-01"],
      ["CALL", "ErrorCheckerStatusCode", "sheet._$0_", "DUMMY", 400, 400, "INVALID_DATE_RANGE"],

      ["EDIT", ["sheet._$0_", "_parameters", "from"], "2018-01-01"],
      ["EDIT", ["sheet._$0_", "_parameters", "to"], "2019-01-01"],
      ["ADD", ["sheet._$0_", "_parameters", "status"]],
      ["EDIT", ["sheet._$0_", "_parameters", "status"], "X"],
      ["CALL", "ErrorCheckerStatusCode", "sheet._$0_", "DUMMY", 400, 400, "INVALID_STATUS"],

      ["GOTO", "END"]
    ]
  },

  "CannedResponse": {
    # $1 response sheet

    "press": [
      ["SUBMIT", "_$1_", "sheet-info._$0_"],
      ["VALIDATE", ["sheet-info._$0_", "_control", "_response"], 200],
      ["GOTO", "END"]
    ]
  },

  "CannedResponseScenario": {
    "press": [
      ["EDIT", ["_$1_", "_parameters", "Gov-Test-Scenario"], "_$2_"],
      ["SUBMIT", "_$1_", "sheet-info._$0_"],
      ["VALIDATE", ["sheet-info._$0_", "_control", "_response"], 200],
      ["GOTO", "END"]
    ]
  },

  "ErrorChecker": {
    "press": [
      ["EDIT", ["_$1_", "_parameters", "Gov-Test-Scenario"], "_$2_"],
      ["GOTO", "ErrorChecker2"]
    ]
  },

  "ErrorChecker2": {
    "press": [
      ["SUBMIT", "_$1_", "response._$0_"],
      ["VALIDATE", ["response._$0_", "_control", "_response"], "_$3_"],
      ["VALIDATE", ["response._$0_", "json", "code"], "_$4_"],
      ["VALIDATE", ["response._$0_", "json", "message"], "_$5_"],
      ["GOTO", "END"]
    ]
  },

  "ErrorCheckerStatusCode": {
    "press": [
      ["SUBMIT", "_$1_", "response._$0_"],
      ["PRINT", "response._$0_"],
      ["VALIDATE", ["response._$0_", "_control", "_response"], "_$3_"],
      ["VALIDATE", ["response._$0_", "json", "statusCode"], "_$4_"],
      ["VALIDATE", ["response._$0_", "json", "message"], "_$5_"],
      ["GOTO", "END"]
    ]
  },
}
