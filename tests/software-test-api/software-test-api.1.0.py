{
  "include": ["tests/include/create-mtdit-user.py", ],

  "press": [
    ["CALL", "Get test mtdit user", "mtdit-user-0"],
    ["CALL", "Request1", "_$0_"],
#    ["CALL", "Request2", "_$0_"],
    ["GOTO", "END"]
  ],

  "Request1": {
    "setup": { "include": "tests/example/software-test-api.1.0._test-post.example.py" },
    "press": [
      ["CALL", "setup"],
      ["GENSHEET", "Request1._$1_"],

      ["COPY", ["Request1._$1_", "json", "str"], ["mtdit-user-0", "json", "nino"]],

#      ["EDIT", ["Request1._$1_", "json", "knownFact"], "str/-0"],
#      ["EDIT", ["Request1._$1_", "json", "knownFact", "_value"], "SW1A 0AA"],

#      ["ADD", ["Request1._$1_", "json", "str"]],
#      ["EDIT", ["Request1._$1_", "json", "str"], "str/-0"],
#      ["EDIT", ["Request1._$1_", "json", "str", "_value"], "ni"],
#
#      ["ADD", ["Request1._$1_", "json", "int"]],
#      ["EDIT", ["Request1._$1_", "json", "int"], "int/-1"],
#      ["EDIT", ["Request1._$1_", "json", "int", "_value"], 1],
#
#      ["ADD", ["Request1._$1_", "json", "float"]],
#      ["EDIT", ["Request1._$1_", "json", "float"], "float/-2"],
#      ["EDIT", ["Request1._$1_", "json", "float", "_value"], 2.0],
#
#      ["ADD", ["Request1._$1_", "json", "bool"]],
#      ["EDIT", ["Request1._$1_", "json", "bool"], "bool/-3"],
#      ["EDIT", ["Request1._$1_", "json", "bool", "_value"], False],
#
#      ["ADD", ["Request1._$1_", "json", "null"]],
#      ["EDIT", ["Request1._$1_", "json", "null"], "null/-4"],
#
#      ["ADD", ["Request1._$1_", "json", "object"]],
#      ["EDIT", ["Request1._$1_", "json", "object"], "object/additional-5"],
#
#      ["ADD", ["Request1._$1_", "json", "object", "_value", "str"]],
#      ["EDIT", ["Request1._$1_", "json", "object", "_value", "str"], "str/-0"],
#      ["EDIT", ["Request1._$1_", "json", "object", "_value", "str", "_value"], "val1"],
#
#      ["ADD", ["Request1._$1_", "json", "object", "_value", "int"]],
#      ["EDIT", ["Request1._$1_", "json", "object", "_value", "int"], "int/-1"],
#      ["EDIT", ["Request1._$1_", "json", "object", "_value", "int", "_value"], 1],
#
#      ["ADD", ["Request1._$1_", "json", "object", "_value", "float"]],
#      ["EDIT", ["Request1._$1_", "json", "object", "_value", "float"], "float/-2"],
#      ["EDIT", ["Request1._$1_", "json", "object", "_value", "float", "_value"], 2.0],
#
#      ["ADD", ["Request1._$1_", "json", "object", "_value", "bool"]],
#      ["EDIT", ["Request1._$1_", "json", "object", "_value", "bool"], "bool/-3"],
#      ["EDIT", ["Request1._$1_", "json", "object", "_value", "bool", "_value"], False],
#
#      ["ADD", ["Request1._$1_", "json", "object", "_value", "null"]],
#      ["EDIT", ["Request1._$1_", "json", "object", "_value", "null"], "null/-4"],
#
#      ["ADD", ["Request1._$1_", "json", "object", "_value", "object"]],
#
#      ["EDIT", ["Request1._$1_", "json", "object", "_value", "object"], "object/additional-5"],
#
#      ["ADD", ["Request1._$1_", "json", "object", "_value", "list"]],
#      ["EDIT", ["Request1._$1_", "json", "object", "_value", "list"], "list/anything-6"],
#
#      ["ADD", ["Request1._$1_", "json", "list"]],
#      ["EDIT", ["Request1._$1_", "json", "list"], "list/anything-6"],
#      ["ADD", ["Request1._$1_", "json", "list", "_value", "0"]],
#      ["EDIT", ["Request1._$1_", "json", "list", "_value", "0"], "str/-0"],
#      ["EDIT", ["Request1._$1_", "json", "list", "_value", "0", "_value"], "string-in-array"],
#
#      ["ADD", ["Request1._$1_", "json", "list", "_value", "0"]],
#      ["EDIT", ["Request1._$1_", "json", "list", "_value", "0"], "int/-1"],
#      ["EDIT", ["Request1._$1_", "json", "list", "_value", "0", "_value"], 3],
#
#      ["ADD", ["Request1._$1_", "json", "list", "_value", "0"]],
#      ["EDIT", ["Request1._$1_", "json", "list", "_value", "0"], "float/-2"],
#      ["EDIT", ["Request1._$1_", "json", "list", "_value", "0", "_value"], 4.4],
#
#      ["ADD", ["Request1._$1_", "json", "list", "_value", "0"]],
#      ["EDIT", ["Request1._$1_", "json", "list", "_value", "0"], "bool/-3"],
#      ["EDIT", ["Request1._$1_", "json", "list", "_value", "0", "_value"], True],
#
#      ["ADD", ["Request1._$1_", "json", "list", "_value", "0"]],
#      ["EDIT", ["Request1._$1_", "json", "list", "_value", "0"], "null/-4"],
#
#      ["ADD", ["Request1._$1_", "json", "list", "_value", "0"]],
#      ["EDIT", ["Request1._$1_", "json", "list", "_value", "0"], "object/additional-5"],
#
#      ["ADD", ["Request1._$1_", "json", "list", "_value", "0"]],
#      ["EDIT", ["Request1._$1_", "json", "list", "_value", "0"], "list/anything-6"],

      ["SUBMIT", "Request1._$1_", "Response1._$1_"],
      ["PRINT", "Response1._$1_"],
      ["VALIDATE", ["Response1._$1_", "_control", "_response"], "200"],
      ["VALIDATE", ["Request1._$1_", "json"], ["Response1._$1_", "json"]],
#      ["VALIDATE", ["Request1._$1_", "json"],
#        {
#          'service': 'MTD-IT',
#          'clientId': 'GA247981D',
#          'knownFact': 'SW1A 0AA',
#          'str': 'ni',
#          'int': 1,
#          'float': 2.0,
#          'bool': False,
#          'null': None,
#          'object': {
#            'str': 'val1',
#            'int': 1,
#            'float': 2.0,
#            'bool': False,
#            'null': None,
#            'object': {},
#            'list': []
#          },
#          'list': [
#            [],
#            {},
#            None,
#            True,
#            4.4,
#            3,
#            'string-in-array'
#          ]
#        }
#      ],

       ["GOTO", "END"],
    ]
  },

  "Request2": {
    "setup": { "include": "tests/example/software-test-api.1.0._test-post.example.py" },
    "press": [
      ["CALL", "setup"],
      ["GENSHEET", "Request2._$1_"],
      ["EDIT", ["Request2._$1_", "json"],
        {
          'service': 'MTD-IT',
          'clientId': 'GA247981D',
          'knownFact': 'SW1A 0AA',
          'str': 'ni',
          'int': 1,
          'float': 2.0,
          'bool': False,
          'null': None,
          'object': {
            'str': 'val1',
            'int': 1,
            'float': 2.0,
            'bool': False,
            'null': None,
            'object': {},
            'list': []
          },
          'list': [
            [],
            {},
            None,
            True,
            4.4,
            3,
            'string-in-array'
          ]
        }
      ],
      ["EDIT", ["Request2._$1_", "json", "object", "list"], [ "a", "b", "c" ]],
#      ["EDIT", ["Request2._$1_", "json", "list", 0, "_value"], [ "d", "e", "f" ]],
      ["EDIT", ["Request2._$1_", "json", "list", 0], [ "d", "e", "f" ]],

      ["SUBMIT", "Request2._$1_", "Response2._$1_"],
      ["PRINT", "Response2._$1_"],
      ["VALIDATE", ["Response2._$1_", "_control", "_response"], "200"],
      ["VALIDATE", ["Request2._$1_", "json"], ["Response2._$1_", "json"]],

      ["VALIDATE", ["Request2._$1_", "json", "object"],
        {
          'str': 'val1',
          'int': 1,
          'float': 2.0,
          'bool': False,
          'null': None,
          'object': {},
          'list': ['a', 'b', 'c']
        }
      ],

      ["VALIDATE", ["Request2._$1_", "json", "object", "list"], 3],
      ["VALIDATE", ["Request2._$1_", "json", "object", "list", "_value"], {"_value": ['a', 'b', 'c']}],

      ["VALIDATE", ["Request2._$1_", "json"],
        {
          'service': 'MTD-IT',
          'clientId': 'GA247981D',
          'knownFact': 'SW1A 0AA',
          'str': 'ni',
          'int': 1,
          'float': 2.0,
          'bool': False,
          'null': None,
          'object': {
            'str': 'val1',
            'int': 1,
            'float': 2.0,
            'bool': False,
            'null': None,
            'object': {},
            'list': ['a', 'b', 'c']
          },
          'list': [
            ['d', 'e', 'f'],
            {},
            None,
            True,
            4.4,
            3,
            'string-in-array'
          ]
        }
      ],
      ["GOTO", "END"],
    ]
  },
}
