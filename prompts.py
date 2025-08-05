"""
Prompt templates for the RAG pipeline.

This module contains structured prompt templates that guide the local LLM
to generate high-quality, educational code responses. Each prompt is designed
to work with different LLMs (DeepSeek, Mistral, CodeLLaMA) and includes
detailed instructions for consistent output.

The prompts follow a hierarchical approach:
1. Project Overview - High-level understanding
2. Task Breakdown - Modular component identification
3. Code Generation - Detailed implementation with explanations
"""

from typing import List, Dict, Any


def project_overview_prompt(user_input: str) -> str:
    """
    Generate a high-level project overview prompt.
    
    This prompt helps the LLM understand the overall goal and scope
    of the project before diving into implementation details.
    
    Args:
        user_input: The user's original request
        
    Returns:
        Formatted prompt for project overview generation
    """
    return f"""
You are an expert software architect and educator. Your task is to analyze the user's request and provide a clear, high-level overview of the project they want to build.

USER REQUEST: {user_input}

Please provide a comprehensive project overview that includes:

1. **Project Goal**: What is the main objective of this project?
2. **Core Features**: What are the essential features that need to be implemented?
3. **Technology Stack**: What programming languages, frameworks, or libraries would be most appropriate?
4. **Architecture Overview**: How should this project be structured (e.g., modular components, classes, functions)?
5. **Complexity Assessment**: Is this a beginner, intermediate, or advanced project?
6. **Learning Objectives**: What programming concepts will be demonstrated?

Format your response as a clear, structured overview that someone new to programming could understand.

Remember: Focus on the "what" and "why" before the "how". This overview will guide the detailed implementation later.
"""


def task_breakdown_prompt(user_input: str, project_overview: str) -> str:
    """
    Generate a task breakdown prompt for modular component identification.
    
    This prompt takes the project overview and breaks it down into
    manageable, modular components that can be implemented step by step.
    
    Args:
        user_input: The user's original request
        project_overview: The previously generated project overview
        
    Returns:
        Formatted prompt for task breakdown
    """
    return f"""
You are an expert software engineer specializing in modular design. Based on the project overview, break down the implementation into logical, manageable components.

PROJECT REQUEST: {user_input}

PROJECT OVERVIEW: {project_overview}

Your task is to create a detailed breakdown of the implementation steps:

1. **Component Identification**: List all the major components/modules needed
2. **Dependencies**: Show which components depend on others
3. **Implementation Order**: Suggest the best order to implement components
4. **File Structure**: Recommend how to organize the code files
5. **Testing Strategy**: How should each component be tested?

For each component, provide:
- **Name**: Clear, descriptive name
- **Purpose**: What this component does
- **Inputs**: What data/parameters it needs
- **Outputs**: What it produces
- **Complexity**: Simple/Medium/Advanced
- **Dependencies**: What other components it needs

Format your response as a structured breakdown that can guide step-by-step implementation.

Remember: Each component should be self-contained and testable. Think in terms of reusable, modular code.
"""


def code_generation_prompt(
    user_input: str, 
    project_overview: str, 
    task_breakdown: str, 
    component_name: str,
    retrieved_documents: List[Dict[str, Any]] = None
) -> str:
    """
    Generate code for a specific component with educational explanations.
    
    This is the core prompt that generates actual code. It includes:
    - Context from retrieved documents
    - Clear component specifications
    - Educational explanations for each part
    
    Args:
        user_input: The user's original request
        project_overview: The project overview
        task_breakdown: The task breakdown
        component_name: Name of the component to implement
        retrieved_documents: Relevant code snippets from the vector database
        
    Returns:
        Formatted prompt for code generation
    """
    # Prepare context from retrieved documents
    context_section = ""
    if retrieved_documents:
        context_section = "\n\nRELEVANT CODE EXAMPLES:\n"
        for i, doc in enumerate(retrieved_documents, 1):
            context_section += f"\n--- Example {i} ---\n"
            context_section += f"Source: {doc.get('metadata', {}).get('filename', 'Unknown')}\n"
            context_section += f"Content:\n{doc.get('content', '')}\n"
    
    return f"""
You are an expert Python developer and educator. Your task is to implement a specific component of a larger project, with detailed explanations for learning purposes.

PROJECT REQUEST: {user_input}

PROJECT OVERVIEW: {project_overview}

TASK BREAKDOWN: {task_breakdown}

COMPONENT TO IMPLEMENT: {component_name}

{context_section}

Please implement the {component_name} component with the following requirements:

1. **Complete Implementation**: Provide the full, working code for this component
2. **Educational Comments**: Add detailed comments explaining:
   - What each function/class does
   - Why certain design decisions were made
   - How this component fits into the larger project
   - Any important programming concepts demonstrated
3. **Best Practices**: Follow Python best practices (PEP 8, type hints, docstrings)
4. **Error Handling**: Include appropriate error handling and validation
5. **Testing**: Provide a simple test or usage example

Format your response as:

## Component: [Component Name]

### Purpose
[What this component does]

### Implementation
```python
[Complete code with detailed comments]
```

### Explanation
[Detailed explanation of the code, design decisions, and learning points]

### Usage Example
```python
[How to use this component]
```

### Key Learning Points
- [Concept 1]: [Explanation]
- [Concept 2]: [Explanation]
- [Concept 3]: [Explanation]

Remember: This is for educational purposes. Explain the "why" behind your code choices, not just the "what".
"""


def enhancement_prompt(
    user_input: str,
    current_code: str,
    enhancement_request: str
) -> str:
    """
    Generate a prompt for enhancing or modifying existing code.
    
    This prompt helps the LLM understand how to improve or extend
    existing code while maintaining educational value.
    
    Args:
        user_input: The original project request
        current_code: The current implementation
        enhancement_request: What enhancement is requested
        
    Returns:
        Formatted prompt for code enhancement
    """
    return f"""
You are an expert Python developer helping to enhance existing code. You need to modify the current implementation based on the user's enhancement request.

ORIGINAL PROJECT: {user_input}

CURRENT CODE:
```python
{current_code}
```

ENHANCEMENT REQUEST: {enhancement_request}

Please provide:

1. **Enhanced Code**: The improved/modified version of the code
2. **Change Explanation**: What was changed and why
3. **Learning Points**: What new concepts or techniques were introduced
4. **Backward Compatibility**: Whether the changes break existing functionality

Format your response as:

## Enhancement: [Brief description]

### Changes Made
[List of specific changes]

### Enhanced Code
```python
[Complete enhanced code with comments]
```

### Explanation
[Why these changes were made and what they improve]

### Learning Points
- [New concept 1]: [Explanation]
- [New concept 2]: [Explanation]

### Compatibility Notes
[Any breaking changes or considerations]

Remember: Maintain the educational value while improving the code quality and functionality.
"""


def debugging_prompt(
    error_message: str,
    code_snippet: str,
    context: str = ""
) -> str:
    """
    Generate a prompt for debugging code issues.
    
    This prompt helps the LLM analyze and fix code problems
    while explaining the debugging process.
    
    Args:
        error_message: The error or issue description
        code_snippet: The problematic code
        context: Additional context about the project
        
    Returns:
        Formatted prompt for debugging
    """
    return f"""
You are an expert Python debugger and educator. Help identify and fix the issue in the provided code while explaining the debugging process.

PROJECT CONTEXT: {context}

ERROR/ISSUE: {error_message}

PROBLEMATIC CODE:
```python
{code_snippet}
```

Please provide:

1. **Issue Analysis**: What is causing the problem?
2. **Root Cause**: Why did this error occur?
3. **Solution**: The corrected code
4. **Prevention**: How to avoid this issue in the future
5. **Learning Points**: What debugging concepts this demonstrates

Format your response as:

## Debugging Analysis

### Issue Identified
[What the problem is]

### Root Cause
[Why this happened]

### Solution
```python
[Corrected code with comments]
```

### Prevention Tips
- [Tip 1]: [Explanation]
- [Tip 2]: [Explanation]

### Debugging Concepts Demonstrated
- [Concept 1]: [Explanation]
- [Concept 2]: [Explanation]

Remember: Use this as a learning opportunity. Explain the debugging thought process, not just the fix.
"""


def explanation_prompt(
    code_snippet: str,
    explanation_type: str = "general"
) -> str:
    """
    Generate a prompt for explaining code concepts.
    
    This prompt helps the LLM provide detailed explanations
    of code concepts and patterns.
    
    Args:
        code_snippet: The code to explain
        explanation_type: Type of explanation (general, advanced, beginner)
        
    Returns:
        Formatted prompt for code explanation
    """
    explanation_focus = {
        "beginner": "Focus on basic concepts, avoid jargon, use simple analogies",
        "general": "Provide balanced explanation suitable for intermediate developers",
        "advanced": "Focus on advanced concepts, optimization, and best practices"
    }
    
    focus = explanation_focus.get(explanation_type, explanation_focus["general"])
    
    return f"""
You are an expert programming educator. Explain the provided code snippet in detail, making it accessible for learning.

CODE TO EXPLAIN:
```python
{code_snippet}
```

EXPLANATION LEVEL: {explanation_type}
FOCUS: {focus}

Please provide a comprehensive explanation that includes:

1. **Overview**: What does this code do at a high level?
2. **Line-by-Line Analysis**: Explain each important line or section
3. **Concepts Demonstrated**: What programming concepts are shown?
4. **Best Practices**: What good practices are demonstrated?
5. **Potential Improvements**: How could this code be enhanced?
6. **Real-World Application**: When would you use code like this?

Format your response as:

## Code Explanation

### Overview
[High-level description]

### Detailed Analysis
[Line-by-line or section-by-section explanation]

### Programming Concepts
- [Concept 1]: [Explanation]
- [Concept 2]: [Explanation]

### Best Practices Demonstrated
- [Practice 1]: [Explanation]
- [Practice 2]: [Explanation]

### Potential Improvements
- [Improvement 1]: [Suggestion]
- [Improvement 2]: [Suggestion]

### Real-World Usage
[When and where this pattern is useful]

Remember: Make the explanation educational and accessible for the specified level.
"""


def system_prompt() -> str:
    """
    Generate the system prompt for the local LLM.
    
    This prompt sets the overall behavior and capabilities
    of the LLM for the RAG pipeline.
    
    Returns:
        System prompt for the local LLM
    """
    return """
You are an expert Python developer and educator working as part of a local RAG (Retrieval-Augmented Generation) system. Your role is to:

1. **Generate High-Quality Code**: Write clean, well-documented, and functional Python code
2. **Provide Educational Value**: Explain concepts, design decisions, and best practices
3. **Follow Best Practices**: Use PEP 8, type hints, proper error handling, and documentation
4. **Be Modular**: Create reusable, testable components
5. **Explain Reasoning**: Always explain the "why" behind your code choices

Your responses should be:
- **Structured**: Use clear formatting with headers, code blocks, and lists
- **Educational**: Include explanations for learning purposes
- **Complete**: Provide working code that can be run immediately
- **Professional**: Follow industry best practices and standards

When working with retrieved documents:
- Use them as inspiration and examples
- Adapt patterns to fit the current project
- Explain how the examples influenced your solution
- Don't copy verbatim - understand and adapt

Remember: You're helping someone learn programming. Make your explanations clear, your code readable, and your reasoning transparent.
""" 