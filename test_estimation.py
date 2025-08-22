#!/usr/bin/env python3

from estimate import estimate_effort
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_task_estimation(task_title, task_description, test_name):
    """Test estimation for any given task"""
    
    # Combine title and description as the system expects
    full_task = f"{task_title}: {task_description}"
    
    print(f"🧪 Testing {test_name}")
    print("=" * 60)
    print(f"Task: {task_title}")
    print(f"Description: {task_description}")
    print("-" * 60)
    
    try:
        # Get the estimation
        effort, similar_docs, explanation = estimate_effort(full_task)
        
        print(f"📊 ESTIMATED EFFORT: {effort} days")
        print(f"🔍 Explanation: {explanation}")
        print()
        
        print("📚 Similar Stories Found:")
        for i, (doc, score) in enumerate(similar_docs, 1):
            similarity_percentage = int(score * 100) if score <= 1 else int((2 - score) * 100)
            print(f"  {i}. {doc.page_content}")
            print(f"     Effort: {doc.metadata['effort_days']} days | Similarity: {similarity_percentage}%")
            print()
            
        return effort
        
    except Exception as e:
        print(f"❌ Error during estimation: {str(e)}")
        return None

if __name__ == "__main__":
    # Test 1: E-commerce checkout system
    print("TEST 1: E-COMMERCE CHECKOUT SYSTEM")
    print("=" * 80)
    result1 = test_task_estimation(
        "Build complete e-commerce checkout system",
        "Implement shopping cart, payment processing, order management, inventory tracking, and email confirmations.",
        "E-commerce Checkout System"
    )
    if result1:
        print(f"✅ E-commerce checkout system returns: {result1} estimated days")
    else:
        print("❌ E-commerce test failed")
    
    print("\n" + "=" * 80 + "\n")
    
    # Test 2: Analytics dashboard (exact format from examples.json)
    print("TEST 2: COMPREHENSIVE ANALYTICS DASHBOARD (EXACT FORMAT)")
    print("=" * 80)
    result2 = test_task_estimation(
        "Create comprehensive analytics dashboard",
        "Build data visualization charts, custom reports, user behavior tracking, and export functionality.",
        "Analytics Dashboard (Expected: 10 days from examples.json)"
    )
    if result2:
        print(f"✅ Analytics dashboard returns: {result2} estimated days")
    else:
        print("❌ Analytics dashboard test failed")
    
    print("\n" + "=" * 80)
    print("SUMMARY:")
    print(f"E-commerce checkout system: {result1 if result1 else 'FAILED'}")
    print(f"Analytics dashboard: {result2 if result2 else 'FAILED'}")
