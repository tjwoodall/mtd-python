{
  "include": ["tests/include/create-mtdit-user.py", ],

  "press": [
    ["CALL", "Get test mtdit user", "mtdit-user-0"],
    ["CALL", "Request1", "_$0_"],
    ["CALL", "Request2", "_$0_"],
    ["GOTO", "END"]
  ],

  "Request1": {
    "setup": { "include": "tests/example/software-test-api.1.0._test-post.example.py" },
    "press": [
      ["CALL", "setup"],
      ["GENSHEET", "Request1._$1_"],

      ["COPY", ["Request1._$1_", "json", "str"], ["mtdit-user-0", "json", "nino"]],

      ["EDIT", ["Request1._$1_", "json", "nullableint"], None],

      ["ADD", ["Request1._$1_", "json", "newstr"]],
      ["EDIT", ["Request1._$1_", "json", "newstr", "_type"], "str/-0"],
      ["EDIT", ["Request1._$1_", "json", "newstr"], "ni"],

      ["ADD", ["Request1._$1_", "json", "newint"]],
      ["EDIT", ["Request1._$1_", "json", "newint", "_type"], "int/-1"],
      ["EDIT", ["Request1._$1_", "json", "newint"], 1],

      ["ADD", ["Request1._$1_", "json", "newfloat"]],
      ["EDIT", ["Request1._$1_", "json", "newfloat", "_type"], "float/-2"],
      ["EDIT", ["Request1._$1_", "json", "newfloat"], 2.0],

      ["ADD", ["Request1._$1_", "json", "newbool"]],
      ["EDIT", ["Request1._$1_", "json", "newbool", "_type"], "bool/-3"],
      ["EDIT", ["Request1._$1_", "json", "newbool"], False],

      ["ADD", ["Request1._$1_", "json", "newnull"]],
      ["EDIT", ["Request1._$1_", "json", "newnull", "_type"], "null/-4"],

      ["ADD", ["Request1._$1_", "json", "newobject"]],
      ["EDIT", ["Request1._$1_", "json", "newobject", "_type"], "object/additional-5"],

      ["ADD", ["Request1._$1_", "json", "newobject", "str"]],
      ["EDIT", ["Request1._$1_", "json", "newobject", "str", "_type"], "str/-0"],
      ["EDIT", ["Request1._$1_", "json", "newobject", "str"], "val1"],

      ["ADD", ["Request1._$1_", "json", "newobject", "int"]],
      ["EDIT", ["Request1._$1_", "json", "newobject", "int", "_type"], "int/-1"],
      ["EDIT", ["Request1._$1_", "json", "newobject", "int"], 1],

      ["ADD", ["Request1._$1_", "json", "newobject", "float"]],
      ["EDIT", ["Request1._$1_", "json", "newobject", "float", "_type"], "float/-2"],
      ["EDIT", ["Request1._$1_", "json", "newobject", "float"], 2.0],

      ["ADD", ["Request1._$1_", "json", "newobject", "bool"]],
      ["EDIT", ["Request1._$1_", "json", "newobject", "bool", "_type"], "bool/-3"],
      ["EDIT", ["Request1._$1_", "json", "newobject", "bool"], False],

      ["ADD", ["Request1._$1_", "json", "newobject", "null"]],
      ["EDIT", ["Request1._$1_", "json", "newobject", "null", "_type"], "null/-4"],

      ["ADD", ["Request1._$1_", "json", "newobject", "object"]],

      ["EDIT", ["Request1._$1_", "json", "newobject", "object", "_type"], "object/additional-5"],

      ["ADD", ["Request1._$1_", "json", "newobject", "list"]],
      ["EDIT", ["Request1._$1_", "json", "newobject", "list", "_type"], "list/anything-6"],

      ["ADD", ["Request1._$1_", "json", "newlist"]],
      ["EDIT", ["Request1._$1_", "json", "newlist", "_type"], "list/anything-6"],
      ["ADD", ["Request1._$1_", "json", "newlist", "0"]],
      ["EDIT", ["Request1._$1_", "json", "newlist", "0", "_type"], "str/-0"],
      ["EDIT", ["Request1._$1_", "json", "newlist", "0"], "string-in-array"],

      ["ADD", ["Request1._$1_", "json", "newlist", "0"]],
      ["EDIT", ["Request1._$1_", "json", "newlist", "0", "_type"], "int/-1"],
      ["EDIT", ["Request1._$1_", "json", "newlist", "0"], 3],

      ["ADD", ["Request1._$1_", "json", "newlist", "0"]],
      ["EDIT", ["Request1._$1_", "json", "newlist", "0", "_type"], "float/-2"],
      ["EDIT", ["Request1._$1_", "json", "newlist", "0"], 4.4],

      ["ADD", ["Request1._$1_", "json", "newlist", "0"]],
      ["EDIT", ["Request1._$1_", "json", "newlist", "0", "_type"], "bool/-3"],
      ["EDIT", ["Request1._$1_", "json", "newlist", "0"], True],

      ["ADD", ["Request1._$1_", "json", "newlist", "0"]],
      ["EDIT", ["Request1._$1_", "json", "newlist", "0", "_type"], "null/-4"],

      ["ADD", ["Request1._$1_", "json", "newlist", "0"]],
      ["EDIT", ["Request1._$1_", "json", "newlist", "0", "_type"], "object/additional-5"],

      ["ADD", ["Request1._$1_", "json", "newlist", "0"]],
      ["EDIT", ["Request1._$1_", "json", "newlist", "0", "_type"], "list/anything-6"],

      ["SUBMIT", "Request1._$1_", "Response1._$1_"],
      ["PRINT", "Response1._$1_"],
      ["VALIDATE", ["Response1._$1_", "_control", "_response"], 200],
      ["VALIDATE", ["Request1._$1_", "json"], ["Response1._$1_", "json"]],
      ["VALIDATE", ["Request1._$1_", "json"],
        {
          'str': 'GA247981D', # This might change so we force value below
          'nullablestr': 'nulstrtxt',
          'int': 1,
          'nullableint': None,
          'number': 3.0,
          'nullablenumber': 4.0,
          'bool': True,
          'nullablebool': False,
          'object': {'str': 'objstrtxt'},
          'nullableobject': {'str': 'nulobjstrtxt'},
          'array': ['arrstrtxt'],
          'nullablearray': [
            'nularrstrtxt'
          ],
          'optstr': 'optstrtxt',
          'optnullablestr': 'optnulstrtxt',
          'optint': 11,
          'optnullableint': 12,
          'optnumber': 13.0,
          'optnullablenumber': 14.0,
          'optbool': True,
          'optnullablebool': False,
          'optobject': {'str': 'optobjstrtxt'},
          'optnullableobject': {'str': 'optnulobjstrtxt'},
          'optarray': ['optarrstrtxt'],
          'optnullablearray': ['optnularrstrtxt'],
          'newstr': 'ni',
          'newint': 1,
          'newfloat': 2.0,
          'newbool': False,
          'newnull': None,
          'newobject': {
            'str': 'val1',
            'int': 1,
            'float': 2.0,
            'bool': False,
            'null': None,
            'object': {},
            'list': []
          },
          'newlist': [
            [],
            {},
            None,
            True,
            4.4,
            3,
            'string-in-array'
          ]
        },
        "(value.update({'str': 'GA247981D'}), value)[-1]"
      ],

       ["GOTO", "END"],
    ]
  },

  "Request2": {
    "setup": { "include": "tests/example/software-test-api.1.0._test-post.example.py" },
    "validate": {
      "press": [
        ["VALIDATE", ["Request1._$1_", "json", "newobject", "_type"], "object/additional-5"],
        ["VALIDATE", ["Request1._$1_", "json", "newobject"],
            {
              'str': 'val1',
              'int': 1,
              'float': 2.0,
              'bool': False,
              'null': None,
              'object': {},
              'list': []
            }
        ],

        # Regular types return the data, except arrays which return the length.
        # Use _count to get the array size
        # Arrays are returned as a dict with key _value
        ["VALIDATE", ["Request1._$1_", "json", "str"], "GA247981D"],
        ["VALIDATE", ["Request1._$1_", "json", "int"], 1],
        ["VALIDATE", ["Request1._$1_", "json", "number"], 3.0],
        ["VALIDATE", ["Request1._$1_", "json", "bool"], True],
        ["VALIDATE", ["Request1._$1_", "json", "nullableint"], None],
        ["VALIDATE", ["Request1._$1_", "json", "object"], {'str': 'objstrtxt'}],
        ["VALIDATE", ["Request1._$1_", "json", "array", "_count"], 1],
        ["VALIDATE", ["Request1._$1_", "json", "array"], {'_value':['arrstrtxt']}],

        # Use _type to get the select key 
        ["VALIDATE", ["Request1._$1_", "json", "newobject", "str", "_type"], "str/-0"],
        ["VALIDATE", ["Request1._$1_", "json", "newobject", "int", "_type"], "int/-1"],
        ["VALIDATE", ["Request1._$1_", "json", "newobject", "float", "_type"], "float/-2"],
        ["VALIDATE", ["Request1._$1_", "json", "newobject", "bool", "_type"], "bool/-3"],
        ["VALIDATE", ["Request1._$1_", "json", "newobject", "null", "_type"], "null/-4"],
        ["VALIDATE", ["Request1._$1_", "json", "newobject", "object", "_type"], "object/additional-5"],
        ["VALIDATE", ["Request1._$1_", "json", "newobject", "list", "_type"], "list/anything-6"],

        ["VALIDATE", ["Request1._$1_", "json", "newobject", "str"], "val1"],
        ["VALIDATE", ["Request1._$1_", "json", "newobject", "int"], 1],
        ["VALIDATE", ["Request1._$1_", "json", "newobject", "float"], 2.0],
        ["VALIDATE", ["Request1._$1_", "json", "newobject", "bool"], False],
        ["VALIDATE", ["Request1._$1_", "json", "newobject", "null"], None],
        ["VALIDATE", ["Request1._$1_", "json", "newobject", "object"], {}],
        ["VALIDATE", ["Request1._$1_", "json", "newobject", "list", "_count"], 0 ],
        ["VALIDATE", ["Request1._$1_", "json", "newobject", "list"], {"_value":[]} ],

        ["GOTO", "END"]
      ]
    },
    "press": [
      ["CALL", "setup"],
      ["CALL", "validate", "_$1_"],

      ["GENSHEET", "Request2._$1_"],
      ["COPY", ["Request2._$1_", "json"], ["Request1._$1_", "json"]],
      ["EDIT", ["Request2._$1_", "json", "newobject", "list"], [ "a", "b", "c" ]],
      ["EDIT", ["Request2._$1_", "json", "newlist", 0], [ "d", "e", "f" ]],
      ["EDIT", ["Request2._$1_", "json", "newlist", 6], [ "d", "e", "f" ]],

      ["SUBMIT", "Request2._$1_", "Response2._$1_"],
      ["PRINT", "Response2._$1_"],
      ["VALIDATE", ["Response2._$1_", "_control", "_response"], 200],
      ["VALIDATE", ["Request2._$1_", "json"], ["Response2._$1_", "json"]],

      ["VALIDATE", ["Request2._$1_", "json", "newobject", "list", "_count"], 3],
      ["VALIDATE", ["Request2._$1_", "json", "newobject", "list"], {"_value": ['a', 'b', 'c']}],


#      ["EDIT", ["Request2._$1_", "json", "newobject"],
#          {
#            'str': 'val1',
#            'int': 1,
#            'float': 2.0,
#            'bool': False,
#            'null': None,
#            'object': {},
#            'list': [ 'a', 'b', 'c' ]
#          }
#      ],
#
#      ["CALL", "validate", "_$1_"],
#
#      ["COPY", ["Request2._$1_", "json", "newobject", "str"], ["Request2._$1_", "json", "newobject", "str"]],
#      ["COPY", ["Request2._$1_", "json", "newobject", "int"], ["Request2._$1_", "json", "newobject", "str"]],
#      ["COPY", ["Request2._$1_", "json", "newobject", "float"], ["Request2._$1_", "json", "newobject", "str"]],
#      ["COPY", ["Request2._$1_", "json", "newobject", "bool"], ["Request2._$1_", "json", "newobject", "str"]],
#      ["COPY", ["Request2._$1_", "json", "newobject", "null"], ["Request2._$1_", "json", "newobject", "str"]],
#      ["COPY", ["Request2._$1_", "json", "newobject", "object"], ["Request2._$1_", "json", "newobject", "str"]],
#      ["COPY", ["Request2._$1_", "json", "newobject", "list"], ["Request2._$1_", "json", "newobject", "str"]],
#
#      ["PRINT", "Request2._$1_"],

#      ["VALIDATE", ["Request2._$1_", "json"],
#        {
#          'str': 'GA247981D', # This might change so we force value below
#          'nullablestr': 'nulstrtxt',
#          'int': 1,
#          'nullableint': 2,
#          'number': 3.0,
#          'nullablenumber': 4.0,
#          'bool': True,
#          'nullablebool': False,
#          'object': {'str': 'objstrtxt'},
#          'nullableobject': {'str': 'nulobjstrtxt'},
#          'array': ['arrstrtxt'],
#          'nullablearray': [
#            'nularrstrtxt'
#          ],
#          'optstr': 'optstrtxt',
#          'optnullablestr': 'optnulstrtxt',
#          'optint': 11,
#          'optnullableint': 12,
#          'optnumber': 13.0,
#          'optnullablenumber': 14.0,
#          'optbool': True,
#          'optnullablebool': False,
#          'optobject': {'str': 'optobjstrtxt'},
#          'optnullableobject': {'str': 'optnulobjstrtxt'},
#          'optarray': ['optarrstrtxt'],
#          'optnullablearray': ['optnularrstrtxt'],
#          'newstr': 'ni',
#          'newint': 1,
#          'newfloat': 2.0,
#          'newbool': False,
#          'newnull': None,
#          'newobject': {
#            'str': 'val1',
#            'int': 1,
#            'float': 2.0,
#            'bool': False,
#            'null': None,
#            'object': {},
#            'list': []
#          },
#          'newlist': [
#            [],
#            {},
#            None,
#            True,
#            4.4,
#            3,
#            'string-in-array'
#          ]
#        },
#        "(value.update({'str': 'GA247981D'}), value)[-1]"
#      ],
      ["GOTO", "END"],
    ]
  },
}
