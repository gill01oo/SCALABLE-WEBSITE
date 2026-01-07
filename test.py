import requests
import time
import threading
from collections import Counter

BASE_URL = "http://localhost:8080"

def test_basic_connection():
    """Test koneksi dasar"""
    print("=== Test 1: Basic Connection ===")
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        print("✓ Test passed\n")
        return True
    except Exception as e:
        print(f"✗ Test failed: {e}\n")
        return False

def test_load_balancing(num_requests=20):
    """Test load balancing dengan multiple requests"""
    print(f"=== Test 2: Load Balancing ({num_requests} requests) ===")
    servers = []
    
    for i in range(num_requests):
        try:
            response = requests.get(f"{BASE_URL}/")
            data = response.json()
            servers.append(data['server'])
        except Exception as e:
            print(f"Request {i+1} failed: {e}")
    
    server_counts = Counter(servers)
    print(f"Request distribution:")
    for server, count in server_counts.items():
        print(f"  {server}: {count} requests ({count/num_requests*100:.1f}%)")
    
    if len(server_counts) > 1:
        print("✓ Test passed - Load balanced across multiple servers\n")
        return True
    else:
        print("✗ Test warning - All requests went to same server\n")
        return False

def test_database_operations():
    """Test operasi database"""
    print("=== Test 3: Database Operations ===")
    
    # Test POST - menambah visitor
    try:
        response = requests.post(
            f"{BASE_URL}/visitors",
            json={'name': 'Test User'}
        )
        print(f"POST Status: {response.status_code}")
        print(f"POST Response: {response.json()}")
    except Exception as e:
        print(f"POST failed: {e}")
        return False
    
    # Test GET - mengambil visitor
    try:
        response = requests.get(f"{BASE_URL}/visitors")
        data = response.json()
        print(f"GET Status: {response.status_code}")
        print(f"Total visitors shown: {len(data['visitors'])}")
        print("✓ Test passed\n")
        return True
    except Exception as e:
        print(f"GET failed: {e}\n")
        return False

def test_concurrent_requests(num_threads=10, requests_per_thread=5):
    """Test dengan concurrent requests"""
    print(f"=== Test 4: Concurrent Requests ({num_threads} threads, {requests_per_thread} requests each) ===")
    
    results = {'success': 0, 'failed': 0, 'servers': []}
    lock = threading.Lock()
    
    def make_requests():
        for _ in range(requests_per_thread):
            try:
                response = requests.get(f"{BASE_URL}/", timeout=5)
                with lock:
                    results['success'] += 1
                    results['servers'].append(response.json()['server'])
            except Exception as e:
                with lock:
                    results['failed'] += 1
    
    start_time = time.time()
    threads = []
    
    for _ in range(num_threads):
        thread = threading.Thread(target=make_requests)
        thread.start()
        threads.append(thread)
    
    for thread in threads:
        thread.join()
    
    duration = time.time() - start_time
    total_requests = num_threads * requests_per_thread
    
    print(f"Duration: {duration:.2f} seconds")
    print(f"Total requests: {total_requests}")
    print(f"Successful: {results['success']}")
    print(f"Failed: {results['failed']}")
    print(f"Requests per second: {total_requests/duration:.2f}")
    
    server_counts = Counter(results['servers'])
    print(f"\nRequest distribution:")
    for server, count in server_counts.items():
        print(f"  {server}: {count} requests")
    
    if results['success'] == total_requests:
        print("✓ Test passed - All requests successful\n")
        return True
    else:
        print("✗ Test failed - Some requests failed\n")
        return False

def test_stats():
    """Test endpoint statistics"""
    print("=== Test 5: Statistics Endpoint ===")
    try:
        response = requests.get(f"{BASE_URL}/stats")
        data = response.json()
        print(f"Status: {response.status_code}")
        print(f"Total visitors: {data['total_visitors']}")
        print(f"Distribution by server: {data['by_server']}")
        print("✓ Test passed\n")
        return True
    except Exception as e:
        print(f"✗ Test failed: {e}\n")
        return False

def run_all_tests():
    """Menjalankan semua test"""
    print("="*50)
    print("STARTING LOAD TESTS")
    print("="*50 + "\n")
    
    tests = [
        test_basic_connection,
        lambda: test_load_balancing(20),
        test_database_operations,
        lambda: test_concurrent_requests(10, 5),
        test_stats
    ]
    
    passed = 0
    for test in tests:
        if test():
            passed += 1
        time.sleep(1)  # Delay antar test
    
    print("="*50)
    print(f"RESULTS: {passed}/{len(tests)} tests passed")
    print("="*50)

if __name__ == "__main__":
    run_all_tests()