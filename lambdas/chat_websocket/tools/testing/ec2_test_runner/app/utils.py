def print_summary(results: Dict):
    """Prints a summary of the test results."""
    print("\nTest Summary:")
    print(f"Total Steps: {results['summary']['total_steps']}")
    print(f"Passed: {results['summary']['passed']}")
    print(f"Failed: {results['summary']['failed']}")
