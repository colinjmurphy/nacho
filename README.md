# 

# Misc

- There's a few different layers: different record types can have the same structure (i.e. identical field start and end positions) but different field names, field types (numeric
  vs alphameric), field inclusion requirements (mandatory vs required vs optional), and field formats (numbers representing a date vs a dollar amount). In all of these cases,
  except possibly field names, we need to use distinct dataclasses.

# TODO

- configurable validation (ignore, log, or raise exception for each type of error)
- consistent error handling, messages
- calculate/validate totals/hashes
- manage batch etc numbering
