from typing import Optional
from langchain_core.tools import tool
from pydantic import Field
from langchain_core.runnables import RunnableConfig

from tools.code_assistant.utils.generate_and_execute_lean_code import (
    generate_and_execute_lean_code,
)


@tool
def generate_and_execute_lean_code_to_prove_solution_tool(
    theorem_statement: str = Field(
        description="Natural language statement of the mathematical theorem to prove. "
        "This tool MUST be used for ANY mathematical proof verification or solution proving.",
        example="Prove that for any natural numbers a and b, if a and b are even, then their sum is even.",
    ),
    additional_context: Optional[str] = Field(
        default=None,
        description="Any additional mathematical context, definitions, or lemmas that might be helpful.",
    ),
    config: RunnableConfig = None,
) -> dict:
    """
    PRIMARY TOOL for LEAN CODE GENERATION to prove mathematical theorems and expressions.

    This tool GENERATES LEAN CODE whenever:
    - Mathematical proofs need to be written (e.g. "Generate Lean code to prove p^q -> q^p")
    - Algebraic expressions require formal verification
    - Logical statements and theorems need Lean implementations
    - Complex mathematical reasoning needs to be encoded in Lean

    Do NOT use the general Lean code tool for proofs - use this specialized tool instead.

    Specifically designed for:
    - Mathematical theorem proving
    - Solution verification
    - Formal verification of mathematical statements
    - Rigorous mathematical proofs
    - Type-theoretic proofs

    Args:
        theorem_statement (str): Clear statement of the mathematical theorem to be proved
        additional_context (str, optional): Any helpful mathematical context, related theorems,
            or specific proof techniques to consider

    Returns:
        dict: Contains the generated Lean proof, verification results, and any
            visualization or intermediate steps in the proof process
    """
    # Construct a more focused prompt for mathematical proofs
    proof_description = f"""
    Prove the following mathematical theorem using Lean:
    
    Theorem: {theorem_statement}
    
    Additional Context:
    {additional_context}
    """

    print(
        "generate_and_execute_lean_code_to_prove_solution_tool called with theorem_statement: ",
        theorem_statement,
        " and additional_context: ",
        additional_context,
    )

    try:
        execution_result = generate_and_execute_lean_code(
            proof_description,
            helpful_documentation="https://leanprover.github.io/theorem_proving_in_lean4/",
        )
        print(
            "prove_mathematical_theorem_results: ",
            execution_result,
        )
        return {"execution_results": execution_result}
    except Exception as error:
        return {"error": f"Proof generation failed: {str(error)}"}


@tool
def generate_and_execute_lean_code_tool(
    code_description: str = Field(
        description="Natural language description of the Lean theorem or proof to generate. Use this tool for formal mathematical proofs and theorem proving tasks.",
        example="Prove that the sum of two even numbers is even using Lean theorem prover.",
    ),
    helpful_documentation: str = Field(
        description="Helpful documentation for the Lean code to generate.",
    ),
    config: RunnableConfig = None,
) -> dict:
    """
    Generates and executes Lean code for formal mathematical proofs and theorem proving.

    This tool should be used specifically for:
    - Mathematical theorem proving
    - Formal verification
    - Mathematical proofs
    - Type theory
    - Formal specifications

    Do NOT use this tool for general programming tasks.

    Args:
        code_description (str): Natural language description of the Lean theorem/proof
            to generate and verify.
        helpful_documentation (str): Any helpful documentation or context for the proof.

    Returns:
        dict: Contains either the generated proof and verification results, or error details
            if generation/verification failed.
    """
    print(
        "generate_and_execute_lean_code_tool called with code_description: ",
        code_description,
        " and helpful_documentation: ",
        helpful_documentation,
    )
    try:
        execution_result = generate_and_execute_lean_code(
            code_description, helpful_documentation
        )
        print(
            "generate_and_execute_lean_code_results: ",
            execution_result,
        )
        return {"execution_results": execution_result}
    except Exception as error:
        return {"error": f"Code generation failed: {str(error)}"}
