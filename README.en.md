# Big Data Management Systems

A comprehensive collection of academic projects and exercises completed for the Big Data Management Systems course (2025-2026). This repository demonstrates practical implementations across various NoSQL database paradigms (Key-Value, Document, Graph) and real-time cloud stream processing architectures.

## Repository Structure & Projects Overview

### [Redis (Key-Value Store)](./Redis) (Key-Value Store)
*   **Description:** Developed a real-time, full-stack event management system supporting concurrent users.
*   **Key Features:** Designed a Python/Flask RESTful API with 13 endpoints and a Vanilla JavaScript frontend to handle event lifecycles, user check-ins, and a live chat.
*   **Database:** Utilized Redis data structures (Hashes, Sets, Sorted Sets, Lists) as the exclusive data store, avoiding any relational databases.

### [MongoDB (Document Store)](./MongoDB)
*   **Description:** Designed and developed the backend database for a multi-vendor e-commerce platform named "ShopNest".
*   **Key Features:** Handled schema design, index creation, conditional data ingestion, and executed complex queries.
*   **Analytics:** Built multi-stage aggregation pipelines to analyze revenue by category, calculate customer lifetime value, track monthly sales trends, and generate vendor performance reports.

### [Neo4j (Graph Database)](./Neo4j)
*   **Description:** Constructed a social network graph database mapping users, their friendships, and shared hobbies.
*   **Key Features:** Modeled the data using Node Labels (`Person`, `Hobby`) and Relationship Types (`FRIENDS_WITH`, `LIKES`).
*   **Implementation:** Executed complex graph traversals and aggregations programmatically via a Python script utilizing the official Neo4j driver and Cypher queries.

### [Azure (Real-Time Stream Processing)](./Azure)
*   **Description:** Implemented a real-time data pipeline on the cloud to analyze simulated ATM transactions.
*   **Key Features:** Used a Python generator to stream events into Azure Event Hubs.
*   **Analytics:** Created multiple Azure Stream Analytics jobs applying various time-windowing techniques (Tumbling, Hopping, Sliding) to calculate transaction volumes, detect high-value withdrawals, and identify suspicious burst activities. 
*   **Output:** Stored all processed analytical insights as JSON flat files in specific Azure Blob Storage containers.

### [DVM-Report (Data Virtual Machines)](./DVM-Repor)
*   **Description:** A theoretical review of the Data Virtual Machine (DVM) framework.
*   **Summary:** Explores how DVMs use a dynamic "schema-on-read" graph approach (via Neo4j and Redis) to simplify data sharing, exploration, and querying in heterogeneous Big Data environments without altering the underlying physical data.
