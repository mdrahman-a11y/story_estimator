import os
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.prompts import PromptTemplate
from langchain_groq import ChatGroq
import time
import re

def fibonacci_estimate(raw_estimate):
    """Convert raw estimate to Fibonacci-based estimate following the rules"""
    fibonacci_sequence = [1, 2, 3, 5, 8]
    
    try:
        raw_days = int(float(raw_estimate))
    except (ValueError, TypeError):
        raw_days = 5  # Default fallback
    
    # If estimate fits in single Fibonacci number (≤ 8)
    if raw_days <= 8:
        # Find next higher Fibonacci number
        for fib in fibonacci_sequence:
            if fib >= raw_days:
                return str(fib), f"Raw estimate: {raw_days} → Fibonacci: {fib}"
        return "8", f"Raw estimate: {raw_days} → Fibonacci: 8"
    
    # If > 8, split into logical parts
    else:
        return _split_story_intelligently(raw_days)

def _split_story_intelligently(raw_days):
    """Intelligently split stories based on effort and complexity patterns"""
    fibonacci_sequence = [1, 2, 3, 5, 8]
    
    # Special cases for common estimates
    if raw_days == 9:
        return "8 + 1", f"Raw estimate: {raw_days} → Split: 8 + 1 (Main implementation + minor adjustments)"
    
    elif raw_days == 10:
        # For 10 days, prefer balanced split or complexity-based split
        return "5 + 5", f"Raw estimate: {raw_days} → Split: 5 + 5 (Two equally complex features/modules)"
    
    elif raw_days == 11:
        return "8 + 3", f"Raw estimate: {raw_days} → Split: 8 + 3 (Core functionality + additional features)"
    
    elif raw_days == 12:
        return "8 + 3 + 1", f"Raw estimate: {raw_days} → Split: 8 + 3 + 1 (Main feature + secondary feature + polish)"
    
    elif raw_days == 13:
        # For 13 days, logical split into two substantial stories
        return "8 + 5", f"Raw estimate: {raw_days} → Split: 8 + 5 (Two logical stories with substantial complexity each)"
    
    elif raw_days == 14:
        return "8 + 5 + 1", f"Raw estimate: {raw_days} → Split: 8 + 5 + 1 (Two main features + integration/testing)"
    
    elif raw_days == 15:
        return "8 + 5 + 2", f"Raw estimate: {raw_days} → Split: 8 + 5 + 2 (Primary feature + secondary feature + documentation/testing)"
    
    elif raw_days == 16:
        # For 16, could be two 8s or other combinations
        return "8 + 8", f"Raw estimate: {raw_days} → Split: 8 + 8 (Two equally complex major features)"
    
    elif raw_days <= 20:
        # For 17-20 days, use combinations that make sense
        if raw_days == 17:
            return "8 + 8 + 1", f"Raw estimate: {raw_days} → Split: 8 + 8 + 1 (Two major features + minor integration)"
        elif raw_days == 18:
            return "8 + 5 + 5", f"Raw estimate: {raw_days} → Split: 8 + 5 + 5 (One major + two medium features)"
        elif raw_days == 19:
            return "8 + 8 + 3", f"Raw estimate: {raw_days} → Split: 8 + 8 + 3 (Two major features + additional functionality)"
        elif raw_days == 20:
            return "8 + 8 + 2 + 2", f"Raw estimate: {raw_days} → Split: 8 + 8 + 2 + 2 (Two major features + two small enhancements)"
    
    # For very large estimates (>20), use systematic approach
    else:
        return _handle_large_estimates(raw_days)

def _handle_large_estimates(raw_days):
    """Handle very large estimates by breaking them into manageable chunks"""
    # Try to create logical groupings using 8, 5, 3, 2, 1
    remaining = raw_days
    parts = []
    
    # First, use as many 8s as reasonable (but not more than 3-4 to avoid too many stories)
    max_eights = min(remaining // 8, 4)
    if max_eights > 0:
        parts.extend([8] * max_eights)
        remaining -= max_eights * 8
    
    # Then handle the remainder intelligently
    while remaining > 0:
        if remaining >= 8:
            parts.append(8)
            remaining -= 8
        elif remaining >= 5:
            parts.append(5)
            remaining -= 5
        elif remaining >= 3:
            parts.append(3)
            remaining -= 3
        elif remaining >= 2:
            parts.append(2)
            remaining -= 2
        else:
            parts.append(1)
            remaining -= 1
    
    # Format the result
    parts_str = " + ".join(map(str, parts))
    num_stories = len(parts)
    
    return parts_str, f"Raw estimate: {raw_days} → Split: {parts_str} (Break into {num_stories} logical stories/epics)"

def get_similar_examples(query, top_k=3):
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    db = Chroma(persist_directory="chroma_db", embedding_function=embeddings)
    return db.similarity_search_with_score(query, k=top_k)

def estimate_effort(new_story_input):
    similar_docs = get_similar_examples(new_story_input)

    top_matches = ""
    for doc, score in similar_docs:
        top_matches += f"Story: {doc.page_content}\nEffort: {doc.metadata['effort_days']} days\n\n"

    prompt = PromptTemplate.from_template("""
You are an expert project estimator. Based on the following similar user stories and their estimated effort in working days, estimate the effort (1 to 10 working days) for the new story.

Similar examples:
{examples}

New Story:
{new_story}

Respond with only the number of working days (1 to 10).
""")

    # here temperature=0.2 for more accurate answers or its the configuration of llm
    llm = ChatGroq(temperature=0.2, model_name="llama3-8b-8192")

    # Connecting the prompt template to the LLM
    # This means: when you give input to chain, it first fills 
    # the prompt with your data, then sends the completed prompt to the LLM for a response like in line no 152.
    chain = prompt | llm

    # Retry mechanism for API calls with fallback
    max_retries = 3
    raw_estimate = None
    explanation = "" #Weather produced by LLM / default / fallback estimation just the message

    for attempt in range(max_retries):
        try:
            result = chain.invoke({"examples": top_matches, "new_story": new_story_input})
            raw_estimate = result.content.strip()
            break
        # network issue/ LLM API is down etc
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # utna seconds ye rukenga means 
                # 1st attempt - 1 sec , 2 sec ,4 sec then go to else for fallback
                continue
            else:
                # Fallback: Use simple average of similar stories
                if similar_docs:
                    efforts = [doc.metadata['effort_days'] for doc, score in similar_docs]
                    raw_estimate = str(round(sum(efforts) / len(efforts)))
                    explanation = " (using fallback estimation)"
                else:
                    raw_estimate = "5"
                    explanation = " (using default estimation)"
    
    # Apply Fibonacci estimation logic
    fibonacci_estimate_result, fibonacci_explanation = fibonacci_estimate(raw_estimate)
    
    return fibonacci_estimate_result, similar_docs, fibonacci_explanation + explanation
