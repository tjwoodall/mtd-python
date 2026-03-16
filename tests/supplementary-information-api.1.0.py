{
  "description": "Test supplementary-information-api 1.0",
  "schema": "artifacts/webscrape.json",
  "config": "tests/test.db",

  "Create or amend supplementary information": {
    "include": "tests/supplementary-information-api/1.0.supplementary-information.py"
  },

  "Create and Amend Supplementary Information": {
    "include": "tests/supplementary-information-api/1.0.supplementary-information-create-gov-test.py"
  },

  "Delete Supplementary Information": {
    "include": "tests/supplementary-information-api/1.0.supplementary-information-delete-gov-test.py"
  },

  "Retrieve Supplementary Information": {
    "include": "tests/supplementary-information-api/1.0.supplementary-information-get-gov-test.py"
  },

  "START": {
    "press": [
# Stateful tests
      ["CALL", "Create or amend supplementary information"],

# gov-test canned responses
      ["CALL", "Create and Amend Supplementary Information"],
      ["CALL", "Delete Supplementary Information"],
      ["CALL", "Retrieve Supplementary Information"],

      ["GOTO", "END"]
    ]
  },
}
