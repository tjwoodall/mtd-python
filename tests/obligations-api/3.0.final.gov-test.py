{
  "include": ["tests/include/create-mtdit-user.py", ],

  "press": [
    ["CALL", "Get test mtdit user", "mtdit-user-0"],

    ["CALL", "run", "mtdit-user-0"],
    ["GOTO", "END"]
  ],

  "run": {
    # $1 user details sheet

    "setup": { "include": "tests/example/obligations-api.3.0._obligations_details_{nino}_crystallisation-get.example.py", },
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
      ["NOTE", "The default canned response without setting DYNAMIC Gov-Test-Scenario always returns a 2018 obligation regardless of tax year"],

# Check the various Got-Test-Scenario
      ["ADD", ["sheet._$0_", "_parameters", "Gov-Test-Scenario"]],
      ["EDIT", ["sheet._$0_", "_parameters", "Gov-Test-Scenario"], "DYNAMIC"],
      # Fetch everything
      ["DELETE", ["sheet._$0_", "_parameters", "status"]],

# Get the dynamic responses
      ["NOTE", "These run with the DYNAMIC Gov-Test-Scenario setting"],
      ["CALL", "CannedResponse", "sheet._$0_", "2023-24"],
      ["CALL", "CannedResponse", "sheet._$0_", "2024-25"],
      ["CALL", "CannedResponse", "sheet._$0_", "2025-26"],
      ["CALL", "CannedResponse", "sheet._$0_", "2026-27"],
      ["CALL", "CannedResponse", "sheet._$0_", "2027-28"],

#      ["CALL", "CannedResponse", "sheet._$0_", "2028-29"], # gives 404

#TODO - also set status query parameter open/fulfilled (missing means both)


# Get the canned responses
      ["CALL", "CannedResponseScenario", "sheet._$0_", "MULTIPLE"],

      ["CALL", "ErrorChecker", "sheet._$0_", "INSOLVENT_TRADER", 400, "RULE_INSOLVENT_TRADER", "The remote endpoint has indicated that the Trader is insolvent"],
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
      ["GOTO", "END"]
    ]
  },

  "CannedResponseScenario": {
    "press": [
      ["EDIT", ["_$1_", "_parameters", "taxYear"], "2026-27"],
      ["EDIT", ["_$1_", "_parameters", "Gov-Test-Scenario"], "_$2_"],
      ["SUBMIT", "_$1_", "sheet-info._$0_"],
      ["VALIDATE", ["sheet-info._$0_", "_control", "_response"], 200],
      ["GOTO", "END"]
    ]
  },

  "ErrorChecker": {
    "press": [
      ["EDIT", ["_$1_", "_parameters", "Gov-Test-Scenario"], "_$2_"],
      ["SUBMIT", "_$1_", "response._$0_"],
      ["VALIDATE", ["response._$0_", "_control", "_response"], "_$3_"],
      ["VALIDATE", ["response._$0_", "json", "code"], "_$4_"],
      ["VALIDATE", ["response._$0_", "json", "message"], "_$5_"],
      ["GOTO", "END"]
    ]
  },
}
