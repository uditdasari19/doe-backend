import textwrap
from llm_config import get_llm,ModelName
from tools.code_assistant.utils.compile_and_execute_code import(
    compile_and_execute_code,
    retry_code_generation
)

def generate_coq_code(
    query: str,
    llm,
    last_error: str = None,
    previous_code: str = None,
    helpful_documentation: str = None,
) -> dict:
    """Generate Coq code using the LLM"""
    error_context = ""
    if last_error:
        error_context += f"\nPrevious error: {last_error}"
    if previous_code:
        error_context += f"\nPrevious code attempt:\n{previous_code}"

    prompt = f"""
You are an expert assistant specializing in the Coq theorem proving language. Your goal is to help translate mathematical proofs from English to Coq and write clear, correct, and elegant Coq code.
You understand both basic and advanced proof techniques.
If required you can use the following helpful documentation to help you write the code: {helpful_documentation}
CORE PRINCIPLES:
1. Break down complex proofs into smaller, manageable steps
2. Use appropriate tactics based on the proof context
3. Maintain type safety and handle universe levels correctly
4. Follow Coq's idiomatic style and conventions
5. Provide clear explanations for proof strategies
6. Keep all the code in a single file named Main.v 

SYNTAX FUNDAMENTALS:

Variables and Types:
Variable x : nat.                     (* Declaration with type *)
Definition myFunc (x y : nat) : nat := x + y.  (* Function definition *)

Inductive Types:
Inductive binTree (A : Type) : Type :=
  | leaf : A -> binTree A
  | node : binTree A -> binTree A -> binTree A.

Proof Components:
- Proofs are enclosed in `Proof` and `Qed`.
- Structured using tactics such as `apply`, `intro`, `induction`.

PROOF STRATEGIES:

1. Direct Proofs:
   - Start by stating assumptions with `intro`.
   - Use `apply` to apply known theorems or hypotheses.
   - Simplify using `simpl` and `reflexivity` for equalities.

2. Proof by Contradiction:
   - Use `assert` to assume a false statement, then derive a contradiction.

3. Inductive Proofs:
   - For proofs on recursive structures, use `induction`.
   - Base case is handled first, then inductive case.

TRANSLATION GUIDELINES:

When translating from English to Coq:

1. Setup:
   - Identify key definitions needed.
   - Use `Import` or `Require Import` for any necessary libraries.
   - Declare variables and hypotheses.

2. Proof Structure:
   - Break proof into logical chunks.
   - Use `assert` for intermediate steps.

3. Patterns:
   - "Assume X. Then Y follows." => `intro X; assert (Y := ...).`
   - "By theorem T, we know..." => `apply T.`

Important Imports:

Only provide Coq code without any explanations or markdown. The main entry point should be in a file named `Main.v`.

Example structure:
# Filename: Main.v

Definition main : unit := Print "Hello from Main!".

# --- END OF FILE ---

# Filename: Helper.v

Definition helperFunction : string := "Hello from helper!".

# --- END OF FILE ---
"""

    try:
        response = llm.invoke(prompt)
        code = textwrap.dedent(response.content.strip())
        print("code: ", code)
        result = compile_and_execute_code(code, "coq")

        result_body = result.get("body", "{}")

        if isinstance(result_body, str):
            import json
            result_body = json.loads(result_body)

        if not result_body.get("error"):
            generated_code_url = result_body.get("generated_code_url", "")
            return {
                "generated_code": code,
                "output": result_body.get("output", ""),
                "error": None,
                "visualizations": result_body.get("visualizations", []),
                "generated_code_url":generated_code_url
            }

        return {"error": result_body.get("error"), "generated_code": code}

    except Exception as e:
        return {"error": str(e), "generated_code": code if "code" in locals() else None}

def generate_and_execute_coq_code(
    query: str, helpful_documentation: str = None
) -> dict:
    llm = get_llm(model=ModelName.OPENAI_MINI_LATEST)


    return retry_code_generation(
        query=query,
        generator_func=generate_coq_code,
        max_retries=10,
        llm=llm,
        helpful_documentation=helpful_documentation,
    )
