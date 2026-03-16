{
  "include": ["tests/include/create-mtdit-user.py", ],

  "press": [
    ["CALL", "Get test mtdit user", "mtdit-user-0"],

    ["CALL", "run", "mtdit-user-0"],
    ["GOTO", "END"]
  ],

  "run": {
    # $1 user details

    "setup": { "include": "tests/example/individual-calculations-api.9.0._individuals_calculations_{nino}_self-assessment_{taxYear}-get.example.py", },
    "press": [
      ["CALL", "setup"],
      ["GENSHEET", "sheet._$0_"],
      ["COPY", ["sheet._$0_", "_control", "_username"], ["_$1_", "json", "userId"]],
      ["ADD", ["sheet._$0_", "_control", "_userId"]],
      ["COPY", ["sheet._$0_", "_control", "_userId"], ["_$1_", "json", "userId"]],
      ["ADD", ["sheet._$0_", "_control", "_password"]],
      ["COPY", ["sheet._$0_", "_control", "_password"], ["_$1_", "json", "password"]],

      ["COPY", ["sheet._$0_", "_parameters", "nino"], ["_$1_", "json", "nino"]],

      ["EDIT", ["sheet._$0_", "_parameters", "taxYear"], "2023-24"],
      ["DELETE", ["sheet._$0_", "_parameters", "calculationType"]],
      ["CALL", "CannedResponse", "sheet._$0_"],

      ["EDIT", ["sheet._$0_", "_parameters", "taxYear"], "2025"],
      ["CALL", "ErrorChecker2", "sheet._$0_", "DUMMY", 400, "FORMAT_TAX_YEAR", "The provided tax year format is invalid"],
      ["EDIT", ["sheet._$0_", "_parameters", "taxYear"], "2023-24"],

      ["EDIT", ["sheet._$0_", "_parameters", "nino"], "ANINO"],
      ["CALL", "ErrorChecker2", "sheet._$0_", "DUMMY", 400, "FORMAT_NINO", "The NINO format is invalid"],
      ["COPY", ["sheet._$0_", "_parameters", "nino"], ["_$1_", "json", "nino"]],

      ["ADD", ["sheet._$0_", "_parameters", "calculationType"]],
      ["EDIT", ["sheet._$0_", "_parameters", "calculationType"], "ACalculationType"],
      ["CALL", "ErrorChecker2", "sheet._$0_", "DUMMY", 400, "FORMAT_CALCULATION_TYPE", "The provided calculation type is not valid"],
      ["DELETE", ["sheet._$0_", "_parameters", "calculationType"]],

# Check the various Got-Test-Scenario
      ["ADD", ["sheet._$0_", "_parameters", "Gov-Test-Scenario"]],
      ["EDIT", ["sheet._$0_", "_parameters", "Gov-Test-Scenario"], "DYNAMIC"],

      ["CALL", "DYNAMIC-2022-23", "sheet._$0_"],
      ["CALL", "DYNAMIC-2023-24", "sheet._$0_"],
      ["CALL", "DYNAMIC-2024-25", "sheet._$0_"],
      ["CALL", "DYNAMIC-2025-26", "sheet._$0_"],
      ["CALL", "DYNAMIC-2026-27", "sheet._$0_"],
      ["CALL", "DYNAMIC-2026-27-filtered", "sheet._$0_"],

      ["CALL", "ErrorChecker", "sheet._$0_", "NOT_FOUND", 404, "MATCHING_RESOURCE_NOT_FOUND", "Matching resource not found"],

      ["GOTO", "END"]
    ]
  },

  "DYNAMIC-2022-23": {
    "press": [
      ["EDIT", ["_$1_", "_parameters", "taxYear"], "2022-23"],
      ["SUBMIT", "_$1_", "sheet-info._$0_"],
      ["VALIDATE", ["sheet-info._$0_", "_control", "_response"], 200],
      ["VALIDATE", ["sheet-info._$0_", "json", "_type"], "TY 2022-23 and before-0"],
      ["VALIDATE", ["sheet-info._$0_", "json", "calculations", "_count"], 3],
      ["GOTO", "END"]
    ]
  },

  "DYNAMIC-2023-24": {
    "press": [
      ["EDIT", ["_$1_", "_parameters", "taxYear"], "2023-24"],
      ["SUBMIT", "_$1_", "sheet-info._$0_"],
      ["VALIDATE", ["sheet-info._$0_", "_control", "_response"], 200],
      ["VALIDATE", ["sheet-info._$0_", "json", "_type"], "TY 2023-24 and 2024-25-1"],
      ["VALIDATE", ["sheet-info._$0_", "json", "calculations", "_count"], 3],
      ["GOTO", "END"]
    ]
  },

  "DYNAMIC-2024-25": {
    "press": [
      ["EDIT", ["_$1_", "_parameters", "taxYear"], "2024-25"],
      ["SUBMIT", "_$1_", "sheet-info._$0_"],
      ["VALIDATE", ["sheet-info._$0_", "_control", "_response"], 200],
      ["VALIDATE", ["sheet-info._$0_", "json", "_type"], "TY 2023-24 and 2024-25-1"],
      ["VALIDATE", ["sheet-info._$0_", "json", "calculations", "_count"], 3],
      ["GOTO", "END"]
    ]
  },

  "DYNAMIC-2025-26": {
    "press": [
      ["EDIT", ["_$1_", "_parameters", "taxYear"], "2025-26"],
      ["SUBMIT", "_$1_", "sheet-info._$0_"],
      ["VALIDATE", ["sheet-info._$0_", "_control", "_response"], 200],
      ["VALIDATE", ["sheet-info._$0_", "json", "_type"], "TY 2025-26 onwards-2"],
      ["VALIDATE", ["sheet-info._$0_", "json", "calculations", "_count"], 3],
      ["GOTO", "END"]
    ]
  },

  "DYNAMIC-2026-27": {
    "press": [
      ["EDIT", ["_$1_", "_parameters", "Gov-Test-Scenario"], "DYNAMIC"],
      ["SUBMIT", "_$1_", "sheet-info._$0_"],
      ["VALIDATE", ["sheet-info._$0_", "_control", "_response"], 200],
      ["VALIDATE", ["sheet-info._$0_", "json", "_type"], "TY 2025-26 onwards-2"],
      ["VALIDATE", ["sheet-info._$0_", "json", "calculations", "_count"], 3],
      ["GOTO", "END"]
    ]
  },

  "DYNAMIC-2026-27-filtered": {
    "press": [
      ["EDIT", ["_$1_", "_parameters", "taxYear"], "2026-27"],
      ["ADD", ["_$1_", "_parameters", "calculationType"]],
      ["EDIT", ["_$1_", "_parameters", "calculationType"], "in-year"],
      ["SUBMIT", "_$1_", "sheet-info._$0_"],
      ["VALIDATE", ["sheet-info._$0_", "_control", "_response"], 200],
      ["VALIDATE", ["sheet-info._$0_", "json", "_type"], "TY 2025-26 onwards-2"],
      ["VALIDATE", ["sheet-info._$0_", "json", "calculations", "_count"], 3],
      ["note", "Utterly dumb - what's the point of a dynamic endpoint that ignores the parameter - there should be two in-year events here and nothing else"],
      ["GOTO", "END"]
    ]
  },

  "CannedResponse": {
    "press": [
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
  }
}
