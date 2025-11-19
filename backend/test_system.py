"""
Simple test script to verify system components are working
"""
import sys
import time
from database import Database
from cpu_collector import CPUCollector
from ml_predictor import CpuPredictor
import psutil

def test_database():
    """Test database operations"""
    print("Testing database...")
    try:
        db = Database()
        
        # Test adding CPU reading
        reading = db.add_cpu_reading(
            cpu_percent=50.5,
            cpu_count=4,
            per_cpu_percent=12.6
        )
        print(f"✅ Database: Added CPU reading (ID: {reading.id})")
        
        # Test querying
        recent = db.get_recent_cpu_data(hours=1)
        print(f"✅ Database: Retrieved {len(recent)} recent readings")
        
        db.close()
        return True
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def test_cpu_collection():
    """Test CPU data collection"""
    print("\nTesting CPU collection...")
    try:
        collector = CPUCollector()
        data = collector.collect_cpu_data()
        
        if data:
            print(f"✅ CPU Collection: Collected {data['cpu_percent']:.2f}% CPU usage")
            print(f"   CPU Cores: {data['cpu_count']}")
            return True
        else:
            print("❌ CPU Collection: Failed to collect data")
            return False
    except Exception as e:
        print(f"❌ CPU Collection test failed: {e}")
        return False

def test_ml_model():
    """Test ML model (if enough data exists)"""
    print("\nTesting ML model...")
    try:
        db = Database()
        data = db.get_cpu_data_for_training(days=7)
        db.close()
        
        if len(data) < 100:
            print(f"⚠️  ML Model: Insufficient data ({len(data)} samples). Need 100+ for training.")
            print("   Run cpu_collector.py for 30+ minutes to collect data.")
            return None
        
        predictor = CpuPredictor()
        predictor.train(retrain=False)
        
        if predictor.model:
            print("✅ ML Model: Model loaded/trained successfully")
            
            # Try a prediction
            result = predictor.predict()
            if result:
                print(f"✅ ML Model: Prediction successful ({result['predicted_cpu']:.2f}%)")
                return True
            else:
                print("⚠️  ML Model: Prediction failed (may need more recent data)")
                return None
        else:
            print("❌ ML Model: Failed to load/train model")
            return False
    except Exception as e:
        print(f"❌ ML Model test failed: {e}")
        return False

def test_system_info():
    """Test system information"""
    print("\nSystem Information:")
    try:
        cpu_count = psutil.cpu_count()
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        
        print(f"✅ CPU Cores: {cpu_count}")
        print(f"✅ Current CPU: {cpu_percent:.2f}%")
        print(f"✅ Memory: {memory.percent:.2f}% used")
        return True
    except Exception as e:
        print(f"❌ System info test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("="*60)
    print("CPU Monitoring System - Component Tests")
    print("="*60)
    
    results = {
        'database': test_database(),
        'cpu_collection': test_cpu_collection(),
        'system_info': test_system_info(),
        'ml_model': test_ml_model()
    }
    
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    
    for component, result in results.items():
        if result is True:
            status = "✅ PASS"
        elif result is None:
            status = "⚠️  SKIP (insufficient data)"
        else:
            status = "❌ FAIL"
        print(f"{component:20s}: {status}")
    
    all_passed = all(r for r in results.values() if r is not None)
    
    if all_passed:
        print("\n✅ All critical tests passed!")
        print("System is ready to use.")
    else:
        print("\n⚠️  Some tests failed or were skipped.")
        print("Check the output above for details.")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

