{
  "include": ["tests/include/create-mtdit-user.py", ],

  "press": [
    ["CALL", "Get test mtdit user", "mtdit-user-0"],

    ["CALL", "run", "mtdit-user-0"],
    ["GOTO", "END"]
  ],

  "run": {
    # $1 user details sheet

    "setup": { "include": "tests/example/individual-calculations-api.9.0._individuals_calculations_{nino}_self-assessment_{taxYear}_{calculationId}-get.example.py", },
    "press": [
      ["CALL", "setup"],
      ["GENSHEET", "sheet._$0_"],
      ["COPY", ["sheet._$0_", "_control", "_username"], ["_$1_", "json", "userId"]],
      ["ADD", ["sheet._$0_", "_control", "_userId"]],
      ["COPY", ["sheet._$0_", "_control", "_userId"], ["_$1_", "json", "userId"]],
      ["ADD", ["sheet._$0_", "_control", "_password"]],
      ["COPY", ["sheet._$0_", "_control", "_password"], ["_$1_", "json", "password"]],

      ["COPY", ["sheet._$0_", "_parameters", "nino"], ["_$1_", "json", "nino"]],

# Get the default canned responses
      ["NOTE", "These run without setting DYNAMIC Gov-Test-Scenario"],
      ["CALL", "CannedResponse", "sheet._$0_", "2023-24"],
      ["CALL", "CannedResponse", "sheet._$0_", "2024-25"],
      ["CALL", "CannedResponse", "sheet._$0_", "2025-26"],
      ["CALL", "CannedResponse", "sheet._$0_", "2026-27"],
      ["CALL", "CannedResponse", "sheet._$0_", "2027-28"],
      ["CALL", "CannedResponse", "sheet._$0_", "2028-29"],

# Test real error cases
      ["EDIT", ["sheet._$0_", "_parameters", "taxYear"], "2025"],
      ["CALL", "ErrorChecker2", "sheet._$0_", "DUMMY", 400, "FORMAT_TAX_YEAR", "The provided tax year format is invalid"],
      ["EDIT", ["sheet._$0_", "_parameters", "taxYear"], "2023-24"],

      ["EDIT", ["sheet._$0_", "_parameters", "nino"], "ANINO"],
      ["CALL", "ErrorChecker2", "sheet._$0_", "DUMMY", 400, "FORMAT_NINO", "The NINO format is invalid"],
      ["COPY", ["sheet._$0_", "_parameters", "nino"], ["_$1_", "json", "nino"]],

      ["EDIT", ["sheet._$0_", "_parameters", "calculationId"], "f2fb30e5-4ab6-4a29-b3c1-c7264259ff1Z"],
      ["CALL", "ErrorChecker2", "sheet._$0_", "DUMMY", 400, "FORMAT_CALCULATION_ID", "The provided calculation ID is invalid"],
      ["EDIT", ["sheet._$0_", "_parameters", "calculationId"], "f2fb30e5-4ab6-4a29-b3c1-c7264259ff1c"],

# Check the various Got-Test-Scenario
      ["ADD", ["sheet._$0_", "_parameters", "Gov-Test-Scenario"]],
      ["EDIT", ["sheet._$0_", "_parameters", "Gov-Test-Scenario"], "DYNAMIC"],

# Get the dynamic responses
      ["NOTE", "These run with the DYNAMIC Gov-Test-Scenario setting"],
      ["CALL", "CannedResponse", "sheet._$0_", "2023-24"],
      ["CALL", "CannedResponse", "sheet._$0_", "2024-25"],
      ["CALL", "CannedResponse", "sheet._$0_", "2025-26"],
      ["CALL", "CannedResponse", "sheet._$0_", "2026-27"],
      ["CALL", "CannedResponse", "sheet._$0_", "2027-28"],
      ["CALL", "CannedResponse", "sheet._$0_", "2028-29"],

# Get the canned responses
      ["CALL", "CannedResponseScenario", "sheet._$0_", "ERROR_MESSAGES_EXIST"],
      ["CALL", "CannedResponseScenario", "sheet._$0_", "UK_MULTIPLE_INCOMES_EXAMPLE"],
      ["CALL", "CannedResponseScenario", "sheet._$0_", "UK_PROP_DIVIDENDS_EXAMPLE"],
      ["CALL", "CannedResponseScenario", "sheet._$0_", "UK_PROP_GIFTAID_EXAMPLE"],
      ["CALL", "CannedResponseScenario", "sheet._$0_", "UK_PROP_SAVINGS_EXAMPLE"],
      ["CALL", "CannedResponseScenario", "sheet._$0_", "UK_SE_GIFTAID_EXAMPLE"],
      ["CALL", "CannedResponseScenario", "sheet._$0_", "UK_SE_SAVINGS_EXAMPLE"],
      ["CALL", "CannedResponseScenario", "sheet._$0_", "SCOT_SE_DIVIDENDS_EXAMPLE"],

      ["CALL", "ErrorChecker", "sheet._$0_", "NOT_FOUND", 404, "MATCHING_RESOURCE_NOT_FOUND", "Matching resource not found"],

      ["GOTO", "END"]
    ]
  },

  "CannedResponse": {
    # $1 response sheet
    # $2 tax-year

    "press": [
      ["EDIT", ["_$1_", "_parameters", "taxYear"], "_$2_"],

      ["SUBMIT", "_$1_", "sheet-info._$0_"],
      ["VALIDATE", ["sheet-info._$0_", "_control", "_response"], 200],
      ["CALL", "Choose Select", "_$1_", "sheet-info._$0_"],
      ["GOTO", "END"]
    ]
  },

  "CannedResponseScenario": {
    "press": [
      ["EDIT", ["_$1_", "_parameters", "taxYear"], "2026-27"],
      ["EDIT", ["_$1_", "_parameters", "Gov-Test-Scenario"], "_$2_"],
      ["SUBMIT", "_$1_", "sheet-info._$0_"],
      ["VALIDATE", ["sheet-info._$0_", "_control", "_response"], 200],
      ["VALIDATE", ["sheet-info._$0_", "json", "_type"], "TY 2025-26-2"],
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

  "Choose Select": {
    # $1 - sheet to be checked for tax year
    # $2 - sheet to be updated based on tax year
    "press": [
      ["IF", "_Select 2023", ["_$1_", "_parameters", "taxYear"], "2023-24"],
      ["IF", "_Select 2024", ["_$1_", "_parameters", "taxYear"], "2024-25"],
      ["IF", "_Select 2025", ["_$1_", "_parameters", "taxYear"], "2025-26"],
      ["IF", "_Select 2026", ["_$1_", "_parameters", "taxYear"], "2026-27"],
      ["GOTO", "_Select 2027"],
    ]
  },

  "_Select 2027": {
    "press": [
      ["EDIT", ["_$2_", "json", "_type"], "[Test only] TY 2027-28 onwards-4"],
      ["GOTO", "END"]
    ]
  },

  "_Select 2026": {
    "press": [
      ["EDIT", ["_$2_", "json", "_type"], "TY 2026-27-3"],
      ["GOTO", "END"]
    ]
  },

  "_Select 2025": {
    "press": [
      ["EDIT", ["_$2_", "json", "_type"], "TY 2025-26-2"],
      ["GOTO", "END"]
    ]
  },

  "_Select 2024": {
    "press": [
      ["EDIT", ["_$2_", "json", "_type"], "TY 2024-25-1"],
      ["GOTO", "END"]
    ]
  },

  "_Select 2023": {
    "press": [
      ["EDIT", ["_$2_", "json", "_type"], "TY 2023-24 or before-0"],
      ["GOTO", "END"]
    ]
  },
}
