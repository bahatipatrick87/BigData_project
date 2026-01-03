import os

# Compatibility wrapper for the streaming job
# This helps when running the legacy command:
# spark-submit work/fraud_detection_stream.py

if __name__ == "__main__":
    # Get the directory of the current script
    current_dir = os.path.dirname(os.path.abspath(__file__))
    target_script = os.path.join(current_dir, "05_streaming_prediction.py")
    
    print(f"🔗 Forwarding execution to: {target_script}")
    with open(target_script, "r") as f:
        code = compile(f.read(), target_script, 'exec')
        exec(code, globals())
