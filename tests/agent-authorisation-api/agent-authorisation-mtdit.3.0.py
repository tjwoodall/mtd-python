{
  "include": ["tests/include/create-mtdit-user.py", "tests/include/create-agent.py"],

  "press": [
    ["CALL", "Create a new test mtdit user", "new-mtdit-user"],
    ["CALL", "Create a new test agent", "new-agent"],
    ["CALL", "Create Request"],
    ["CALL", "Accept Request"],
    ["CALL", "Agent Request for user"],
    ["GOTO", "END"]
  ],

  "Create Request": {
    "setup": { "include": "tests/example/agent-authorisation-api.3.0._agents_{arn}_invitations-post.example.py" },
    "press": [
      ["CALL", "setup"],
      ["GENSHEET", "sheet._$0_"],
      ["COPY", ["sheet._$0_", "_parameters", "arn"], ["new-agent", "json", "agentServicesAccountNumber"]],
      ["COPY", ["sheet._$0_", "_control", "_username"], ["new-agent", "json", "userId"]],
      ["ADD", ["sheet._$0_", "_control", "_userId"]],
      ["COPY", ["sheet._$0_", "_control", "_userId"], ["new-agent", "json", "userId"]],
      ["ADD", ["sheet._$0_", "_control", "_password"]],
      ["COPY", ["sheet._$0_", "_control", "_password"], ["new-agent", "json", "password"]],
      ["EDIT", ["sheet._$0_", "json", "_type"], "MTD-IT invitation-0"],
      ["COPY", ["sheet._$0_", "json", "clientId"], ["new-mtdit-user", "json", "nino"]],
      ["COPY", ["sheet._$0_", "json", "knownFact"], ["new-mtdit-user", "json", "individualDetails", "address", "postcode"]],
      ["ADD", ["sheet._$0_", "json", "clientIdType"]],
      ["ADD", ["sheet._$0_", "json", "clientType"]],
      ["EDIT", ["sheet._$0_", "json", "clientIdType"], "ni"],
      ["EDIT", ["sheet._$0_", "json", "clientType"], "personal"],
      ["SUBMIT", "sheet._$0_", "agent-auth-req"],
      ["VALIDATE", ["agent-auth-req", "_control", "_response"], 201],
      ["GOTO", "END"],
    ]
  },

  "Accept Request": {
    "setup": { "include": "tests/example/agent-authorisation-test-support-api.1.0._agent-authorisation-test-support_invitations_{invitationId}-put.example.py" },
    "press": [
      ["CALL", "setup"],
      ["GENSHEET", "sheet._$0_"],
      ["COPY", ["sheet._$0_", "_parameters", "invitationId"], ["agent-auth-req", "json", "invitationId"], "value.split('/')[-1]"],
      ["SUBMIT", "sheet._$0_", "agent-auth-response"],
      ["VALIDATE", ["agent-auth-response", "_control", "_response"], 204],
      ["GOTO", "END"]
    ]
  },

  # Make a request as agent for the user to confirm we're authorised
  "Agent Request for user": {
    "setup": { "include": "tests/example/individual-calculations-api.8.0._individuals_calculations_{nino}_self-assessment_{taxYear}_{calculationId}-get.example.py" },
    "press": [
      ["CALL", "setup"],
      ["GENSHEET", "sheet._$0_"],
      ["COPY", ["sheet._$0_", "_parameters", "nino"], ["new-mtdit-user", "json", "nino"]],
      ["ADD", ["sheet._$0_", "_control", "arn"]],
      ["COPY", ["sheet._$0_", "_control", "arn"], ["new-agent", "json", "agentServicesAccountNumber"]],
      ["COPY", ["sheet._$0_", "_control", "_username"], ["new-agent", "json", "userId"]],
      ["ADD", ["sheet._$0_", "_control", "_userId"]],
      ["COPY", ["sheet._$0_", "_control", "_userId"], ["new-agent", "json", "userId"]],
      ["ADD", ["sheet._$0_", "_control", "_password"]],
      ["COPY", ["sheet._$0_", "_control", "_password"], ["new-agent", "json", "password"]],
      ["EDIT", ["sheet._$0_", "_parameters", "taxYear"], "2026-27"],
      ["ADD", ["sheet._$0_", "_parameters", "Gov-Test-Scenario"]],
      ["EDIT", ["sheet._$0_", "_parameters", "Gov-Test-Scenario"], "DYNAMIC"],
      ["SUBMIT", "sheet._$0_", "sheet-tax-calc"],
      ["VALIDATE", ["sheet-tax-calc", "_control", "_response"], 200],
      ["VALIDATE", ["sheet-tax-calc", "json", "_type"], "TY 2026-27 onwards-3"],
      ["VALIDATE", ["sheet-tax-calc", "json", "inputs", "personalInformation", "studentLoanPlan", "0", "planType"], "plan1"],
      ["VALIDATE", ["sheet-tax-calc", "json", "inputs", "personalInformation", "class2VoluntaryContributions"], True],
      ["VALIDATE", ["sheet-tax-calc", "json", "inputs", "personalInformation", "uniqueTaxpayerReference"], "1234567890"],
      ["VALIDATE", ["sheet-tax-calc", "json", "calculation", "endOfYearEstimate", "totalAllowancesAndDeductions"], 5311],
      ["VALIDATE", ["sheet-tax-calc", "json", "inputs", "constructionIndustryScheme", "0", "periodData", "0", "deductionAmount"], 5000.99],
      ["GOTO", "END"]
    ]
  },
}
