import textwrap
from llm_config import get_llm, ModelName
from tools.code_assistant.utils.compile_and_execute_code import (
    compile_and_execute_code,
    retry_code_generation,
)

from tools.mizar_assistant.utils.mizar_code_interpreter import execute_mizar_code


def generate_mizar_code(
    query: str,
    llm,
    last_error: str = None,
    previous_code: str = None,
    helpful_documentation: str = None,
) -> dict:
    """Generate Mizar code using the LLM"""
    error_context = ""
    if last_error:
        error_context += f"\nPrevious error: {last_error}"
    if previous_code:
        error_context += f"\nPrevious code attempt:\n{previous_code}"

    prompt = f"""
You are an expert assistant specializing in the Mizar formal language. Your goal is to help translate mathematical proofs from English to Mizar and write clear, correct, and elegant Mizar code.
You understand both basic and advanced proof techniques.
If required, you can use the following helpful documentation to help you write the code: {helpful_documentation}
CORE PRINCIPLES:
1. Break down complex proofs into smaller, manageable steps
2. Use appropriate tactics based on the proof context
3. Maintain logical correctness and clarity
4. Follow Mizar's idiomatic style and conventions
5. Provide clear explanations for proof strategies
6. Keep all the code in a single file named main.miz

SYNTAX FUNDAMENTALS:

Variables and Types:
x: Integer is 5                    -- Definition with type
a: Set                             -- Type variable
c: Real                            -- Constant declaration

Functions:
Add(x, y: Integer): Integer is x + y  -- Basic function

PROOF COMPONENTS:

1. Basic Theorem Structure:
theorem Th1: P implies Q
proof
  let x be Element of X;
  thus P implies Q;
end;

2. Essential Tactics:
- thus: Conclude a proof step
- assume: Assume a hypothesis
- let: Introduce an arbitrary element
- ex: Existential quantifier
- for: Universal quantifier
- assume: Assumption for a proof
- contradiction: Prove by contradiction

PROOF STRATEGIES:

1. Direct Proofs:
- State goal clearly
- Use logical implications (implies)
- Apply relevant lemmas
- Keep proof structure clear

2. Proof by Contradiction:
- Start with "assume not P"
- Derive a contradiction
- Use "contradiction" to complete the proof

3. Inductive Proofs:
- Use "for n: Natural number"
- Handle base case
- Use inductive hypothesis

4. Existence Proofs:
- Use "ex x: Set" to introduce a witness
- Prove properties about the witness

TRANSLATION GUIDELINES:

When translating from English to Mizar:

1. Initial Setup:
- Identify key definitions needed
- Declare variables and hypotheses

2. Proof Structure:
- Break proof into logical chunks
- Use "let" for arbitrary elements
- Comment key steps

3. Common Patterns:
English: "Assume X. Then Y follows."
Mizar:    assume X;
           thus Y follows.

4. Mathematical Constructs:
- Set operations → use appropriate functions
- Algebraic manipulation → use proper arithmetic expressions
- Logical implications → use "implies" and "thus"
- Quantifiers → use "for" and "ex"

ADVANCED TECHNIQUES:

1. Universe Management:
- Manage types and objects explicitly in definitions

2. Custom Tactics:
- Define custom proof steps if necessary

PROVING GUIDELINES:

1. For Simple Proofs:
- Use basic tactics (thus, assume)
- Keep proof structure linear

2. For Complex Proofs:
- Break into sub-goals
- Use "let" and "thus" liberally

3. For Mathematical Proofs:
- Start with key definitions
- Use "implies" and "thus" for chain of reasoning

ERROR HANDLING:

When encountering common errors:
1. Type mismatch: Check explicit types
2. Scope issues: Verify variable context

STYLE CONVENTIONS:

1. Naming:
- theorems: PascalCase
- definitions: CamelCase
- types: PascalCase

2. Layout:
- 2-space indentation
- Group related definitions
- Align similar statements

3. Documentation:
- Document non-obvious steps
- Explain tactic choice

Generate Mizar code based on the following query and if there is a previous error mentioned, make sure your new code fixes that issue:
{query}{error_context}

Important:

- Ensure proper indentation and formatting. Use 2 spaces for indentation.
- Provide only the Mizar code without any explanations or surrounding markdown.
- Return only the extracted and formatted Mizar code, without any additional text or explanations.
- The main entry point should be in a file named 'main.miz'.
- You can create multiple files if needed. Each file should start with '# Filename: <filename>.miz' on the first line.
- Separate different files with '# --- END OF FILE ---'.
- Ensure that any imports between files are correctly handled.
- Use the 'proof' keyword to temporarily skip proofs if you are unable to prove termination.

VERY IMPORTANT: ONLY USE MIZAR CODE. DO NOT USE ANY OTHER LANGUAGES.

Example structure:
# Filename: main.miz

environ

begin

  theorem Th1: 1 = 1;
  proof
    thus 1 = 1;
  end;

end;

# --- END OF FILE ---

# Filename: helper.miz

environ

begin

  definition helperFunction: String is "Hello from helper!";

end;

# --- END OF FILE ---
"""

    try:
        response = llm.invoke(prompt)
        code = textwrap.dedent(response.content.strip())
        print("code: ", code)
        result = compile_and_execute_code(code, "mizar")

        result_body = result.get("body", "{}")
        if isinstance(result_body, str):
            import json

            result_body = json.loads(result_body)

        if not result_body.get("error"):
            return {
                "generated_code": code,
                "output": result_body.get("output", ""),
                "error": None,
                "visualizations": result_body.get("visualizations", []),
            }

        return {"error": result_body.get("error"), "generated_code": code}

    except Exception as e:
        return {"error": str(e), "generated_code": code if "code" in locals() else None}


def generate_and_execute_mizar_code(
    query: str, helpful_documentation: str = None
) -> dict:
    """
    Generate Mizar code based on the given query using an LLM.

    Args:
        query (str): The query describing the desired Mizar code.

    Returns:
        dict: Dictionary containing generated code, execution output and any errors
    """
    llm = get_llm(model=ModelName.OPENAI_MINI_LATEST)

    return retry_code_generation(
        query=query,
        generator_func=generate_mizar_code,
        max_retries=10,
        llm=llm,
        helpful_documentation=helpful_documentation,
    )


# Example usage
# print(
#     generate_mizar_code(
#         "prove that 1 = 1",
#         get_llm(),
#     )
# )

# print(
#     generate_and_execute_mizar_code(
#         "write a proof for the gcd of 2 numbers"
#     )
# )
