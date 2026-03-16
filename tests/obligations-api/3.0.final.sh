#!/bin/bash

get_config_file() {
TY=$1
STATUS=$2

cat << 'EOF'
{
  "description": "Test obligations api",
  "schema": "artifacts/webscrape.json",
  "config": "tests/test.db",
  "include": [],

  "Retrieve Final Obligations": {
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

EOF

if [[ -z $STATUS ]]; then
        echo '["DELETE", ["sheet._$0_", "_parameters", "status"]],'
else
        echo '["EDIT", ["sheet._$0_", "_parameters", "status"], "'$STATUS'"],'
fi
if [[ -z $TY ]]; then
        echo '["DELETE", ["sheet._$0_", "_parameters", "taxYear"]],'
else
        echo '["EDIT", ["sheet._$0_", "_parameters", "taxYear"], "'$TY'"],'
fi
cat << 'EOF'
  # Check the Dynamic Got-Test-Scenario
        ["ADD", ["sheet._$0_", "_parameters", "Gov-Test-Scenario"]],
        ["EDIT", ["sheet._$0_", "_parameters", "Gov-Test-Scenario"], "DYNAMIC"],

  # Get the dynamic responses
        ["NOTE", "These run with the DYNAMIC Gov-Test-Scenario setting"],

        ["CALL", "CannedResponse", "sheet._$0_"],

  #TODO - also set status query parameter open/fulfilled (missing means both)

        ["GOTO", "END"]
      ]
    },

    "CannedResponse": {
      # $1 response sheet

      "press": [
        ["SUBMIT", "_$1_", "sheet-info._$0_"],
        ["VALIDATE", ["sheet-info._$0_", "_control", "_response"], 200],
        ["PRINT", "sheet-info._$0_"],
        ["GOTO", "END"]
      ]
    },
  },

  "START": {
    "press": [
# gov-test canned responses
      ["CALL", "Retrieve Final Obligations"],

      ["GOTO", "END"]
    ]
  }
}
EOF
}

if [[ $# -ne 2 ]]; then
  echo "Usage: $0 <tax year> <status open/fulfilled/both>"
  exit 1
fi

status=$2
case $status in
  open|fulfilled) ;;
  both) status= ;;
  *)
    echo "Unknown status '$status'"
    exit 1
    ;;
esac

#tools/test-outbound-edits.py --debug <( get_config_file "$1" "$status" )
tools/test-outbound-edits.py --json <( get_config_file "$1" "$status" )
#tools/test-outbound-edits.py <( get_config_file "$1" "$status" )

