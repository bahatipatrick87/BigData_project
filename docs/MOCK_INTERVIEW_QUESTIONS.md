# 🎯 Mock Interview: Big Data Oral Presentation
**Instructions:** Try to answer these questions WITHOUT looking at the Theory Prep Guide. If you get stuck, check the guide.

---

### Level 1: The Basics (Warm-up)
1. **Explain your project in 30 seconds.**
   - *Tip:* Mention Kafka for ingest, Spark for AI, and Hadoop for storage.
2. **What does HDFS stand for and what is its main goal?**
   - *Answer:* Hadoop Distributed File System. Goal: Scalable, fault-tolerant storage on cheap hardware.
3. **What is a "Topic" in Kafka?**
   - *Answer:* A category or feed name where records are published.

---

### Level 2: The "Why" (Professor's Favorite)
4. **Why use Spark Streaming instead of just running a MapReduce job every 5 minutes?**
   - *Answer:* Latency. Spark Streaming (micro-batches) gives results in seconds. MapReduce has high overhead (startup time) and is meant for heavy, long-running batch jobs.
5. **What is "Fault Tolerance"? How does YOUR system handle it?**
   - *Answer:* It's the ability to continue working if a piece fails. Kafka replicates data, HDFS replicates data across nodes, and Spark can re-run failed tasks.
6. **Explain the "Shuffle" phase in MapReduce.**
   - *Answer:* This is the middle step where data is transferred between Mappers and Reducers so that all values for the same key (e.g., "Class 1") end up on the same Reducer.

---

### Level 3: The Advanced (The "A" Grade)
7. **What is a "Checkpoint" in Spark Streaming?**
   - *Answer:* It saves the "state" of the stream to HDFS. If the job crashes, it can restart from exactly where it left off using the checkpoint data.
8. **What is the difference between RDD and DataFrames in Spark?**
   - *Answer:* RDD is the low-level API (unstructured). DataFrames are high-level (structured like SQL) and allow Spark's **Catalyst Optimizer** to make the code run faster.
9. **Explain "Lazy Evaluation" in Spark.**
   - *Answer:* Spark doesn't run the code immediately when you write transformations (like `filter` or `map`). It only runs them when you call an **Action** (like `count` or `save`). This allows Spark to build a DAG and optimize the execution plan.

---

### Level 4: The Machine Learning
10. **Why did you use Logistic Regression?**
    - *Answer:* It's a "Binary Classifier" perfect for "Yes/No" fraud detection. It's fast, predictable, and gives a "Probability Score" which we show on the dashboard.
11. **Explain the Confusion Matrix.**
    - *Answer:* It's a table showing:
      - **True Positives (TP):** We caught the thief.
      - **True Negatives (TN):** We correctly ignored the honest person.
      - **False Positives (FP):** We blocked an honest person (bad UX).
      - **False Negatives (FN):** The thief got away (biggest loss).

---

**Next Steps:**
- Pick 3 questions.
- Write down your answers.
- Say them out loud (it helps!).
