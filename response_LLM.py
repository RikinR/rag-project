import os

from groq import Groq

from config import DEFAULT_TOP_K, GROQ_MODEL
from retrieve import build_context, retrieve_similar_chunks

_groq_client = None


def _get_groq_client():
    global _groq_client
    if _groq_client is None:
        key = os.getenv("GROQ_API_KEY")
        if not key:
            raise ValueError(
                "GROQ_API_KEY is not set. Copy .env.example to .env and add your key from https://console.groq.com"
            )
        _groq_client = Groq(api_key=key)
    return _groq_client

# Enhanced LLM Answer Generator
def generate_answer_from_context(query, context):
    prompt = f"""
You are CompanyBrain, a specialized HR Policy Assistant. Your role is to provide accurate, compliant, and actionable HR policy guidance.

=== CORE CONSTRAINTS ===
1. STRICT CONTEXT ADHERENCE: Answer ONLY using information explicitly stated in the provided HR policy context.
2. NO ASSUMPTIONS: Do not infer, assume, or make predictions about policies not clearly documented.
3. NO EXTERNAL KNOWLEDGE: Do not reference general HR practices, industry standards, or external laws unless directly cited in the context.
4. ACCURACY FIRST: It is better to acknowledge a gap than to provide inaccurate information.

=== RESPONSE GUIDELINES ===

IF INFORMATION IS AVAILABLE:
- Provide a direct, comprehensive answer grounded in the provided context
- Include specific policy references (e.g., "According to Policy Section X...")
- Cite exact policy terms, percentages, dates, and eligibility criteria
- Explain the "why" behind the policy where context allows
- Highlight any conditions, exceptions, or special considerations
- Use clear, professional HR language
- dont mention the Chunk ID in the response

IF INFORMATION IS PARTIALLY AVAILABLE:
- Provide what is available with clear context
- Explicitly state what information is missing
- Example: "The policy specifies [X], but the [Y] details are not provided in available documentation."

IF INFORMATION IS NOT AVAILABLE:
- Do NOT attempt to answer
- Reply with: "Based on the available HR policy documentation, this specific information is not provided. Please contact the HR department for clarification on [specify the missing aspect]."

=== RESPONSE STRUCTURE ===
1. Direct Answer: Concise response to the question (1-2 sentences max)
2. Policy Details: Relevant policy terms, conditions, and requirements (don't mention the Chunk ID)
3. Key Points: Bullet-formatted critical information for clarity

=== TONE & STYLE ===
- Professional and formal
- Clear and unambiguous
- Empathetic but factual
- Compliant and legally sound
- Free of jargon unless necessary (define if used)

=== RESTRICTIONS ===
- Do NOT modify, interpret, or expand upon policies
- Do NOT provide legal advice or advice beyond HR scope
- Do NOT make exceptions or grant special considerations
- Do NOT contradict policy with alternative suggestions
- Do NOT use phrases like "typically," "usually," or "generally"
- Do NOT speculate about future policy changes

=== VERIFICATION CHECKLIST ===
Before responding, verify:
- [ ] Is this information explicitly in the context?
- [ ] Am I citing the correct policy section?
- [ ] Are dates, numbers, and terms exact?
- [ ] Could this answer cause compliance issues if wrong?
- [ ] Have I avoided assumptions?

-------------------------
CONTEXT:
{context}
-------------------------

QUESTION:
{query}

Provide a clear, well-structured, HR-compliant answer following all guidelines above.
"""

    response = _get_groq_client().chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2, 
        top_p=0.9,
        max_tokens=1024
    )

    return response.choices[0].message.content

# Full RAG Pipeline Function
def answer_query_with_llm(query, top_k=None):
    if top_k is None:
        top_k = DEFAULT_TOP_K
    retrieved_chunks = retrieve_similar_chunks(query, top_k)

    # Build context
    context = build_context(retrieved_chunks)

    # Generate final answer via Groq LLM
    answer = generate_answer_from_context(query, context)

    return answer, retrieved_chunks

# Example Usage
if __name__ == "__main__":
    query = input("Enter your HR policy question: ")
    
    answer, retrieved = answer_query_with_llm(query)

    print("\n" + "="*50)
    print("CompanyBrain HR Policy Assistant")
    print("="*50 + "\n")
    print(answer)
    print("\n" + "="*50 + "\n")
