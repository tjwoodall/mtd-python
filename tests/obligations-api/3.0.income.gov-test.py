{
  "include": ["tests/include/create-mtdit-user.py", ],

  "press": [
    ["CALL", "Get test mtdit user", "mtdit-user-0"],

    ["CALL", "run", "mtdit-user-0"],
    ["GOTO", "END"]
  ],

  "run": {
    # $1 user details sheet

    "setup": { "include": "tests/example/obligations-api.3.0._obligations_details_{nino}_income-and-expenditure-get.example.py", },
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
      ["DELETE", ["sheet._$0_", "_parameters", "typeOfBusiness"]],
      ["DELETE", ["sheet._$0_", "_parameters", "businessId"]],
      ["DELETE", ["sheet._$0_", "_parameters", "fromDate"]],
      ["DELETE", ["sheet._$0_", "_parameters", "toDate"]],
      ["DELETE", ["sheet._$0_", "_parameters", "status"]],

# Get the dynamic responses
      ["NOTE", "These run with the DYNAMIC Gov-Test-Scenario setting"],
      ["CALL", "CannedResponse", "sheet._$0_"],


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
      ["SUBMIT", "_$1_", "response._$0_"],
      ["VALIDATE", ["response._$0_", "_control", "_response"], "_$3_"],
      ["VALIDATE", ["response._$0_", "json", "code"], "_$4_"],
      ["VALIDATE", ["response._$0_", "json", "message"], "_$5_"],
      ["GOTO", "END"]
    ]
  },
}
