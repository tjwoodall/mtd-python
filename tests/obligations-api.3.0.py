{
  "description": "Test obligations api",
  "schema": "artifacts/webscrape.json",
  "config": "tests/test.db",
  "include": [],

  "Retrieve Income Obligations": {
    "include": "tests/obligations-api/3.0.income.gov-test.py"
  },

  "Retrieve Final Obligations": {
    "include": "tests/obligations-api/3.0.final.gov-test.py"
  },

  "START": {
    "press": [
# gov-test canned responses
      ["CALL", "Retrieve Income Obligations"],
      ["CALL", "Retrieve Final Obligations"],

      ["GOTO", "END"]
    ]
  }
}
