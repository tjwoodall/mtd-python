{
  "description": "Test individuals-capital-gains-income-api STATEFUL requests",
  "schema": "artifacts/application.json",
  "config": "tests/test.db",

  "Test": {
    "include": "tests/software-test-api/software-test-api.1.0.py"
  },

  "START": {
    "press": [
      ["CALL", "Test"],

      ["GOTO", "END"]
    ]
  }
}

