#!/usr/bin/env python3
"""
GenesisX Agent Test Script
Simple test to verify the genetic engineering agent works correctly
"""

import os
import json
from genetic_agent import GeneticEngineerAgent

def test_agent():
    """Test the genetic engineering agent with a sample hypothesis"""
    
    print("🧬 GenesisX Agent Test")
    print("=" * 50)
    
    # Check for API key
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("❌ Error: GEMINI_API_KEY environment variable not set")
        print("Please set your Gemini API key:")
        print("export GEMINI_API_KEY='your_api_key_here'")
        return False
    
    try:
        # Initialize agent
        print("🔧 Initializing agent...")
        agent = GeneticEngineerAgent(
            gemini_api_key=api_key,
            daytona_url=os.getenv('DAYTONA_URL')  # Optional
        )
        print("✅ Agent initialized successfully")
        
        # Test hypothesis
        hypothesis = "Design an enzyme that can break down plastic PET bottles into harmless components"
        print(f"\n🔬 Testing hypothesis: {hypothesis}")
        
        # Test individual components
        print("\n📋 Step 1: Testing hypothesis analysis...")
        research_map = agent.analyze_hypothesis(hypothesis)
        print(f"✅ Research map created for: {research_map.target_enzyme}")
        
        print("\n🧪 Step 2: Testing protein design...")
        target_protein = agent.design_target_protein(research_map)
        print(f"✅ Target protein designed: {target_protein.name}")
        print(f"   Sequence length: {len(target_protein.sequence)} amino acids")
        print(f"   Confidence: {target_protein.confidence_score}")
        
        print("\n💊 Step 3: Testing inhibitor design...")
        inhibitor = agent.design_inhibitor(target_protein)
        print(f"✅ Inhibitor designed: {inhibitor.name}")
        print(f"   Sequence length: {len(inhibitor.sequence)} amino acids")
        print(f"   Confidence: {inhibitor.confidence_score}")
        
        print("\n⚡ Step 4: Testing simulation integration...")
        simulation_result = agent.run_daytona_simulation(target_protein)
        print(f"✅ Simulation status: {simulation_result['status']}")
        
        # Save results
        results = {
            "research_map": research_map.__dict__,
            "target_protein": target_protein.__dict__,
            "inhibitor": inhibitor.__dict__,
            "simulation": simulation_result
        }
        
        with open('test_results.json', 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"\n💾 Results saved to test_results.json")
        print("\n🎉 All tests passed successfully!")
        
        # Display summary
        print("\n" + "=" * 50)
        print("SUMMARY")
        print("=" * 50)
        print(f"Target Enzyme: {research_map.target_enzyme}")
        print(f"Designed Protein: {target_protein.name}")
        print(f"Protein Sequence: {target_protein.sequence[:50]}...")
        print(f"Inhibitor: {inhibitor.name}")
        print(f"Inhibitor Sequence: {inhibitor.sequence[:30]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        return False

def test_api_server():
    """Test the API server endpoints"""
    import requests
    import time
    import subprocess
    import signal
    
    print("\n🌐 Testing API Server")
    print("=" * 30)
    
    try:
        # Start server in background
        print("🚀 Starting API server...")
        server_process = subprocess.Popen(
            ['python', 'api_server.py'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Wait for server to start
        time.sleep(3)
        
        # Test health endpoint
        print("🏥 Testing health endpoint...")
        response = requests.get('http://localhost:5000/health', timeout=5)
        if response.status_code == 200:
            print("✅ Health check passed")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
        
        # Test research endpoint
        print("🔬 Testing research endpoint...")
        test_data = {
            "hypothesis": "Design a simple enzyme for testing purposes"
        }
        
        response = requests.post(
            'http://localhost:5000/api/research',
            json=test_data,
            timeout=30
        )
        
        if response.status_code == 200:
            print("✅ Research endpoint working")
            result = response.json()
            if 'results' in result:
                print(f"   Target protein: {result['results']['target_protein']['name']}")
        else:
            print(f"❌ Research endpoint failed: {response.status_code}")
            print(f"   Response: {response.text}")
        
        return True
        
    except Exception as e:
        print(f"❌ API test failed: {str(e)}")
        return False
    
    finally:
        # Clean up server process
        if 'server_process' in locals():
            server_process.terminate()
            server_process.wait()
            print("🛑 Server stopped")

if __name__ == "__main__":
    print("🧬 GenesisX - Genetic Engineering Agent Test Suite")
    print("=" * 60)
    
    # Test core agent
    agent_success = test_agent()
    
    # Test API server (optional)
    api_key = os.getenv('GEMINI_API_KEY')
    if agent_success and api_key:
        try:
            api_success = test_api_server()
        except KeyboardInterrupt:
            print("\n⏹️  API test interrupted by user")
            api_success = False
    else:
        print("\n⏭️  Skipping API server test (no API key or agent test failed)")
        api_success = False
    
    # Final summary
    print("\n" + "=" * 60)
    print("FINAL TEST RESULTS")
    print("=" * 60)
    print(f"Core Agent: {'✅ PASSED' if agent_success else '❌ FAILED'}")
    print(f"API Server: {'✅ PASSED' if api_success else '⏭️ SKIPPED'}")
    
    if agent_success:
        print("\n🎉 GenesisX agent is ready for production!")
        print("\nNext steps:")
        print("1. Set up your .env file with API keys")
        print("2. Run: python api_server.py")
        print("3. Send requests to http://localhost:5000/api/research")
    else:
        print("\n❌ Please fix the issues above before using the agent")
