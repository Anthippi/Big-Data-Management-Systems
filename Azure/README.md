# Project #4 - Real-Time Stream Processing with Azure
## Big Data Management Systems 2025-2026 
>### Ανθίππη Φατσέα p3190209
---

## Introduction & Objective
The objective of this assignment was to implement a real-time data processing system for ATM transactions. The workflow involves generating event data, streaming it into the cloud, processing the stream using windowing techniques, and storing the results for analysis.

## System Architecture
The data pipeline is structured as follows:
* **Python ATM Generator**: Simulates real-time transaction data.
* **Azure Event Hubs**: Acts as the ingestion point for the data stream.
* **Azure Stream Analytics**: Processes the stream using specific time-windowing logic.
* **Azure Blob Storage**: Stores the final insights in JSON flat-file format.

```mermaid
graph LR
    A[Python ATM Generator] --> B[Azure Event Hubs]
    B --> C[Azure Stream Analytics]
    C --> D[Azure Blob Storage]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bfb,stroke:#333,stroke-width:2px
    style D fill:#fbb,stroke:#333,stroke-width:2px
```
Overview of the Azure resources created for the ATM transaction processing project, including the Stream Analytics jobs, the storage account, and the Event Hubs namespace within the resource group.

<img width="1222" height="512" alt="part1" src="https://github.com/user-attachments/assets/dbd2d81e-5c8d-4aa1-b153-f3ee6881a0e7" />

Configuration of the Azure Blob Storage containers (task1 through task5), where each container is dedicated to storing the JSON flat-file output for its respective Stream Analytics job.

<img width="627" height="675" alt="part3" src="https://github.com/user-attachments/assets/5df527af-2b3c-40bc-ba69-0e15b47e711d" />

Monitoring dashboard for the Azure Event Hub, demonstrating successful incoming request traffic and data throughput from the ATM transaction generator script.

<img width="1490" height="683" alt="1" src="https://github.com/user-attachments/assets/b4bba8fb-11b0-4289-97a9-d8deffe28e8e" />

## Implementation Tasks

### Task 1: Transaction Volume per Area
**Objective**: Calculate the number of transactions and total amount per area every minute using a Tumbling Window.
* **SQL Query**: 
```sql
SELECT
    area,
    COUNT(*) AS NumberOfTransactions,
    SUM(amount) AS TotalTransactionAmount,
    System.Timestamp() AS WindowEnd
INTO
    [output-task1]
FROM
    [atm-input] TIMESTAMP BY eventTime
GROUP BY
    area,
    TumblingWindow(minute, 1)
```
* **JSON Sample**:
```json
{"area":"Athens-Center","NumberOfTransactions":2,"TotalTransactionAmount":180.0,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
{"area":"Thessaloniki","NumberOfTransactions":4,"TotalTransactionAmount":720.0,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
{"area":"Patras","NumberOfTransactions":6,"TotalTransactionAmount":500.0,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
{"area":"Heraklion","NumberOfTransactions":4,"TotalTransactionAmount":940.0,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
{"area":"Athens-North","NumberOfTransactions":2,"TotalTransactionAmount":125.0,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
{"area":"Athens-Center","NumberOfTransactions":13,"TotalTransactionAmount":1970.0,"WindowEnd":"2026-06-09T19:47:00.0000000Z"}
{"area":"Thessaloniki","NumberOfTransactions":10,"TotalTransactionAmount":630.0,"WindowEnd":"2026-06-09T19:47:00.0000000Z"}
{"area":"Patras","NumberOfTransactions":15,"TotalTransactionAmount":1640.0,"WindowEnd":"2026-06-09T19:47:00.0000000Z"}
{"area":"Heraklion","NumberOfTransactions":11,"TotalTransactionAmount":1660.0,"WindowEnd":"2026-06-09T19:47:00.0000000Z"}
{"area":"Athens-North","NumberOfTransactions":8,"TotalTransactionAmount":1130.0,"WindowEnd":"2026-06-09T19:47:00.0000000Z"}
```

<img width="1867" height="823" alt="q1" src="https://github.com/user-attachments/assets/2a7698a9-4240-40ab-b67d-a8fab22e4f6c" />


### Task 2: High-Value Withdrawals
**Objective**: Calculate withdrawals of €200 or more per area every minute, considering the last 10 minutes (Hopping Window).
* **SQL Query**: 
```sql
SELECT
    area,
    COUNT(*) AS HighValueWithdrawals,
    System.Timestamp() AS WindowEnd
INTO
    [output-task2]
FROM
    [atm-input] TIMESTAMP BY eventTime
WHERE
    transactionType = 'withdrawal' AND amount >= 200
GROUP BY
    area,
    HoppingWindow(minute, 10, 1)
```
* **JSON Sample**:
```json
{"area":"Patras","HighValueWithdrawals":1,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
{"area":"Patras","HighValueWithdrawals":1,"WindowEnd":"2026-06-09T19:46:00.0000000Z"}
{"area":"Heraklion","HighValueWithdrawals":3,"WindowEnd":"2026-06-09T19:47:00.0000000Z"}
{"area":"Patras","HighValueWithdrawals":1,"WindowEnd":"2026-06-09T19:47:00.0000000Z"}
{"area":"Thessaloniki","HighValueWithdrawals":3,"WindowEnd":"2026-06-09T19:48:00.0000000Z"}
{"area":"Athens-Center","HighValueWithdrawals":2,"WindowEnd":"2026-06-09T19:48:00.0000000Z"}
{"area":"Patras","HighValueWithdrawals":6,"WindowEnd":"2026-06-09T19:48:00.0000000Z"}
{"area":"Athens-North","HighValueWithdrawals":3,"WindowEnd":"2026-06-09T19:48:00.0000000Z"}
{"area":"Heraklion","HighValueWithdrawals":5,"WindowEnd":"2026-06-09T19:48:00.0000000Z"}
{"area":"Thessaloniki","HighValueWithdrawals":6,"WindowEnd":"2026-06-09T19:49:00.0000000Z"}
```

<img width="1885" height="912" alt="q2" src="https://github.com/user-attachments/assets/20ebaa74-69b1-4672-8bce-6839ec73ff9b" />


### Task 3: Burst Activity per Account
**Objective**: Detect accounts with 3 or more transactions within 30 seconds using a Sliding Window.
* **SQL Query**: 
```sql
SELECT
    accountId,
    COUNT(*) AS TransactionCount,
    System.Timestamp() AS WindowEnd
INTO
    [output-task3]
FROM
    [atm-input] TIMESTAMP BY eventTime
GROUP BY
    accountId,
    SlidingWindow(second, 30)
HAVING
    COUNT(*) >= 3
```
* **JSON Sample**:
```json
{"accountId":"ACC-00479","TransactionCount":3,"WindowEnd":"2026-06-09T19:48:57.5901740Z"}
{"accountId":"ACC-00030","TransactionCount":3,"WindowEnd":"2026-06-09T19:50:11.1007360Z"}
{"accountId":"ACC-00038","TransactionCount":3,"WindowEnd":"2026-06-09T19:50:55.7937240Z"}
{"accountId":"ACC-00397","TransactionCount":3,"WindowEnd":"2026-06-09T19:51:15.6033000Z"}
{"accountId":"ACC-00163","TransactionCount":3,"WindowEnd":"2026-06-09T19:52:27.9501670Z"}
{"accountId":"ACC-00258","TransactionCount":3,"WindowEnd":"2026-06-09T19:53:11.5354850Z"}
{"accountId":"ACC-00423","TransactionCount":3,"WindowEnd":"2026-06-09T19:54:29.4370260Z"}
{"accountId":"ACC-00128","TransactionCount":3,"WindowEnd":"2026-06-09T19:54:52.0064580Z"}
{"accountId":"ACC-00128","TransactionCount":4,"WindowEnd":"2026-06-09T19:54:54.2411210Z"}
{"accountId":"ACC-00128","TransactionCount":3,"WindowEnd":"2026-06-09T19:54:57.2286280Z"}
```

<img width="1901" height="925" alt="q3" src="https://github.com/user-attachments/assets/86662c86-572a-4767-a134-074053511d88" />


### Task 4: Average Withdrawal Amount per Area
**Objective**: Calculate the average withdrawal amount per area every 5 minutes (Tumbling Window).
* **SQL Query**: 
```sql
  SELECT
    area,
    AVG(amount) AS AverageWithdrawalAmount,
    System.Timestamp() AS WindowEnd
    INTO
        [output-task4]
    FROM
        [atm-input] TIMESTAMP BY eventTime
    WHERE
        transactionType = 'withdrawal'
    GROUP BY
        area,
        TumblingWindow(minute, 5)
```
* **JSON Sample**:
```json
{"area":"Athens-Center","AverageWithdrawalAmount":90.0,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
{"area":"Thessaloniki","AverageWithdrawalAmount":73.33333333333333,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
{"area":"Patras","AverageWithdrawalAmount":112.5,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
{"area":"Heraklion","AverageWithdrawalAmount":40.0,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
{"area":"Athens-North","AverageWithdrawalAmount":100.0,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
{"area":"Athens-Center","AverageWithdrawalAmount":104.1025641025641,"WindowEnd":"2026-06-09T19:50:00.0000000Z"}
{"area":"Thessaloniki","AverageWithdrawalAmount":117.89473684210526,"WindowEnd":"2026-06-09T19:50:00.0000000Z"}
{"area":"Patras","AverageWithdrawalAmount":110.96153846153847,"WindowEnd":"2026-06-09T19:50:00.0000000Z"}
{"area":"Heraklion","AverageWithdrawalAmount":110.95238095238095,"WindowEnd":"2026-06-09T19:50:00.0000000Z"}
{"area":"Athens-North","AverageWithdrawalAmount":119.21052631578948,"WindowEnd":"2026-06-09T19:50:00.0000000Z"}
```

<img width="1903" height="920" alt="q4" src="https://github.com/user-attachments/assets/e0dce94c-3d94-4c06-9950-2adc3ca27c92" />


### Task 5: Transaction Type Distribution
**Objective**: Calculate transaction type distribution per area every 5 minutes, considering the last 15 minutes (Hopping Window).
* **SQL Query**: 
```sql
  SELECT
    area,
    transactionType,
    COUNT(*) AS TransactionCount,
    System.Timestamp() AS WindowEnd
    INTO
        [output-task5]
    FROM
        [atm-input] TIMESTAMP BY eventTime
    GROUP BY
        area,
        transactionType,
        HoppingWindow(minute, 15, 5)
```
* **JSON Sample**:
```json
{"area":"Athens-North","transactionType":"withdrawal","TransactionCount":1,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
{"area":"Heraklion","transactionType":"deposit","TransactionCount":2,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
{"area":"Patras","transactionType":"withdrawal","TransactionCount":4,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
{"area":"Athens-Center","transactionType":"withdrawal","TransactionCount":2,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
{"area":"Thessaloniki","transactionType":"transfer","TransactionCount":1,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
{"area":"Athens-North","transactionType":"transfer","TransactionCount":1,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
{"area":"Heraklion","transactionType":"withdrawal","TransactionCount":1,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
{"area":"Heraklion","transactionType":"transfer","TransactionCount":1,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
{"area":"Thessaloniki","transactionType":"withdrawal","TransactionCount":3,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
{"area":"Patras","transactionType":"transfer","TransactionCount":1,"WindowEnd":"2026-06-09T19:45:00.0000000Z"}
```

<img width="1875" height="856" alt="q5" src="https://github.com/user-attachments/assets/14bd9c8c-dd33-4c2c-b4b2-86ebf74dbeaf" />


## 4. Conclusion
The implementation of various windowing techniques (Tumbling, Hopping, Sliding) demonstrated the power of Azure Stream Analytics in deriving real-time insights. The successful generation of JSON files in the designated Blob Storage containers confirms that the system is functioning correctly according to the project requirements.
