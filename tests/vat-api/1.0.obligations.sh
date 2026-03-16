#!/bin/bash

get_config_file() {
FROMDATE=$1
TODATE=$2
STATUS=$3

cat << 'EOF'
{
  "description": "Test obligations api",
  "schema": "artifacts/webscrape.json",
  "config": "tests/test.db",
  "include": [],

  "Retrieve Income Obligations": {
    "include": ["tests/include/create-mtdvat-user.py", ],

    "press": [
      ["CALL", "Get test mtdvat user", "mtdvat-user-0"],

      ["CALL", "run", "mtdvat-user-0"],
      ["GOTO", "END"]
    ],

    "run": {
      # $1 user details sheet

      "setup": { "include": "tests/example/vat-api.1.0._organisations_vat_{vrn}_obligations-get.example.py", },
      "press": [
        ["CALL", "setup"],
        ["GENSHEET", "sheet._$0_"],
        ["COPY", ["sheet._$0_", "_control", "_username"], ["_$1_", "json", "userId"]],
        ["ADD", ["sheet._$0_", "_control", "_userId"]],
        ["COPY", ["sheet._$0_", "_control", "_userId"], ["_$1_", "json", "userId"]],
        ["ADD", ["sheet._$0_", "_control", "_password"]],
        ["COPY", ["sheet._$0_", "_control", "_password"], ["_$1_", "json", "password"]],

        ["COPY", ["sheet._$0_", "_parameters", "vrn"], ["_$1_", "json", "vrn"]],

EOF

if [[ -z $FROMDATE ]]; then
        echo '["DELETE", ["sheet._$0_", "_parameters", "from"]],'
else
        echo '["EDIT", ["sheet._$0_", "_parameters", "from"], "'$FROMDATE'"],'
fi
if [[ -z $TODATE ]]; then
        echo '["DELETE", ["sheet._$0_", "_parameters", "to"]],'
else
        echo '["EDIT", ["sheet._$0_", "_parameters", "to"], "'$TODATE'"],'
fi
if [[ -z $STATUS ]]; then
        echo '["DELETE", ["sheet._$0_", "_parameters", "status"]],'
else
        echo '["EDIT", ["sheet._$0_", "_parameters", "status"], "'$STATUS'"],'
fi
cat << 'EOF'
  # Check the Dynamic Got-Test-Scenario
#        ["ADD", ["sheet._$0_", "_parameters", "Gov-Test-Scenario"]],
#        ["EDIT", ["sheet._$0_", "_parameters", "Gov-Test-Scenario"], "DYNAMIC"],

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
#        ["VALIDATE", ["sheet-info._$0_", "_control", "_response"], "200"],
        ["PRINT", "sheet-info._$0_"],
        ["GOTO", "END"]
      ]
    },
  },

  "START": {
    "press": [
# gov-test canned responses
      ["CALL", "Retrieve Income Obligations"],

      ["GOTO", "END"]
    ]
  }
}
EOF
}

if [[ $# -ne 3 ]]; then
  echo "Usage: $0 <fromDate> <toDate> <status open/fulfilled/both>"
  exit 1
fi

status=$3
case $status in
  open) status=O ;;
  fulfilled) status=F ;;
  both) status= ;;
  buggy) status=B ;;
  *)
    echo "Unknown status '$status'"
    exit 1
    ;;
esac

#tools/test-outbound-edits.py --debug <( get_config_file "$1" "$2" "$status" )
tools/test-outbound-edits.py --json <( get_config_file "$1" "$2" "$status" )
#tools/test-outbound-edits.py <( get_config_file "$1" "$2" "$status" )

