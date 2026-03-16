{
  "description": "Test individuals-capital-gains-income-api requests",
  "schema": "artifacts/webscrape.json",
  "config": "tests/test.db",
  "include": [],

  "Submit a Self Assessment Final Declaration": {
    "include": "tests/individual-calculations-api/9.0-final-declaration-gov-test.py"
  },

  "List Self Assessment Tax Calculations": {
    "include": "tests/individual-calculations-api/9.0-list-gov-test.py"
  },

  "Retrieve a Self Assessment Tax Calculation": {
    "include": "tests/individual-calculations-api/9.0-retrieve-gov-test.py"
  },

  "Trigger a Self Assessment Tax Calculation": {
    "include": "tests/individual-calculations-api/9.0-trigger-gov-test.py"
  },


  "Create and Amend Supplementary Information": {
    "include": "tests/individual-calculations-api/9.0-provisional-figures-create-gov-test.py"
  },

  "Delete Supplementary Information": {
    "include": "tests/individual-calculations-api/9.0-provisional-figures-delete-gov-test.py"
  },

  "Retrieve Supplementary Information": {
    "include": "tests/individual-calculations-api/9.0-provisional-figures-get-gov-test.py"
  },

  "Stateful Supplementary Information": {
    "include": "tests/individual-calculations-api/9.0-provisional-figures-stateful.py"
  },

  "START": {
    "press": [
# Stateful tests
      ["CALL", "Stateful Supplementary Information"],

# gov-test canned responses
      ["CALL", "Submit a Self Assessment Final Declaration"],
      ["CALL", "List Self Assessment Tax Calculations"],
      ["CALL", "Retrieve a Self Assessment Tax Calculation"],
      ["CALL", "Trigger a Self Assessment Tax Calculation"],

      ["CALL", "Create and Amend Supplementary Information"],
      ["CALL", "Delete Supplementary Information"],
      ["CALL", "Retrieve Supplementary Information"],

      ["GOTO", "END"]
    ]
  }
}
