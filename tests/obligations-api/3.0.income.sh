#!/bin/bash

get_config_file() {
TYPEOFBUSINESS=$1
BUSINESSID=$2
FROMDATE=$3
TODATE=$4
STATUS=$5

cat << 'EOF'
{
  "description": "Test obligations api",
  "schema": "artifacts/webscrape.json",
  "config": "tests/test.db",
  "include": [],

  "Retrieve Income Obligations": {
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

EOF

if [[ -z $TYPEOFBUSINESS ]]; then
        echo '["DELETE", ["sheet._$0_", "_parameters", "typeOfBusiness"]],'
else
        echo '["EDIT", ["sheet._$0_", "_parameters", "typeOfBusiness"], "'$TYPEOFBUSINESS'"],'
fi
if [[ -z $BUSINESSID ]]; then
        echo '["DELETE", ["sheet._$0_", "_parameters", "businessId"]],'
else
        echo '["EDIT", ["sheet._$0_", "_parameters", "businessId"], "'$BUSINESSID'"],'
fi
if [[ -z $FROMDATE ]]; then
        echo '["DELETE", ["sheet._$0_", "_parameters", "fromDate"]],'
else
        echo '["EDIT", ["sheet._$0_", "_parameters", "fromDate"], "'$FROMDATE'"],'
fi
if [[ -z $TODATE ]]; then
        echo '["DELETE", ["sheet._$0_", "_parameters", "toDate"]],'
else
        echo '["EDIT", ["sheet._$0_", "_parameters", "toDate"], "'$TODATE'"],'
fi
if [[ -z $STATUS ]]; then
        echo '["DELETE", ["sheet._$0_", "_parameters", "status"]],'
else
        echo '["EDIT", ["sheet._$0_", "_parameters", "status"], "'$STATUS'"],'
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
      ["CALL", "Retrieve Income Obligations"],

      ["GOTO", "END"]
    ]
  }
}
EOF
}

if [[ $# -ne 5 ]]; then
  echo "Usage: $0 <typeOfBusiness> <businessId> <fromDate> <toDate> <status open/fulfilled/both>"
  exit 1
fi

status=$5
case $status in
  open|fulfilled) ;;
  both) status= ;;
  *)
    echo "Unknown status '$status'"
    exit 1
    ;;
esac

#tools/test-outbound-edits.py --debug <( get_config_file "$1" "$2" "$3" "$4" "$status" )
tools/test-outbound-edits.py --json <( get_config_file "$1" "$2" "$3" "$4" "$status" )
#tools/test-outbound-edits.py <( get_config_file "$1" "$2" "$3" "$4" "$status" )

