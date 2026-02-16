#!/usr/bin/env python3
"""
Performance Testing and Benchmarking Script
Tests accuracy, latency, and token compression
"""

import time
import statistics
import requests
import json
from typing import List, Dict
from tabulate import tabulate

# Test Configuration
BASE_URL = "http://localhost:5001"
SESSION_ID = "test-session-benchmark"

# Test Queries (covering different topics and complexities)
TEST_QUERIES = [
    # Simple queries
    {
        "query": "What are the admission requirements?",
        "category": "simple",
        "expected_keywords": ["admission", "requirements", "eligibility"]
    },
    {
        "query": "Tell me about the fees",
        "category": "simple",
        "expected_keywords": ["fee", "tuition", "cost"]
    },
    {
        "query": "Which courses are available?",
        "category": "simple",
        "expected_keywords": ["course", "program", "engineering"]
    },
    
    # Medium complexity
    {
        "query": "What documents do I need for admission and what is the deadline?",
        "category": "medium",
        "expected_keywords": ["document", "deadline", "admission"]
    },
    {
        "query": "Tell me about placements and average package",
        "category": "medium",
        "expected_keywords": ["placement", "package", "company"]
    },
    
    # Complex queries
    {
        "query": "Compare the fee structure between B.Tech and M.Tech programs and tell me about scholarships",
        "category": "complex",
        "expected_keywords": ["fee", "B.Tech", "M.Tech", "scholarship"]
    },
    {
        "query": "What are the hostel facilities, mess food options, and recreational activities available on campus?",
        "category": "complex",
        "expected_keywords": ["hostel", "mess", "campus", "facilities"]
    },
    
    # Multi-language
    {
        "query": "प्रवेश की प्रक्रिया क्या है?",
        "category": "multilingual",
        "expected_keywords": ["admission", "process", "प्रवेश"]
    }
]

# Repeated query for cache testing
CACHE_TEST_QUERY = "What is the admission process?"


def test_health_check():
    """Test health endpoint"""
    print("\n" + "="*60)
    print("🏥 Health Check")
    print("="*60)
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print("✅ Server is healthy")
            print(f"   Status: {data['status']}")
            print(f"   Version: {data.get('version', 'unknown')}")
            print(f"   Components:")
            for component, status in data.get('components', {}).items():
                print(f"      - {component}: {status}")
            
            stats = data.get('stats', {})
            if 'cache' in stats:
                cache_stats = stats['cache']
                print(f"\n   Cache Statistics:")
                print(f"      - Size: {cache_stats.get('size', 0)}")
                print(f"      - Hit Rate: {cache_stats.get('hit_rate', 'N/A')}")
            
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False


def send_chat_message(query: str, session_id: str = SESSION_ID) -> Dict:
    """Send chat message and return response with metrics"""
    try:
        start_time = time.time()
        
        response = requests.post(
            f"{BASE_URL}/chat",
            json={"message": query, "session_id": session_id},
            timeout=30
        )
        
        latency = (time.time() - start_time) * 1000  # Convert to ms
        
        if response.status_code == 200:
            data = response.json()
            return {
                "success": True,
                "response": data.get('response', ''),
                "analytics": data.get('analytics', {}),
                "latency_ms": latency,
                "response_length": len(data.get('response', ''))
            }
        else:
            return {
                "success": False,
                "error": f"HTTP {response.status_code}",
                "latency_ms": latency
            }
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "latency_ms": 0
        }


def test_accuracy():
    """Test response accuracy"""
    print("\n" + "="*60)
    print("🎯 Accuracy Testing")
    print("="*60)
    
    results = []
    
    for test in TEST_QUERIES:
        query = test["query"]
        category = test["category"]
        expected_keywords = test["expected_keywords"]
        
        print(f"\n📝 Testing: {query[:50]}...")
        print(f"   Category: {category}")
        
        result = send_chat_message(query)
        
        if result["success"]:
            response = result["response"].lower()
            
            # Check for expected keywords
            keywords_found = [kw for kw in expected_keywords if kw.lower() in response]
            accuracy = (len(keywords_found) / len(expected_keywords)) * 100
            
            print(f"   ✅ Response received ({result['response_length']} chars)")
            print(f"   ⏱️  Latency: {result['latency_ms']:.0f}ms")
            print(f"   📊 Accuracy: {accuracy:.0f}% ({len(keywords_found)}/{len(expected_keywords)} keywords)")
            
            results.append({
                "category": category,
                "latency_ms": result['latency_ms'],
                "accuracy": accuracy,
                "length": result['response_length']
            })
        else:
            print(f"   ❌ Failed: {result.get('error', 'Unknown error')}")
            results.append({
                "category": category,
                "latency_ms": 0,
                "accuracy": 0,
                "length": 0
            })
    
    # Summary
    if results:
        print("\n" + "-"*60)
        print("📊 Accuracy Summary")
        print("-"*60)
        
        by_category = {}
        for r in results:
            cat = r["category"]
            if cat not in by_category:
                by_category[cat] = []
            by_category[cat].append(r)
        
        table_data = []
        for cat, items in by_category.items():
            avg_accuracy = statistics.mean([i["accuracy"] for i in items])
            avg_latency = statistics.mean([i["latency_ms"] for i in items])
            table_data.append([
                cat.capitalize(),
                len(items),
                f"{avg_accuracy:.1f}%",
                f"{avg_latency:.0f}ms"
            ])
        
        print(tabulate(table_data, headers=["Category", "Tests", "Avg Accuracy", "Avg Latency"], tablefmt="grid"))
    
    return results


def test_cache_performance():
    """Test cache performance"""
    print("\n" + "="*60)
    print("💾 Cache Performance Testing")
    print("="*60)
    
    # First request (cache miss)
    print(f"\n🔍 First request (cache miss):")
    result1 = send_chat_message(CACHE_TEST_QUERY)
    if result1["success"]:
        print(f"   ⏱️  Latency: {result1['latency_ms']:.0f}ms")
        print(f"   📄 Source: {result1['analytics'].get('source', 'unknown')}")
    
    # Second request (should be cached)
    time.sleep(0.5)  # Small delay
    print(f"\n🔍 Second request (cache hit):")
    result2 = send_chat_message(CACHE_TEST_QUERY)
    if result2["success"]:
        print(f"   ⏱️  Latency: {result2['latency_ms']:.0f}ms")
        print(f"   📄 Source: {result2['analytics'].get('source', 'unknown')}")
        
        if result1["success"]:
            speedup = result1['latency_ms'] / max(result2['latency_ms'], 1)
            print(f"\n   🚀 Cache speedup: {speedup:.1f}x faster")
    
    return result1, result2


def test_latency_distribution():
    """Test latency distribution over multiple requests"""
    print("\n" + "="*60)
    print("📈 Latency Distribution Testing")
    print("="*60)
    
    num_requests = 10
    latencies = []
    
    print(f"\n🔄 Sending {num_requests} requests...")
    
    for i in range(num_requests):
        query = f"Tell me about admission process (request {i+1})"
        result = send_chat_message(query, session_id=f"latency-test-{i}")
        
        if result["success"]:
            latencies.append(result['latency_ms'])
            print(f"   Request {i+1}: {result['latency_ms']:.0f}ms")
    
    if latencies:
        print(f"\n📊 Statistics:")
        print(f"   Mean: {statistics.mean(latencies):.0f}ms")
        print(f"   Median: {statistics.median(latencies):.0f}ms")
        print(f"   Min: {min(latencies):.0f}ms")
        print(f"   Max: {max(latencies):.0f}ms")
        print(f"   Std Dev: {statistics.stdev(latencies):.0f}ms")
    
    return latencies


def test_token_compression():
    """Test token compression efficiency"""
    print("\n" + "="*60)
    print("🗜️  Token Compression Testing")
    print("="*60)
    
    queries = [
        "What are the admission requirements?",
        "Tell me about B.Tech Computer Science program",
        "What companies come for placements?"
    ]
    
    compression_rates = []
    
    for query in queries:
        print(f"\n📝 Query: {query}")
        result = send_chat_message(query)
        
        if result["success"]:
            analytics = result["analytics"]
            compression = analytics.get('compression', 'N/A')
            method = analytics.get('method', 'unknown')
            intents_used = analytics.get('intents_used', 0)
            
            print(f"   Method: {method}")
            print(f"   Intents Used: {intents_used}")
            print(f"   Compression: {compression}")
            
            if compression != 'N/A' and '%' in str(compression):
                try:
                    rate = int(compression.replace('%', ''))
                    compression_rates.append(rate)
                except:
                    pass
    
    if compression_rates:
        avg_compression = statistics.mean(compression_rates)
        print(f"\n📊 Average Compression: {avg_compression:.0f}%")
    
    return compression_rates


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("🧪 CHATBOT PERFORMANCE BENCHMARK")
    print("="*60)
    print(f"Target: {BASE_URL}")
    print(f"Time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Health check
    if not test_health_check():
        print("\n❌ Health check failed. Is the server running?")
        print(f"   Start with: python app.py")
        return
    
    # Run all tests
    try:
        test_accuracy()
        test_cache_performance()
        test_latency_distribution()
        test_compression = test_token_compression()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS COMPLETED")
        print("="*60)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Error during testing: {e}")


if __name__ == "__main__":
    # Check if tabulate is installed
    try:
        import tabulate
    except ImportError:
        print("Installing required package: tabulate")
        import subprocess
        subprocess.check_call(["pip", "install", "tabulate"])
        import tabulate
    
    main()
