

    curl -X POST \
    http://ec2-54-163-42-243.compute-1.amazonaws.com:8080/api/run \
    -H 'Content-Type: application/json' \
    -d '{
      "code": "# Filename: main.lean\nimport MathlibLatest.Basic\n\ndef main : IO Unit := do\n  IO.println s!\"The factorial of 5 is {factorial 5}\"\n\n#eval main\n\n# --- END OF FILE ---\n\n# Filename: Basic.lean\ndef factorial (n : Nat) : Nat :=\n  match n with\n  | 0 => 1\n  | n + 1 => (n + 1) * factorial n\n\n# --- END OF FILE ---"
    }'
curl -X POST \
    http://localhost:8080/api/run \
    -H 'Content-Type: application/json' \
    -d lambdas/execute_lean/execute_lean_nodejs/server/event_lean.json

