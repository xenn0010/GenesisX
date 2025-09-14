#!/usr/bin/env python3
"""
Simple test for the Protein Folding API without authentication
"""

import requests
import json

# Test the API endpoints
def test_api():
    print("🧪 Testing Protein Folding API (No Auth)")
    print("=" * 50)
    
    # Note: This will only work once you deploy Convex and get a real URL
    # For now, this is just a template test
    CONVEX_URL = "https://your-convex-deployment.convex.cloud"
    
    print(f"Testing against: {CONVEX_URL}")
    print("Note: Update CONVEX_URL with your actual deployment URL")
    
    # Test sequence
    test_sequence = "MKTVRQERLKSIVRILERSKEPVSGAQLAEELSVSRQVIVQDIAYLRSLGYNIVATPRGYVLAGG"
    test_user_id = "test_user_123"
    
    print(f"\n✅ Test sequence: {test_sequence[:50]}...")
    print(f"✅ Test user ID: {test_user_id}")
    print(f"✅ API endpoints ready for testing")
    
    print("\n📋 Available endpoints:")
    print(f"  POST {CONVEX_URL}/submit-job")
    print(f"  GET  {CONVEX_URL}/job-status/:jobId")
    print(f"  GET  {CONVEX_URL}/user-jobs/:userId")
    print(f"  GET  {CONVEX_URL}/pdb-data/:jobId")
    print(f"  GET  {CONVEX_URL}/job-artifacts/:jobId")
    
    print("\n🔧 Next steps:")
    print("1. Deploy Convex: npx convex deploy")
    print("2. Update CONVEX_URL in this script")
    print("3. Run the test: python test_simple.py")
    print("4. Start the Colab worker with your Convex URL")

if __name__ == "__main__":
    test_api()
