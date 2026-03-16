{
  "include": ["tests/include/create-mtdit-user.py", ],

  "press": [
    ["CALL", "Get test mtdit user", "mtdit-user-0"],

    ["CALL", "Create", "mtdit-user-0", "2026-27"],
    ["CALL", "Delete", "mtdit-user-0", "2026-27"],
    ["GOTO", "END"]
  ],

  "Create": {
    # Create supplementary information (and confirm that we can read it back)
    # $1 user details
    # $2 tax-year

    "setup": { "include": "tests/example/individual-calculations-api.9.0._individuals_calculations_{nino}_provisional-figures_{taxYear}-put.example.py" },
    "press": [
      ["CALL", "setup"],
      ["GENSHEET", "sheet._$0_"],
      ["COPY", ["sheet._$0_", "_control", "_username"], ["_$1_", "json", "userId"]],
      ["ADD", ["sheet._$0_", "_control", "_userId"]],
      ["COPY", ["sheet._$0_", "_control", "_userId"], ["_$1_", "json", "userId"]],
      ["ADD", ["sheet._$0_", "_control", "_password"]],
      ["COPY", ["sheet._$0_", "_control", "_password"], ["_$1_", "json", "password"]],

      ["COPY", ["sheet._$0_", "_parameters", "nino"], ["_$1_", "json", "nino"]],

      ["EDIT", ["sheet._$0_", "_parameters", "taxYear"], "_$2_"],
# Check the various Got-Test-Scenario
      ["ADD", ["sheet._$0_", "_parameters", "Gov-Test-Scenario"]],
      ["EDIT", ["sheet._$0_", "_parameters", "Gov-Test-Scenario"], "STATEFUL"],

      ["PRINT", "sheet._$0_"],
      ["EDIT", ["sheet._$0_", "json", "expectedDate"], "2027-12-12"],
      ["EDIT", ["sheet._$0_", "json", "supplementaryInformation"], "This is some test information submitted to the api"],

      ["SUBMIT", "sheet._$0_", "sheet-info._$0_"],
      ["VALIDATE", ["sheet-info._$0_", "_control", "_response"], 204],

      ["CALL", "Retrieve", "validate._$0_", "_$1_", "_$2_"],
      ["VALIDATE", ["validate._$0_", "json"], ["sheet._$0_", "json"],
        "(d := value['json'], d.pop('submittedOn'), value)[-1]"
      ],

      ["GOTO", "END"]
    ]
  },

  "Retrieve": {
    # Retrieve supplementary information
    # $1 response sheet
    # $2 user details
    # $3 tax-year

    "setup": { "include": "tests/example/individual-calculations-api.9.0._individuals_calculations_{nino}_provisional-figures_{taxYear}-get.example.py" },
    "press": [
      ["CALL", "setup"],
      ["GENSHEET", "sheet._$0_"],
      ["COPY", ["sheet._$0_", "_control", "_username"], ["_$2_", "json", "userId"]],
      ["ADD", ["sheet._$0_", "_control", "_userId"]],
      ["COPY", ["sheet._$0_", "_control", "_userId"], ["_$2_", "json", "userId"]],
      ["ADD", ["sheet._$0_", "_control", "_password"]],
      ["COPY", ["sheet._$0_", "_control", "_password"], ["_$2_", "json", "password"]],

      ["COPY", ["sheet._$0_", "_parameters", "nino"], ["_$2_", "json", "nino"]],
      ["EDIT", ["sheet._$0_", "_parameters", "taxYear"], "_$3_"],
      ["ADD", ["sheet._$0_", "_parameters", "Gov-Test-Scenario"]],
      ["EDIT", ["sheet._$0_", "_parameters", "Gov-Test-Scenario"], "STATEFUL"],

      ["SUBMIT", "sheet._$0_", "_$1_"],
      ["VALIDATE", ["_$1_", "_control", "_response"], 200],

      ["GOTO", "END"]
    ]
  },

  "Delete": {
    # Delete supplementary information
    # $1 user details
    # $2 tax-year

    "setup": { "include": "tests/example/individual-calculations-api.9.0._individuals_calculations_{nino}_provisional-figures_{taxYear}-delete.example.py" },
    "press": [
      ["CALL", "setup"],
      ["GENSHEET", "sheet._$0_"],
      ["COPY", ["sheet._$0_", "_control", "_username"], ["_$1_", "json", "userId"]],
      ["ADD", ["sheet._$0_", "_control", "_userId"]],
      ["COPY", ["sheet._$0_", "_control", "_userId"], ["_$1_", "json", "userId"]],
      ["ADD", ["sheet._$0_", "_control", "_password"]],
      ["COPY", ["sheet._$0_", "_control", "_password"], ["_$1_", "json", "password"]],

      ["COPY", ["sheet._$0_", "_parameters", "nino"], ["_$1_", "json", "nino"]],
      ["EDIT", ["sheet._$0_", "_parameters", "taxYear"], "_$2_"],
      ["ADD", ["sheet._$0_", "_parameters", "Gov-Test-Scenario"]],
      ["EDIT", ["sheet._$0_", "_parameters", "Gov-Test-Scenario"], "STATEFUL"],

      ["SUBMIT", "sheet._$0_", "sheet-info._$0_"],
      ["VALIDATE", ["sheet-info._$0_", "_control", "_response"], 204],
      ["GOTO", "END"]
    ]
  },
}
