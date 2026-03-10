import fetch from "node-fetch";

async function testLeanCode(code, serverUrl = "http://localhost:8080") {
  try {
    const response = await fetch(`${serverUrl}/api/run`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ code }),
    });

    return await response.json();
  } catch (error) {
    console.error("Error:", error);
    return {
      success: false,
      error: error.message,
    };
  }
}

// Example usage
async function main() {
  // Simple example with Mathlib
  const simpleCode = `
 # Filename: Factorial.lean
import Mathlib.Logic.Basic

def factorial : Nat → Nat
    | 0 => 1
    | n + 1 => (n + 1) * factorial n
# --- END OF FILE ---

# Filename: Main.lean
import LeanProject.Factorial

def main : IO Unit := do
    IO.println s!"Factorial of 0 is {factorial 0}"
    IO.println s!"Factorial of 1 is {factorial 1}"
    IO.println s!"Factorial of 5 is {factorial 5}"
# --- END OF FILE ---
`;
  const simpleResult = await testLeanCode(simpleCode);
  console.log("\nResult:", JSON.stringify(simpleResult, null, 2));

  // More complex example with Mathlib
  if (simpleResult.success) {
    const complexCode = `
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Ring

-- Define a function to compute the sum of three numbers
def sum_three (a b c : ℝ) : ℝ := a + b + c

-- Test the function with some numbers
#eval toString (sum_three 1 2 3)  -- Should output 6

theorem add_comm_three_numbers (a b c : ℝ) : a + b + c = b + c + a := by
  rw [add_assoc]
  rw [add_comm (b + c) a]

-- Example usage with specific numbers
example : (2 : ℝ) + 3 + 4 = 3 + 4 + 2 := 
  add_comm_three_numbers 2 3 4

-- Another example using ring tactic
example (x y z : ℝ) : x*y + z*x = x*(y + z) := by
  ring

#eval "All theorems proved successfully!"
`;

    const complexResult = await testLeanCode(complexCode);
    console.log("\nResult:", JSON.stringify(complexResult, null, 2));
  }
}

console.log("Starting Lean code tests...\n");
main().catch(console.error);
