{
  "description": "Test vat-api request",
  "schema": "artifacts/webscrape.json",
  "config": "tests/test.db",

  "GetVatPenalties": {
    "include": "tests/vat-api/1.0.GetVatPenalties-gov-test.py",
  },

  "GetVatObligations": {
    "include": "tests/vat-api/1.0.obligations-gov-test.py",
  },

  "START": {
    "press": [
      ["CALL", "GetVatObligations"],
      ["CALL", "GetVatPenalties"],
      ["GOTO", "END"]
    ]
  },
}
