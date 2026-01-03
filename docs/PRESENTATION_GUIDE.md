# 🎤 Presentation Guide

## 1. Preparation
*   Start the full system: `scripts/start_services.sh`
*   Open Dashboard: `http://localhost:8501`
*   Open Slides: `presentation/Fraud_Detection_Project.pptx`

## 2. Talk Track

### A. Introduction (Slides 1-2)
*   **Hook**: "Fraud is a billion-dollar problem."
*   **Problem**: Batch processing is too slow.
*   **Solution**: "The Fraud Police" (Our Lambda Architecture).

### B. Architecture (Slide 3)
*   Explain the 3 Pillars:
    1.  **Kafka**: The Buffer (Nervous System).
    2.  **Spark**: The Processor (Brain).
    3.  **Hadoop**: The Storage (Memory).

### C. Live Demo
1.  Show the empty Dashboard.
2.  Run `scripts/run_demo.sh` (Starts producer).
3.  Show the "Red Bar" spiking on the Dashboard.
4.  Show logs: `docker logs -f jupyter-spark`.

### D. Code Walkthrough (Slides 4-5)
*   Highlight `readStream` in Spark.
*   Highlight `PipelineModel` loading.

### E. Conclusion
*   Recap: Speed + Scalability + Storage.
