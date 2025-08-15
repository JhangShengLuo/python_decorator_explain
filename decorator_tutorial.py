"""
Python Decorators Tutorial: From Basics to Advanced
===================================================

This comprehensive tutorial covers decorators with practical examples
relevant to data engineering workflows.
"""

import time
import functools
from datetime import datetime
from typing import Callable, Any
import logging

# Configure logging for examples
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# ==============================================================================
# PART 1: UNDERSTANDING DECORATORS - THE FUNDAMENTALS
# ==============================================================================

print("=" * 80)
print("PART 1: DECORATOR FUNDAMENTALS")
print("=" * 80)

# First, let's understand that functions are first-class objects in Python
def say_hello():
    return "Hello!"

def say_goodbye():
    return "Goodbye!"

# Functions can be assigned to variables
greeting = say_hello
print(f"1. Function assigned to variable: {greeting()}")

# Functions can be passed as arguments
def call_function(func):
    return func()

print(f"2. Function passed as argument: {call_function(say_goodbye)}")

# Functions can be defined inside other functions
def outer_function(msg):
    def inner_function():
        return f"Inner says: {msg}"
    return inner_function

inner = outer_function("Hello from inner!")
print(f"3. Function defined inside another: {inner()}")

print("\n" + "-" * 60)

# ==============================================================================
# PART 2: BASIC DECORATOR PATTERNS
# ==============================================================================

print("PART 2: BASIC DECORATOR PATTERNS")
print("=" * 80)

# 2.1 Simple Decorator Without Arguments
def simple_logger(func):
    """Basic decorator that logs function calls"""
    def wrapper(*args, **kwargs):
        print(f"🔍 Calling function: {func.__name__}")
        result = func(*args, **kwargs)
        print(f"✅ Function {func.__name__} completed")
        return result
    return wrapper

@simple_logger
def process_data(data_name: str):
    """Simulate data processing"""
    time.sleep(0.1)  # Simulate work
    return f"Processed {data_name}"

print("2.1 Simple Decorator Example:")
result = process_data("customer_data.csv")
print(f"Result: {result}\n")

# 2.2 Decorator with Timing
def timing_decorator(func):
    """Decorator that measures execution time"""
    @functools.wraps(func)  # Preserves original function metadata
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        execution_time = end_time - start_time
        print(f"⏱️  {func.__name__} executed in {execution_time:.4f} seconds")
        return result
    return wrapper

@timing_decorator
def extract_data_from_s3(bucket: str, key: str):
    """Simulate S3 data extraction"""
    time.sleep(0.2)  # Simulate network delay
    return f"Data extracted from s3://{bucket}/{key}"

print("2.2 Timing Decorator Example:")
result = extract_data_from_s3("data-lake", "transactions/2024/")
print(f"Result: {result}\n")

print("-" * 60)

# ==============================================================================
# PART 3: DECORATORS WITH ARGUMENTS
# ==============================================================================

print("PART 3: DECORATORS WITH ARGUMENTS")
print("=" * 80)

def retry_decorator(max_attempts: int = 3, delay: float = 1.0):
    """Decorator that retries function execution on failure"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            
            for attempt in range(1, max_attempts + 1):
                try:
                    print(f"🔄 Attempt {attempt}/{max_attempts} for {func.__name__}")
                    result = func(*args, **kwargs)
                    if attempt > 1:
                        print(f"✅ Success on attempt {attempt}")
                    return result
                    
                except Exception as e:
                    last_exception = e
                    print(f"❌ Attempt {attempt} failed: {str(e)}")
                    
                    if attempt < max_attempts:
                        print(f"⏳ Waiting {delay} seconds before retry...")
                        time.sleep(delay)
                    
            print(f"🚫 All {max_attempts} attempts failed")
            raise last_exception if last_exception else Exception("No exception to raise")
            
        return wrapper
    return decorator

# Simulate an unreliable data connection
attempt_counter = 0

@retry_decorator(max_attempts=3, delay=0.5)
def unreliable_database_connection():
    """Simulate an unreliable database connection"""
    global attempt_counter
    attempt_counter += 1
    
    if attempt_counter < 3:  # Fail first two attempts
        raise ConnectionError("Database connection timeout")
    
    return "Successfully connected to database"

print("3.1 Retry Decorator Example:")
try:
    result = unreliable_database_connection()
    print(f"Final result: {result}\n")
except Exception as e:
    print(f"Final failure: {e}\n")

# Reset counter for next example
attempt_counter = 0

print("-" * 60)

# ==============================================================================
# PART 4: CLASS-BASED DECORATORS
# ==============================================================================

print("PART 4: CLASS-BASED DECORATORS")
print("=" * 80)

class PerformanceMonitor:
    """Class-based decorator for comprehensive performance monitoring"""
    
    def __init__(self, log_level: str = "INFO"):
        self.log_level = log_level
        self.call_count = 0
        self.total_time = 0.0
        
    def __call__(self, func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            self.call_count += 1
            start_time = time.time()
            
            logger.info(f"📊 Starting {func.__name__} (call #{self.call_count})")
            
            try:
                result = func(*args, **kwargs)
                execution_time = time.time() - start_time
                self.total_time += execution_time
                
                logger.info(f"✅ {func.__name__} completed in {execution_time:.4f}s")
                logger.info(f"📈 Average execution time: {self.total_time/self.call_count:.4f}s")
                
                return result
                
            except Exception as e:
                execution_time = time.time() - start_time
                self.total_time += execution_time
                logger.error(f"❌ {func.__name__} failed after {execution_time:.4f}s: {e}")
                raise
                
        # Add monitoring methods to the wrapper
        wrapper.get_stats = lambda: {
            'call_count': self.call_count,
            'total_time': self.total_time,
            'average_time': self.total_time / self.call_count if self.call_count > 0 else 0
        }
        
        return wrapper

@PerformanceMonitor(log_level="INFO")
def complex_data_transformation(data_size: int):
    """Simulate complex data transformation"""
    processing_time = data_size * 0.001  # Simulate processing time
    time.sleep(processing_time)
    return f"Transformed {data_size} records"

print("4.1 Class-Based Decorator Example:")
# Call the function multiple times
for size in [100, 200, 150]:
    result = complex_data_transformation(size)
    print(f"Result: {result}")

# Check performance stats
stats = complex_data_transformation.get_stats()
print(f"\n📊 Performance Stats: {stats}\n")

print("-" * 60)

# ==============================================================================
# PART 5: ADVANCED DECORATOR PATTERNS
# ==============================================================================

print("PART 5: ADVANCED DECORATOR PATTERNS")
print("=" * 80)

# 5.1 Caching Decorator
def cache_results(max_size: int = 128):
    """Decorator that caches function results"""
    def decorator(func):
        cache = {}
        cache_order = []  # For LRU implementation
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Create cache key from arguments
            cache_key = str(args) + str(sorted(kwargs.items()))
            
            if cache_key in cache:
                print(f"🎯 Cache hit for {func.__name__}")
                # Move to end for LRU
                cache_order.remove(cache_key)
                cache_order.append(cache_key)
                return cache[cache_key]
            
            print(f"💾 Cache miss for {func.__name__}, computing result...")
            result = func(*args, **kwargs)
            
            # Add to cache
            cache[cache_key] = result
            cache_order.append(cache_key)
            
            # Implement LRU eviction
            if len(cache) > max_size:
                oldest_key = cache_order.pop(0)
                del cache[oldest_key]
                print(f"🗑️  Evicted oldest cache entry")
            
            return result
        
        # Add cache management methods
        wrapper.cache_info = lambda: {
            'size': len(cache),
            'max_size': max_size,
            'keys': list(cache.keys())
        }
        wrapper.cache_clear = lambda: cache.clear() or cache_order.clear()
        
        return wrapper
    return decorator

@cache_results(max_size=3)
def expensive_calculation(n: int):
    """Simulate expensive calculation"""
    print(f"🔢 Computing factorial of {n}...")
    time.sleep(0.1)  # Simulate computation time
    
    result = 1
    for i in range(1, n + 1):
        result *= i
    return result

print("5.1 Caching Decorator Example:")
# Test caching behavior
for num in [5, 3, 5, 7, 3, 5, 9]:
    result = expensive_calculation(num)
    print(f"factorial({num}) = {result}")

print(f"Cache info: {expensive_calculation.cache_info()}\n")

# 5.2 Validation Decorator
def validate_types(**expected_types):
    """Decorator that validates function argument types"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Get function signature
            import inspect
            sig = inspect.signature(func)
            bound_args = sig.bind(*args, **kwargs)
            bound_args.apply_defaults()
            
            # Validate types
            for param_name, expected_type in expected_types.items():
                if param_name in bound_args.arguments:
                    actual_value = bound_args.arguments[param_name]
                    if not isinstance(actual_value, expected_type):
                        raise TypeError(
                            f"Parameter '{param_name}' must be of type {expected_type.__name__}, "
                            f"got {type(actual_value).__name__}"
                        )
            
            return func(*args, **kwargs)
        return wrapper
    return decorator

@validate_types(data=list, threshold=float, output_format=str)
def filter_data(data: list, threshold: float, output_format: str = "json"):
    """Filter data based on threshold"""
    filtered = [item for item in data if isinstance(item, (int, float)) and item > threshold]
    return f"Filtered {len(filtered)} items (format: {output_format})"

print("5.2 Type Validation Decorator Example:")
try:
    result = filter_data([1, 2.5, 3, 4.7, 5], 2.0, "csv")
    print(f"✅ Valid call: {result}")
    
    # This will raise a TypeError
    result = filter_data("invalid", 2.0)
except TypeError as e:
    print(f"❌ Type validation failed: {e}")

print("\n" + "-" * 60)

# ==============================================================================
# PART 6: REAL-WORLD DATA ENGINEERING EXAMPLES
# ==============================================================================

print("PART 6: REAL-WORLD DATA ENGINEERING EXAMPLES")
print("=" * 80)

# 6.1 Database Transaction Decorator
def database_transaction(rollback_on_error: bool = True):
    """Decorator for database transaction management"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            print(f"🔄 Starting database transaction for {func.__name__}")
            
            try:
                # Simulate transaction start
                print("📝 BEGIN TRANSACTION")
                
                result = func(*args, **kwargs)
                
                # Simulate commit
                print("✅ COMMIT TRANSACTION")
                print(f"💾 Transaction completed successfully")
                
                return result
                
            except Exception as e:
                if rollback_on_error:
                    print("🔄 ROLLBACK TRANSACTION")
                    print(f"❌ Transaction rolled back due to error: {e}")
                else:
                    print(f"❌ Transaction failed: {e}")
                raise
                
        return wrapper
    return decorator

@database_transaction(rollback_on_error=True)
def update_customer_records(customer_ids: list, new_status: str):
    """Simulate updating customer records in database"""
    print(f"📊 Updating {len(customer_ids)} customer records to status: {new_status}")
    
    # Simulate potential error
    if new_status == "invalid":
        raise ValueError("Invalid status provided")
    
    return f"Updated {len(customer_ids)} records successfully"

print("6.1 Database Transaction Decorator Example:")
try:
    result = update_customer_records([1, 2, 3, 4], "active")
    print(f"Result: {result}\n")
except Exception as e:
    print(f"Operation failed: {e}\n")

# 6.2 Data Quality Validation Decorator
def validate_data_quality(min_records: int = 1, max_null_percentage: float = 0.1):
    """Decorator for data quality validation"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            
            # Simulate data quality checks
            if isinstance(result, dict) and 'data' in result:
                data = result['data']
                record_count = len(data)
                
                print(f"🔍 Data Quality Check for {func.__name__}:")
                print(f"📊 Record count: {record_count}")
                
                if record_count < min_records:
                    raise ValueError(f"Insufficient data: {record_count} < {min_records}")
                
                # Simulate null percentage check
                null_percentage = 0.05  # Simulated
                print(f"📊 Null percentage: {null_percentage:.2%}")
                
                if null_percentage > max_null_percentage:
                    raise ValueError(f"High null percentage: {null_percentage:.2%} > {max_null_percentage:.2%}")
                
                print("✅ Data quality validation passed")
                
            return result
        return wrapper
    return decorator

@validate_data_quality(min_records=5, max_null_percentage=0.1)
def extract_sales_data(date_range: str):
    """Simulate sales data extraction"""
    print(f"📥 Extracting sales data for {date_range}")
    
    # Simulate extracted data
    return {
        'data': [
            {'id': 1, 'amount': 100.0, 'date': '2024-01-01'},
            {'id': 2, 'amount': 150.0, 'date': '2024-01-02'},
            {'id': 3, 'amount': 200.0, 'date': '2024-01-03'},
            {'id': 4, 'amount': 120.0, 'date': '2024-01-04'},
            {'id': 5, 'amount': 180.0, 'date': '2024-01-05'},
        ],
        'metadata': {'source': 'sales_db', 'extracted_at': datetime.now().isoformat()}
    }

print("6.2 Data Quality Validation Decorator Example:")
result = extract_sales_data("2024-01-01 to 2024-01-05")
print(f"Extracted {len(result['data'])} records\n")

print("-" * 60)

# ==============================================================================
# PART 7: CHAINING DECORATORS
# ==============================================================================

print("PART 7: CHAINING DECORATORS")
print("=" * 80)

# When multiple decorators are applied, they are executed from bottom to top
@timing_decorator
@retry_decorator(max_attempts=2, delay=0.1)
@cache_results(max_size=5)
@validate_types(query=str, timeout=float)
def execute_complex_query(query: str, timeout: float = 30.0):
    """Simulate complex database query execution"""
    print(f"🗃️  Executing query: {query[:50]}...")
    time.sleep(0.1)  # Simulate query execution
    
    # Simulate occasional failures
    import random
    if random.random() < 0.3:  # 30% chance of failure
        raise ConnectionError("Database connection lost")
    
    return f"Query executed successfully, returned 1000 rows"

print("7.1 Chained Decorators Example:")
print("Decorators are applied in this order (bottom to top):")
print("1. validate_types (innermost)")
print("2. cache_results")
print("3. retry_decorator") 
print("4. timing_decorator (outermost)")
print()

attempt_counter = 0  # Reset for clean example
try:
    for query in ["SELECT * FROM customers", "SELECT * FROM orders"]:
        result = execute_complex_query(query, 45.0)
        print(f"Result: {result}")
        print()
except Exception as e:
    print(f"Final error: {e}\n")

print("-" * 60)

# ==============================================================================
# PART 8: DECORATOR BEST PRACTICES AND COMMON PITFALLS
# ==============================================================================

print("PART 8: BEST PRACTICES AND COMMON PITFALLS")
print("=" * 80)

print("8.1 ALWAYS use functools.wraps to preserve function metadata:")

def bad_decorator(func):
    """BAD: Doesn't preserve original function metadata"""
    def wrapper(*args, **kwargs):
        print(f"Calling {func.__name__}")
        return func(*args, **kwargs)
    return wrapper

def good_decorator(func):
    """GOOD: Preserves original function metadata"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"Calling {func.__name__}")
        return func(*args, **kwargs)
    return wrapper

@bad_decorator
def function_with_bad_decorator():
    """This docstring will be lost"""
    pass

@good_decorator
def function_with_good_decorator():
    """This docstring will be preserved"""
    pass

print(f"Bad decorator - function name: {function_with_bad_decorator.__name__}")
print(f"Bad decorator - docstring: {function_with_bad_decorator.__doc__}")
print(f"Good decorator - function name: {function_with_good_decorator.__name__}")
print(f"Good decorator - docstring: {function_with_good_decorator.__doc__}")

print("\n8.2 Handle *args and **kwargs properly:")

def flexible_decorator(func):
    """Decorator that handles any function signature"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"Arguments: args={args}, kwargs={kwargs}")
        return func(*args, **kwargs)
    return wrapper

@flexible_decorator
def function_with_various_args(a, b, c=None, *args, **kwargs):
    return f"a={a}, b={b}, c={c}, args={args}, kwargs={kwargs}"

result = function_with_various_args(1, 2, 3, 4, 5, extra="value")
print(f"Result: {result}\n")

print("8.3 Be careful with mutable default arguments in decorators:")

def unsafe_decorator(cache={}):  # BAD: Mutable default argument
    """DON'T DO THIS: Mutable default argument"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            key = str(args) + str(kwargs)
            if key in cache:
                return cache[key]
            result = func(*args, **kwargs)
            cache[key] = result
            return result
        return wrapper
    return decorator

def safe_decorator(cache=None):  # GOOD: Safe default argument
    """DO THIS: Safe default argument handling"""
    def decorator(func):
        if cache is None:
            local_cache = {}
        else:
            local_cache = cache
            
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            key = str(args) + str(kwargs)
            if key in local_cache:
                return local_cache[key]
            result = func(*args, **kwargs)
            local_cache[key] = result
            return result
        return wrapper
    return decorator

print("✅ Always use None as default for mutable arguments and handle inside decorator\n")

print("-" * 60)

# ==============================================================================
# PART 9: PRACTICAL EXERCISES
# ==============================================================================

print("PART 9: PRACTICAL EXERCISES")
print("=" * 80)

print("""
Now it's your turn! Try implementing these decorators:

1. @rate_limit(calls_per_second=5)
   - Limits function calls to N per second
   - Should sleep if calls exceed rate

2. @deprecated(version="2.0", alternative="new_function")
   - Warns when deprecated function is called
   - Shows version and alternative

3. @audit_log(log_file="audit.log")
   - Logs all function calls with arguments and results
   - Includes timestamp and user info

4. @circuit_breaker(failure_threshold=3, reset_timeout=60)
   - Stops calling function after N failures
   - Automatically resets after timeout

5. @data_schema_validator(schema={"name": str, "age": int})
   - Validates that function arguments match expected schema
   - Useful for data pipeline functions

Example usage:
@rate_limit(calls_per_second=2)
def api_call():
    return "API response"

Try implementing these and test them!
""")

# ==============================================================================
# SUMMARY AND KEY TAKEAWAYS
# ==============================================================================

print("\n" + "=" * 80)
print("KEY TAKEAWAYS")
print("=" * 80)

print("""
🎯 ESSENTIAL DECORATOR CONCEPTS:

1. FUNCTION BASICS:
   - Functions are first-class objects in Python
   - Can be assigned, passed as arguments, and returned
   - Closures capture variables from enclosing scope

2. DECORATOR PATTERNS:
   - Simple: @decorator_name
   - With arguments: @decorator_name(param=value)
   - Class-based: Use __call__ method
   - Chaining: Applied bottom-to-top

3. BEST PRACTICES:
   ✅ Always use @functools.wraps(func)
   ✅ Handle *args and **kwargs properly
   ✅ Use None for mutable defaults
   ✅ Document your decorators well
   ✅ Make decorators reusable and configurable

4. COMMON USE CASES IN DATA ENGINEERING:
   - Logging and monitoring
   - Performance measurement
   - Error handling and retries
   - Caching and memoization
   - Data validation
   - Transaction management
   - Rate limiting
   - Authentication/authorization

5. DEBUGGING TIPS:
   - Use print statements in decorator development
   - Test decorators with simple functions first
   - Remember execution order in decorator chains
   - Check function metadata preservation

💡 REMEMBER: Decorators should enhance functionality without changing
   the core behavior of the decorated function!
""")

print("=" * 80)
print("Tutorial completed! Practice with the exercises above.")
print("=" * 80)
